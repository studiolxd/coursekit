"""`coursekit verify`: check a course's content against the production rules.

Per unit (content.md + assessment.md):
  - the instructional design is approved and unchanged since the approval;
  - sections present and in design order (course.yaml › units › sections);
  - minimum words per section, from its hours (learner-facing text only);
  - objective tag in every content section; every unit objective covered;
  - distinct interactive directives per content section, by hours;
  - multimedia placeholders per unit hour: count, distinct types, required fields;
  - directives well formed (known name, closed, not nested); questions carry an objective; the feedback of a question
    whose options may be shuffled never names one by its place or letter;
  - no emojis or pictographs outside the allowed symbols;
  - simulations (:::scenario, :::conversation): their YAML, every path (no dead ends, every scene reachable, endings with
    debriefing), unique ids in the course; adaptive blocks (:::if / :::else) read variables of earlier simulations;
  - decision-based courses (design.approach): every content section opens with a simulation, has the minimum of them, and every
    objective of the unit is practised in one; the simulation time counts towards the hours of the section;
  - the content converts for the assembly backend (when a backend check is registered).
Also moves the unit status forward when it passes and back when it no longer does.
"""

from __future__ import annotations

import math
import re
import typing
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

import yaml

from coursekit import config, visualplan
from coursekit import course as coursemod
from coursekit import importer as importermod
from coursekit import misconceptions as misconmod
from coursekit import readability as readmod
from coursekit import simulation as simmod
from coursekit import story as storymod
from coursekit import videos as videosmod
from coursekit.fingerprint import changed_since_review
from coursekit.i18n import t
from coursekit.lang import format_number
from coursekit.states import now as timestamp
from coursekit.states import rank, set_unit_status
from coursekit.util import sha256_file

DIRECTIVE_OPEN_RE = re.compile(r"^:::([a-z][a-z-]*)\s*$")
DIRECTIVE_CLOSE_RE = re.compile(r"^:::\s*$")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
PICTOGRAPH_RE = re.compile("[\U0001f000-\U0001faff\U0001f1e6-\U0001f1ff⌀-⏿☀-➿⬀-⯿️‍]")

# Extra checks registered by the assembly backends: (course, unit) -> list of error messages.
BACKEND_CHECKS: list[Callable[[dict, dict], list[str]]] = []

# A directive of a text: (line, name, lines of its body).
Directive = tuple[int, str, list[str]]


@dataclass
class Syntax:
    """Content-format patterns for one language."""

    section: re.Pattern
    objective_tag: re.Pattern
    placeholder: re.Pattern
    placeholder_fields: tuple[str, ...]
    question_key: str
    media_types: dict[str, str]  # how each resource type is written in the language -> its id
    activity: re.Pattern  # the heading of an assessment activity (a test)

    @classmethod
    def for_tokens(cls, tokens: dict) -> Syntax:
        return cls(
            section=re.compile(rf"^## {re.escape(tokens['section'])} (\d+)\s*[—-]\s*(.+?)\s*(\*\(.*\)\*)?\s*$"),
            objective_tag=re.compile(rf"^\*\[{re.escape(tokens['objective'])}[^\]]*\]\*\s*$"),
            placeholder=re.compile(rf"^>\s*\*\*\[{re.escape(tokens['placeholder'])}\s*[—-]\s*(.+?)\]\*\*"),
            placeholder_fields=tuple(tokens["placeholder_fields"]),
            question_key=tokens["question_objective_key"],
            media_types={written.casefold(): type_id for type_id, written in tokens["media_types"].items()},
            activity=re.compile(rf"^## {re.escape(tokens['assessment_activity'])}\s+[\d.]+\s*[—-]"),
        )

    def media_type(self, written: str) -> str | None:
        return self.media_types.get(written.strip().casefold())


def check_visuals(sec: Section, spec: dict, rules: dict, syntax: Syntax, tokens: dict, label: str, report: Report,
                  shortfall: Callable[[str], None]) -> None:
    """The visual support of a section: an introduction or a summary always carries a visual resource; a content section
    carries one or says why not (`<!-- NO IMAGE: reason -->`), so the writer always asks whether it would read better with one."""
    kinds = set(rules.get("visual_types") or [])
    visual = [ph for ph in sec.placeholders if (syntax.media_type(ph.kind) or ph.kind) in kinds]
    per_words = int(rules.get("visual_per_words") or 0)
    if visual and per_words and spec["kind"] == "content" and sec.words > per_words * len(visual):
        report.warn(t("verify", "few_visuals_for_words", label=label, words=sec.words, count=len(visual),
                      needed=math.ceil(sec.words / per_words)))
    if visual or not kinds:
        return
    if spec["kind"] in (rules.get("visual_sections") or []):
        shortfall(t("verify", "visual_required", label=label))
    elif spec["kind"] == "content" and rules.get("visual_decision"):
        marker = re.compile(rf"<!--\s*{re.escape(str(tokens.get('no_visual') or 'NO IMAGE'))}\b\s*:?\s*(.*?)\s*-->", re.I)
        reasons = [m.group(1) for line in sec.lines for m in marker.finditer(line)]
        if not reasons:
            shortfall(t("verify", "visual_undecided", label=label, marker=tokens.get("no_visual") or "NO IMAGE"))
        elif not any(r.strip() for r in reasons):
            report.error(t("verify", "visual_no_reason", label=label, marker=tokens.get("no_visual") or "NO IMAGE"))


PANEL_MEDIA = ("accordion", "tabs", "carousel")  # the directives whose panels carry a medium of their own (assemble.panel_media)


def check_panel_media(path: Path, text: str, syntax: Syntax, report: Report) -> None:
    """A media placeholder inside a directive goes in a panel of an accordion, tabs or a carousel, one per panel (it becomes the
    medium of that panel); in any other directive it would be lost."""
    directive, panel_has, in_code = None, False, False
    for n, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        opened = DIRECTIVE_OPEN_RE.match(stripped)
        if opened and opened.group(1) not in ("else",):
            directive, panel_has = opened.group(1), False
            continue
        if DIRECTIVE_CLOSE_RE.match(stripped):
            directive = None
            continue
        if directive and line.startswith("#### "):
            panel_has = False
            continue
        if directive and syntax.placeholder.match(stripped):
            if directive not in PANEL_MEDIA:
                report.error(t("verify", "placeholder_in_directive", file=path.name, line=n, name=directive,
                               allowed=", ".join(PANEL_MEDIA)))
            elif panel_has:
                report.error(t("verify", "panel_two_media", file=path.name, line=n))
            panel_has = True


def check_visual_mix(placeholders: list, rules: dict, syntax: Syntax, report: Report) -> None:
    """The visuals of a unit are not only what the agent draws: at least `photos_per_unit` photographs or captures (the types
    of `photo_types`), and no more than `visual_mix_max` of the visuals infographics or diagrams. Warnings only."""
    kinds = set(rules.get("visual_types") or [])
    types = [syntax.media_type(ph.kind) or ph.kind for ph in placeholders]
    visual = [k for k in types if k in kinds]
    photos = sum(1 for k in types if k in set(rules.get("photo_types") or []))
    needed = int(rules.get("photos_per_unit") or 0)
    if visual and photos < needed:
        report.warn(t("verify", "few_photos", count=photos, needed=needed))
    drawn = sum(1 for k in visual if k in set(rules.get("drawn_types") or []))
    share = rules.get("visual_mix_max")
    if share is not None and len(visual) >= 3 and drawn / len(visual) > float(share):
        report.warn(t("verify", "visuals_mostly_drawn", drawn=drawn, count=len(visual), share=round(float(share) * 100)))


@dataclass
class Placeholder:
    kind: str
    line: int
    fields: set[str] = field(default_factory=set)
    body: int = 0  # words after the fields (the text of a job aid)


@dataclass
class Section:
    n: int
    title: str
    line: int
    lines: list[str] = field(default_factory=list)
    directives: list[str] = field(default_factory=list)
    placeholders: list[Placeholder] = field(default_factory=list)
    simulations: list[simmod.Simulation] = field(default_factory=list)
    words: int = 0


# The families of the checks, in the order `verify` reports them: `--only` and `--ignore` take these names.
FAMILIES = ("structure", "words", "style", "language", "readability", "media", "activities", "simulations", "assembly")


@dataclass
class Finding:
    level: str  # error | warning
    family: str
    message: str


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    summary: dict = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    family: str = "structure"  # the family of what is reported next: verify_unit sets it before each group of checks

    def error(self, msg: str) -> None:
        self.errors.append(msg)
        self.findings.append(Finding("error", self.family, msg))

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)
        self.findings.append(Finding("warning", self.family, msg))


URL = re.compile(r"https?://[^\s)>\]\"']+|(?<![\w/.])www\.[^\s)>\]\"']+", re.I)


def check_forbidden(label: str, lines: list[str], forbidden: dict, report: Report, videos: dict | None = None) -> None:
    """`rules › forbidden`: addresses of sites and words or phrases that must not appear in the content. A video on a forbidden
    site is let through when `coursekit videos` registered it as approved (its channel is official) or proposed (the agent
    found it official and a person has yet to check it: a warning)."""
    hosts = [str(h).strip().lower().lstrip(".") for h in forbidden.get("hosts") or [] if str(h).strip()]
    terms = [str(w).strip() for w in forbidden.get("terms") or [] if str(w).strip()]
    for number, line in enumerate(lines, 1):
        for url in URL.findall(line) if hosts else []:
            host = (urlparse(url if "://" in url else f"http://{url}").hostname or "").lower()
            if any(host == h or host.endswith(f".{h}") for h in hosts):
                entry = (videos or {}).get(videosmod.key(url))
                status = entry.get("status") if entry else None
                if status == "approved":
                    continue
                if status == "proposed":
                    report.warn(t("verify", "video_proposed", label=label, line=number, host=host))
                elif status == "rejected":
                    report.error(t("verify", "video_rejected", label=label, line=number, host=host))
                else:
                    report.error(t("verify", "forbidden_host", label=label, line=number, host=host))
        for term in terms:
            if re.search(rf"(?<!\w){re.escape(term)}(?!\w)", line, re.I):
                report.error(t("verify", "forbidden_term", label=label, line=number, term=term))


EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
FENCE = re.compile(r"^\s*(```|~~~)")


def check_inclusive(label: str, lines: list[str], mode: str, tokens: dict, report: Report, skip: tuple[str, ...] = ()) -> None:
    """`rules › inclusive_language`: with `neutral`, the words of the language that name people in a generic masculine (one
    warning per word, with the lines and the neutral alternative); with `neutral` or `split`, the forms with a slash or an @.
    Code, comments, addresses and the lines in `skip` (the format's own headings) are left out."""
    if mode not in ("neutral", "split"):
        return
    lexicon = tokens.get("inclusive") or {}
    generic = {str(word): str(alt) for word, alt in (lexicon.get("generic") or {}).items()} if mode == "neutral" else {}
    patterns = {word: re.compile(r"(?<!\w)" + r"\s+".join(map(re.escape, word.split())) + r"(?!\w)", re.I) for word in generic}
    marks = re.compile(lexicon["marks"], re.I) if lexicon.get("marks") else None
    found: dict[str, list[int]] = {}
    fenced = comment = False
    for number, line in enumerate(lines, 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        text = line
        if comment:
            if "-->" not in text:
                continue
            text, comment = text.split("-->", 1)[1], False
        text = re.sub(r"<!--.*?-->", " ", text)
        if "<!--" in text:
            text, comment = text.split("<!--", 1)[0], True
        if fenced or text.strip() in skip:
            continue
        text = EMAIL.sub(" ", URL.sub(" ", text))
        for word, pattern in patterns.items():
            if pattern.search(text):
                found.setdefault(word, []).append(number)
        for mark in marks.findall(text) if marks else []:
            report.warn(t("verify", "inclusive_mark", label=label, line=number, form=mark, mode=mode))
    for word, numbers in found.items():
        shown = ", ".join(map(str, numbers[:5])) + (" …" if len(numbers) > 5 else "")
        report.warn(t("verify", "inclusive_generic", label=label, lines=shown, word=word, alternative=generic[word]))


def check_bank_format(course: dict, path: Path, directives: Iterable[Directive], rules: dict, report: Report) -> None:
    """With a question-bank format (`delivery › assessment › format`), the questions of the tests must be of a type it takes."""
    fmt = coursemod.assessment_delivery(course)[1]
    if fmt == "platform":
        return
    allowed = coursemod.bank_questions(fmt, coursemod.backend(course))
    for line, name, body in directives:
        if name in (rules.get("question_directives") or ()) and name not in allowed:
            report.error(t("verify", "bank_type", file=path.name, line=line, name=name, format=fmt, allowed=", ".join(allowed)))
        elif name == "fill-in-the-blank" and fmt == "gift" and sum(len(re.findall(r"\{[^{}]+\}", b)) for b in body) > 1:
            report.error(t("verify", "bank_gift_blanks", file=path.name, line=line))


OBJECTIVE_ID_RE = re.compile(r"\bU\d+\.\d+\b")


def check_objective_ids(path: Path, text: str, rules: dict, syntax: Syntax, report: Report) -> None:
    """The text the learner reads names the objectives by what they say, never by their id ("U6.1 — Break a project
    down…"): the ids go only in the objective tags, the objective key of the questions, the simulations and the comments."""
    simulations = set(rules.get("simulation_directives") or ())
    keys = (syntax.question_key, "objective:", "objectives:")
    in_code, directive = False, None
    lines = HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text).splitlines()
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        opened = DIRECTIVE_OPEN_RE.match(line)
        if opened:
            directive = opened.group(1)
            continue
        if DIRECTIVE_CLOSE_RE.match(line):
            directive = None
            continue
        if directive in simulations or syntax.objective_tag.match(stripped) or stripped.startswith(keys):
            continue
        m = OBJECTIVE_ID_RE.search(stripped)
        if m:
            report.error(t("verify", "objective_id_in_text", file=path.name, line=i, id=m.group(0)))


LIST_LINE_RE = re.compile(r"^(?:([-*])|\d+[.)])\s+(.+)$")
BOLD_LEAD_RE = re.compile(r"^\*\*([^*]+?)\*\*[.:]?\s+(\S.*)$")
PLAIN_LEAD_RE = re.compile(r"^([A-ZÁÉÍÓÚÑ¿¡][^.:!?]{1,60})[.:]\s+(\S.*)$")


def titled_item(item: str, bullet: bool) -> bool:
    """A list item made of a title and its description: "**Menu planner.** Add a page…", or in a bulleted list "Menu
    planner. Add a page where you choose…" (a short title, a longer description)."""
    m = BOLD_LEAD_RE.match(item)
    if m:
        return len(m.group(2).split()) >= 4
    m = PLAIN_LEAD_RE.match(item) if bullet else None
    return m is not None and len(m.group(1).split()) <= 6 and len(m.group(2).split()) >= 6


def check_lists(path: Path, text: str, report: Report) -> None:
    """How the lists of the text are laid out: a numbered list is a process, which goes as a carousel (a slide per step); a list
    whose every item has a title and a description, as tabs (two items) or an accordion (more), each item a panel with its
    title."""
    in_code, in_directive = False, False
    lines = HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text).splitlines()
    blocks: list[list[tuple[int, str, bool]]] = []
    current: list[tuple[int, str, bool]] = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
        if DIRECTIVE_OPEN_RE.match(line):
            in_directive = True
        elif DIRECTIVE_CLOSE_RE.match(line):
            in_directive = False
        m = LIST_LINE_RE.match(line) if not (in_code or in_directive) else None
        if m:
            current.append((i, m.group(2).strip(), bool(m.group(1))))
        elif stripped or in_code or in_directive:
            if current:
                blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    for block in blocks:
        if len(block) >= 2 and not any(bullet for _, _, bullet in block):
            report.warn(t("verify", "process_list", file=path.name, line=block[0][0], count=len(block)))
        elif len(block) >= 2 and all(titled_item(item, bullet) for _, item, bullet in block):
            report.warn(t("verify", "titled_list", file=path.name, line=block[0][0], count=len(block),
                          directive="tabs" if len(block) == 2 else "accordion"))


def check_pictographs(path: Path, text: str, allowed: str, report: Report) -> None:
    for i, line in enumerate(text.splitlines(), 1):
        found = {ch for ch in PICTOGRAPH_RE.findall(line) if ch not in allowed}
        if found:
            chars = " ".join(f"U+{ord(c):04X}" for c in sorted(found))
            report.error(t("verify", "pictograph", file=path.name, line=i, chars=chars))


def parse_directives(path: Path, lines: list[str], rules: dict, report: Report, start: int = 1
                     ) -> Iterator[Directive]:
    """Yield (line_no, name, body_lines) for each directive, reporting malformed ones."""
    known = (set(rules["interactive_directives"]) | set(rules["non_interactive_directives"]) | set(rules["question_directives"])
             | set(rules.get("simulation_directives") or ()))
    in_code = False
    current: Directive | None = None
    for i, line in enumerate(lines, start):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if current is None:
            if simmod.IF_RE.match(line.strip()) or simmod.ELIF_RE.match(line.strip()) or simmod.ELSE_RE.match(line.strip()):
                continue  # the fences of an adaptive block (scan_conditionals checks them)
            m = DIRECTIVE_OPEN_RE.match(line)
            if m:
                name = m.group(1)
                if name not in known:
                    hint = rules.get("component_equivalents", {}).get(name)
                    if hint:
                        report.error(t("verify", "unknown_directive_hint", file=path.name, line=i, name=name, hint=hint))
                    else:
                        report.error(t("verify", "unknown_directive", file=path.name, line=i, name=name))
                current = (i, name, [])
        elif DIRECTIVE_CLOSE_RE.match(line):
            yield current
            current = None
        elif DIRECTIVE_OPEN_RE.match(line):
            report.error(t("verify", "nested_directive", file=path.name, line=i, outer=current[1], opened=current[0]))
        else:
            current[2].append(line)
    if current is not None:
        report.error(t("verify", "directive_not_closed", file=path.name, line=current[0], name=current[1]))


def check_questions(path: Path, directives: Iterable[Directive], rules: dict, syntax: Syntax, report: Report) -> int:
    count = 0
    for line_no, name, body in directives:
        if name in rules["question_directives"]:
            count += 1
            if not any(b.strip().startswith(syntax.question_key) for b in body):
                report.warn(t("verify", "question_without_objective", file=path.name, line=line_no, key=syntax.question_key))
    return count


def check_positional_feedback(path: Path, directives: Iterable[Directive], rules: dict, tokens: dict, report: Report) -> None:
    """Feedback that names an option by its place or letter ("the third one", "option b", "all of the above") in a question
    whose options the platform may shuffle (`directives › shuffled_options`): after shuffling it points at another one."""
    words = tokens.get("positional_feedback") or {}
    shuffled = set(rules.get("shuffled_options") or ())
    if not words or not shuffled:
        return
    ordinal, context, always = (re.compile(words[k], re.I) for k in ("ordinal", "context", "always"))
    follows = {str(w).casefold() for w in words.get("follows") or ()}
    keys = tokens["directive_keys"]
    feedback = tuple(f"{keys[k]}:" for k in ("feedback", "feedback_correct", "feedback_incorrect") if k in keys)

    def positional(text: str) -> re.Match | None:
        if not context.search(text):
            return None
        for m in ordinal.finditer(text):
            after = typing.cast("re.Match[str]", re.match(r"\s*(\w*)", text[m.end():])).group(1)  # it always matches
            if not after or after.casefold() in follows:  # "la tercera." / "la primera y la segunda", not "la primera vez"
                return m
        return None

    for line_no, name, body in directives:
        if name not in shuffled:
            continue
        for offset, line in enumerate(body, 1):
            key = next((k for k in feedback if line.strip().startswith(k)), None)
            if key is None:
                continue
            text = line.strip()[len(key):]
            m = always.search(text) or positional(text)
            if m:
                report.error(t("verify", "positional_feedback", file=path.name, line=line_no + offset, name=name,
                               words=m.group(0)))


def question_situation(body: list[str], tokens: dict, syntax: Syntax) -> str:
    """What a question puts in front of the learner: its question and its options, without the feedback, the objective and
    the ids of the common errors."""
    keys = tokens["directive_keys"]
    skip = tuple(f"{keys[k]}:" for k in ("feedback", "feedback_correct", "feedback_incorrect") if k in keys) + (syntax.question_key,)
    return " ".join(re.sub(r"‹[^›]*›", "", b) for b in body if not b.strip().startswith(skip))


MIN_SITUATION_TERMS = 6  # a shorter question says too little to tell whether it repeats a situation


def check_bank_overlap(course: dict, practice: list, bank: list, rules: dict, syntax: Syntax, report: Report) -> None:
    """A question of the test bank that repeats the situation of a practice question of the content (the test has to put the
    learner in front of a new one): the words they share over all the words of both, from `bank_practice_overlap` up."""
    from coursekit import sources

    limit = float(rules.get("bank_practice_overlap") or 0)
    if not limit:
        return
    tokens = coursemod.tokens(course)
    stop = sources.stopwords(coursemod.language(course))
    questions = set(rules["question_directives"])

    def words(body: list[str]) -> set[str]:
        return set(sources.terms(question_situation(body, tokens, syntax), stop))

    seen = [(line, words(body)) for line, name, body in practice if name in questions]
    seen = [(line, w) for line, w in seen if len(w) >= MIN_SITUATION_TERMS]
    for line, name, body in bank:
        mine = words(body) if name in questions else set()
        if len(mine) < MIN_SITUATION_TERMS:
            continue
        for practice_line, theirs in seen:
            share = len(mine & theirs) / len(mine | theirs)
            if share >= limit:
                report.warn(t("verify", "bank_repeats_practice", line=line, line_practice=practice_line, share=round(share * 100)))
                break


CARD_DIRECTIVES = ("flashcards", "flashcard-gallery")


def check_card_lengths(path: Path, directives: Iterable[Directive], rules: dict, report: Report) -> None:
    """A card whose back is longer than `content.card_max_words` does not fit: a glossary with long definitions goes as an
    accordion."""
    limit = int(rules.get("card_max_words") or 0)
    if not limit:
        return
    for line_no, name, body in directives:
        if name not in CARD_DIRECTIVES:
            continue
        backs: dict[str, int] = {}
        front = None
        for line in body:
            if line.startswith("#### "):
                front = line[5:].strip()
                backs[front] = 0
            elif front is not None:
                backs[front] += len(re.findall(r"\w+", HTML_COMMENT_RE.sub("", line)))
        long = [f for f, words in backs.items() if words > limit]
        if long:
            report.warn(t("verify", "card_too_long", file=path.name, line=line_no, name=name, cards=", ".join(long), limit=limit))


def check_activity_types(unit: dict, by_n: dict, activities_n: int | None, rules: dict, report: Report) -> None:
    """Each learning activity of the design is written with a directive of its type (`directives › activity_types`)."""
    from coursekit.localdesign import LEARNING_TYPES

    wanted = rules.get("activity_types") or {}
    ids = {slxd: own for own, slxd in LEARNING_TYPES.items()}
    for act in (unit.get("activities") or {}).get("learning") or []:
        kind = ids.get(str(act.get("type")), str(act.get("type")))
        allowed = wanted.get(kind)
        n = act.get("section") or activities_n
        sec = by_n.get(n)
        if not allowed or sec is None or set(sec.directives) & set(allowed):
            continue
        report.warn(t("verify", "activity_type_not_written", title=act.get("title") or "?", type=kind, n=n,
                      directives=", ".join(allowed)))


def learner_words(lines: list[str], syntax: Syntax, skip: tuple[str, ...] = ()) -> int:
    """Learner-facing words: without comments, directive fences, objective tags and placeholders, nor the body of the
    directives in `skip` (simulations: their time is counted apart) nor the `:::if` branch of adaptive blocks (the `:::else`
    branch, which every learner may see, is counted)."""
    text = HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), "\n".join(lines))
    hidden = simmod.adaptive_lines(text.splitlines())
    kept = []
    in_placeholder = False
    skipping = False
    for n, line in enumerate(text.splitlines(), 1):
        if skipping:
            skipping = not DIRECTIVE_CLOSE_RE.match(line)
            continue
        m = DIRECTIVE_OPEN_RE.match(line)
        if m and m.group(1) in skip:
            skipping = True
            continue
        if n in hidden:
            continue
        if syntax.placeholder.match(line):
            in_placeholder = True
            continue
        if in_placeholder:
            if line.startswith(">"):
                continue
            in_placeholder = False
        if DIRECTIVE_OPEN_RE.match(line) or DIRECTIVE_CLOSE_RE.match(line) or syntax.objective_tag.match(line):
            continue
        kept.append(misconmod.strip_tag(line)[0] if misconmod.OPTION_RE.match(line) else line)
    return len(" ".join(kept).split())


def split_sections(text: str, syntax: Syntax) -> list[Section]:
    sections: list[Section] = []
    for i, line in enumerate(text.splitlines(), 1):
        m = syntax.section.match(line)
        if m:
            sections.append(Section(n=int(m.group(1)), title=m.group(2), line=i))
        elif sections:
            sections[-1].lines.append(line)
    return sections


def parse_simulations(path: Path, directives: Iterable[Directive], rules: dict, report: Report,
                      passing: float = 50) -> list[simmod.Simulation]:
    """Read and check the simulations among some directives; their problems go to the report (`passing`: the pass mark the
    scored ones are checked against)."""
    found = []
    for line_no, name, body in directives:
        if name in (rules.get("simulation_directives") or ()):
            sim = simmod.parse(name, body, f"{path.name}:{line_no} {name}", line_no)
            if sim.id:
                sim_label = f"{path.name}:{line_no} {name} '{sim.id}'"
                sim.errors = [e.replace(f"{path.name}:{line_no} {name}:", f"{sim_label}:", 1) for e in sim.errors]
            for e in sim.errors:
                report.error(e)
            for w in sim.warnings:
                report.warn(w)
            if not sim.errors:
                problems, notes = simmod.grading_problems(sim, passing)
                for e in problems:
                    report.error(f"{path.name}:{line_no}: {e}")
                for w in notes:
                    report.warn(f"{path.name}:{line_no}: {w}")
            found.append(sim)
    return found


def analyse_section(path: Path, sec: Section, rules: dict, syntax: Syntax, report: Report) -> None:
    simulations = tuple(rules.get("simulation_directives") or ())
    sec.words = learner_words(sec.lines, syntax, simulations)
    directives = list(parse_directives(path, sec.lines, rules, report, sec.line + 1))
    sec.directives = [name for _, name, _ in directives]
    sec.simulations = parse_simulations(path, directives, rules, report)
    current = None
    for i, line in enumerate(sec.lines, sec.line + 1):
        m = syntax.placeholder.match(line)
        if m:
            current = Placeholder(kind=m.group(1).strip(), line=i)
            sec.placeholders.append(current)
            continue
        if current is not None:
            if not line.startswith(">"):
                current = None
                continue
            named = [f for f in syntax.placeholder_fields if re.match(rf"^>\s*\*\*{re.escape(f)}:\*\*", line)]
            current.fields.update(named)
            if not named:
                current.body += len(line.lstrip(">").split())


def course_simulations(course: dict, rules: dict) -> list[tuple[int, str, int, str, dict[str, str], bool]]:
    """Every simulation of the course, read without checking it: (unit, file, line, id, what an adaptive block can read of
    it: its variables and the fields of its result, scored)."""
    found: list[tuple[int, str, int, str, dict[str, str], bool]] = []
    for other in course.get("units") or []:
        folder = coursemod.unit_dir(course["_dir"], other["n"])
        for name in ("content.md", "assessment.md"):
            path = folder / name
            if not path.exists():
                continue
            for line_no, directive, body in parse_directives(path, path.read_text(encoding="utf-8").splitlines(), rules, Report()):
                if directive not in (rules.get("simulation_directives") or ()):
                    continue
                try:
                    data = yaml.safe_load("\n".join(body))
                except yaml.YAMLError:
                    continue
                if isinstance(data, dict) and data.get("id"):
                    state = data["state"] if isinstance(data.get("state"), dict) else {}
                    found.append((other["n"], name, line_no, str(data["id"]), simmod.variable_types(state),
                                  data.get("scored") is True))
    return found


def check_readability(course: dict, label: str, lines: list[str], report: Report) -> None:
    """Warnings when the prose of a section is harder than its audience can take (rules › readability)."""
    cfg = coursemod.rules(course).get("readability") or {}
    audience = str(cfg.get("audience") or "general")
    long_words = int((cfg.get("long_sentence_words") or {}).get(audience) or 0)
    if not long_words:
        return
    # the three audiences of the defaults have a name in each language; a project's own one is shown as it is written
    name = t("verify", f"audience_{audience}") if audience in ("basic", "general", "specialist") else audience
    language = coursemod.language(course)
    m = readmod.measure(lines, language, long_words)
    if m.sentences < int(cfg.get("min_sentences") or 0):
        return
    minimum = (cfg.get("min_index") or {}).get(audience)
    if m.index is not None and minimum is not None and m.index < float(minimum):
        report.warn(t("verify", "hard_to_read", label=label, index=round(m.index), name=m.index_name, minimum=minimum,
                      audience=name, average=round(m.average)))
    share = len(m.long) / m.sentences
    if share > float(cfg.get("long_share_max") or 1):
        report.warn(t("verify", "long_sentences", label=label, count=len(m.long), total=m.sentences, words=long_words,
                      audience=name, example=readmod.start(m.long[0])))


def check_stretches(course: dict, label: str, lines: list[str], report: Report) -> None:
    """A warning for each run of prose longer than `content.chunk_max_words` without a heading, a directive, a medium, a
    highlight, a list or a table (cognitive load: the learner reads in segments)."""
    limit = int(coursemod.rules(course)["content"].get("chunk_max_words") or 0)
    if not limit:
        return
    for run in readmod.stretches(lines):
        count = len(readmod.words(run))
        if count > limit:
            report.warn(t("verify", "long_stretch", label=label, words=count, limit=limit, start=readmod.start(run)))


def check_paragraphs(course: dict, label: str, lines: list[str], report: Report) -> None:
    """A warning for each paragraph of running prose longer than `content.paragraph_max_words`: one idea per paragraph, and a
    short one is read on a screen."""
    limit = int(coursemod.rules(course)["content"].get("paragraph_max_words") or 0)
    if not limit:
        return
    for paragraph in readmod.stretches(lines, paragraphs=True):
        count = len(readmod.words(paragraph))
        if count > limit:
            report.warn(t("verify", "long_paragraph", label=label, words=count, limit=limit, start=readmod.start(paragraph)))


def check_photos(sections: list[tuple[Section, dict]], rules: dict, syntax: Syntax, report: Report) -> None:
    """Photographs through the text of a unit (`content.photo_per_words`): one for about every so many words of its content
    sections, and not always in the same place: a unit whose photographs all open their sections warns, as one that has too
    few. Warnings only."""
    kinds = set(rules.get("photo_types") or [])
    per = int(rules.get("photo_per_words") or 0)
    simulations = tuple(rules.get("simulation_directives") or ())
    words, places = 0, []
    for sec, spec in sections:
        if spec["kind"] != "content":
            continue
        own = learner_words(sec.lines, syntax, simulations)
        words += own
        for ph in sec.placeholders:
            if (syntax.media_type(ph.kind) or ph.kind) in kinds:
                before = learner_words(sec.lines[:max(0, ph.line - sec.line - 1)], syntax, simulations)
                places.append(before / own if own else 0)
    needed = words // per if per else 0
    if needed and len(places) < needed:
        report.warn(t("verify", "few_photos_for_words", count=len(places), words=words, needed=needed, per=per))
    if len(places) >= 3 and all(share < 0.15 for share in places):
        report.warn(t("verify", "photos_all_opening", count=len(places)))


def check_alt_texts(course: dict, unit: dict, report: Report) -> None:
    """The alternative texts of the resources of the unit already made, against `media › checks › alt_max_chars`."""
    from coursekit import media as mediamod

    if not (course["_dir"] / "media" / "manifest.yaml").exists():
        return
    _, _, data = mediamod.load_manifest(course["_dir"])
    for asset in data["assets"]:
        if asset.get("unit") == unit["n"] and asset.get("status") != "orphaned" and (warning := mediamod.long_alt_text(course, asset)):
            report.warn(warning)


def check_ableist(label: str, lines: list[str], mode: str, tokens: dict, report: Report) -> None:
    """`rules › ableist_language: warn`: the expressions of the language that use a disability or a part of the body as a
    metaphor («a ciegas», «con buen pie»), with an alternative (`lang/<code>.yaml › ableist`). Whole words, any case."""
    if mode != "warn":
        return
    text = HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), "\n".join(lines))
    for expression, alternative in (tokens.get("ableist") or {}).items():
        pattern = re.compile(r"(?<!\w)" + r"\s+".join(re.escape(w) for w in str(expression).split()) + r"(?!\w)", re.I)
        found = [n for n, line in enumerate(text.splitlines(), 1) if pattern.search(line)]
        if found:
            shown = ", ".join(str(n) for n in found[:5]) + ("…" if len(found) > 5 else "")
            report.warn(t("verify", "ableist_expression", label=label, lines=shown, expression=expression, alternative=alternative))


def check_anchors(course: dict, unit: dict, report: Report) -> None:
    """The images with points of the unit: every point has a position, the crosshairs drawn on a produced image are the
    ones the content says (`coursekit media anchors`), and a `:::labelled-graphic` names the placeholder of its own section (there
    it shows the image; one declared in another section would also show alone where it is declared)."""
    from coursekit import anchors as anchorsmod

    manifest = course["_dir"] / "media" / "manifest.yaml"
    if not manifest.exists():
        return
    assets = [a for a in (yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}).get("assets") or []
              if a.get("status") != "orphaned"]
    by_title = {str(a.get("title") or ""): a for a in assets}
    graphics = anchorsmod.graphic_points(course, unit)
    if graphics:
        syntax = Syntax.for_tokens(coursemod.tokens(course))
        text = (coursemod.unit_dir(course["_dir"], unit["n"]) / "content.md").read_text(encoding="utf-8")
        heads = [(i, int(m.group(1))) for i, line in enumerate(text.splitlines(), 1) if (m := syntax.section.match(line))]
        for title, points in graphics.items():
            asset = by_title.get(title)
            section = next((n for i, n in reversed(heads) if i < points[0].line), None) if points else None
            if asset and section is not None and not str(asset["id"]).startswith(f"U{unit['n']}-S{section}-"):
                report.warn(t("anchors", "graphic_elsewhere", line=points[0].line, asset=asset["id"]))
    here = anchorsmod.points_of(course, assets, [unit])
    if not here:
        return
    every = anchorsmod.points_of(course, assets)
    for asset_id, points in here.items():
        for point in points:
            if point.at is None:
                report.warn(t("anchors", "point_without_position", line=point.line, label=point.label, asset=asset_id))
        asset = next(a for a in assets if a["id"] == asset_id)
        if asset.get("status") not in ("produced", "uploaded") or any(p.at is None for p in every[asset_id]):
            continue
        if asset.get("anchors") != anchorsmod.recorded(every[asset_id]):
            report.error(t("anchors", "out_of_date", asset=asset_id, code=course["code"]))


CHOICE_BRICKS = ("SINGLE_CHOICE", "MULTI_SELECT", "TRIVIAL")


def check_misconceptions(course: dict, unit: dict, files: list[tuple[str, list]], sims: list, report: Report) -> None:
    """The common errors of the unit's objectives (design/misconceptions.yaml) are in front of the learner: in a distractor
    of a choice question (`‹id›`) or in a decision of a simulation (`error: id`)."""
    per_objective = int((coursemod.rules(course).get("misconceptions") or {}).get("per_objective") or 0)
    errors, _ = misconmod.load(course)
    if errors is None:
        if per_objective > 0:
            report.warn(t("misconceptions", "no_file"))
        return
    registry = config.effective("directives", course.get("_project"), course).value.get("directives") or {}
    choice = tuple(name for name, d in registry.items() if (d or {}).get("brick") in CHOICE_BRICKS)
    uses = misconmod.Uses()
    for name, directives in files:
        misconmod.question_uses(name, directives, choice, uses)
    for sim in sims:
        misconmod.simulation_uses(sim, uses)
    objectives = {str(o.get("id")) for o in unit.get("objectives") or [] if isinstance(o, dict)}
    problems, notes = misconmod.check_unit(errors, objectives, uses)
    for problem in problems:
        report.error(problem)
    for note in notes:
        report.warn(note)


ADAPTIVE_LIMITS = {"branches": 10, "condition": 500, "simulations": 8}  # creator's limits for one block


def check_adaptive(path: Path, lines: list[str], unit_n: int, sims: list, report: Report) -> int:
    """The `:::if` blocks of a file: well formed, with `:::else`, reading variables (or the result: grade, score, maxScore,
    ending, kind) of simulations that come before in the same unit (each unit is its own package, with its own saved
    state: it cannot read what was decided in another), within creator's limits; never in a test."""
    blocks, problems = simmod.scan_conditionals(lines)
    for line, key in problems:
        report.error(f"{path.name}:{line}: " + t("simulation", key))
    for block in blocks:
        where = f"{path.name}:{block.line}: "
        if path.name == "assessment.md":
            report.error(where + t("simulation", "if_in_test"))
        if len(block.branches) > ADAPTIVE_LIMITS["branches"]:
            report.error(where + t("simulation", "if_too_many_branches", count=len(block.branches), limit=ADAPTIVE_LIMITS["branches"]))
        end = block.end_line or block.line
        inside = [(sid, scored) for n, name, line, sid, _, scored in sims if n == unit_n and name == path.name and block.line < line < end]
        for sid, scored in inside:
            if scored:
                report.error(where + t("simulation", "if_scored_inside", id=sid))
        earlier = {f"{sid}.{var}" for n, name, line, sid, variables, _ in sims for var in variables
                   if (n == unit_n and name == path.name and line < block.line)
                   or (n == unit_n and name == "content.md" and path.name == "assessment.md")}
        elsewhere = {f"{sid}.{var}": n for n, name, line, sid, variables, _ in sims for var in variables if n != unit_n}
        inner = {f"{sid}.{var}" for n, name, line, sid, variables, _ in sims for var in variables
                 if (sid, False) in inside or (sid, True) in inside}
        types = {f"{sid}.{var}": kind for n, name, line, sid, variables, _ in sims for var, kind in variables.items()
                 if f"{sid}.{var}" in earlier}
        read: set[str] = set()
        for line_no, condition in block.branches:
            here = f"{path.name}:{line_no}: "
            if len(condition) > ADAPTIVE_LIMITS["condition"]:
                report.error(here + t("simulation", "if_too_long", count=len(condition), limit=ADAPTIVE_LIMITS["condition"]))
            try:
                node = simmod.parse_expression(condition)
            except simmod.ExpressionError as exc:
                report.error(f"{here}{exc}")
                continue
            for name in sorted(simmod.names(node)):
                read.add(name.split(".", 1)[0])
                if name in earlier:
                    continue
                if name in inner:
                    report.error(here + t("simulation", "if_reads_inside", condition=condition, name=name))
                elif name in elsewhere:
                    report.error(here + t("simulation", "if_other_unit", condition=condition, name=name, n=elsewhere[name]))
                else:
                    report.error(here + t("simulation", "if_unknown_simulation", condition=condition, name=name))
            try:  # creator checks the types before evaluating: a condition that mixes them never holds
                kind = simmod.check_types(node, types)
                if kind not in ("bool", "?"):
                    raise simmod.ExpressionError(t("simulation", "expr_not_boolean", got=kind))
            except simmod.ExpressionError as exc:
                report.error(f"{here}{exc}")
        if len(read) > ADAPTIVE_LIMITS["simulations"]:
            report.error(where + t("simulation", "if_too_many_simulations", count=len(read), limit=ADAPTIVE_LIMITS["simulations"]))
    return len(blocks)


def in_dialog(lines: list[str], line_no: int) -> bool:
    """The line (1-based) is inside a :::dialog directive."""
    inside = False
    for n, line in enumerate(lines, 1):
        stripped = line.strip()
        if n == line_no:
            return inside
        if stripped == ":::dialog":
            inside = True
        elif stripped == ":::":
            inside = False
    return False


def opens_with_simulation(sec: Section, simulations: tuple[str, ...]) -> bool:
    """The first thing of a section, after headings and comments, is a simulation."""
    text = HTML_COMMENT_RE.sub(" ", "\n".join(sec.lines))
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped == "---":
            continue
        m = DIRECTIVE_OPEN_RE.match(stripped)
        return bool(m and m.group(1) in simulations)
    return False


def verify_unit(course: dict, unit: dict) -> Report:
    report = Report(family="simulations")
    if course.get("_project"):  # the skins of the project, checked (and joined to the built-in ones) before the simulations
        for problem in simmod.use_project_skins(course["_project"].root):
            report.error(problem)
    report.family = "structure"
    language = coursemod.language(course)
    tokens = coursemod.tokens(course)
    syntax = Syntax.for_tokens(tokens)
    all_rules = coursemod.rules(course)
    rules = all_rules["content"]
    decision = all_rules.get("decision_based") or {}
    decision_based = (course.get("design") or {}).get("approach") == "decision-based"
    imported = (course.get("design") or {}).get("origin") == "import"
    shortfall = report.warn if imported else report.error  # an imported course keeps its content: it is told, not blocked
    simulations = tuple(rules.get("simulation_directives") or ())
    fmt = lambda n: format_number(n, language)  # noqa: E731
    folder = coursemod.unit_dir(course["_dir"], unit["n"])
    content_path, assessment_path = folder / "content.md", folder / "assessment.md"
    if not content_path.exists():
        report.error(t("verify", "file_missing", path=content_path))
        return report

    text = content_path.read_text(encoding="utf-8")
    report.family = "style"
    check_pictographs(content_path, text, rules["allowed_symbols"], report)
    check_objective_ids(content_path, text, rules, syntax, report)
    check_lists(content_path, text, report)
    report.family = "media"
    check_panel_media(content_path, text, syntax, report)
    report.family = "style"
    forbidden = all_rules.get("forbidden") or {}
    registry = videosmod.by_key(course["_dir"])
    report.family = "language"
    check_forbidden(content_path.name, text.splitlines(), forbidden, report, registry)
    inclusive = coursemod.inclusive_language(all_rules)
    check_inclusive(content_path.name, text.splitlines(), inclusive, tokens, report)
    ableist = str(all_rules.get("ableist_language") or "off")
    check_ableist(content_path.name, text.splitlines(), ableist, tokens, report)
    report.family = "structure"
    sections = split_sections(text, syntax)
    specs = unit.get("sections") or []
    found, expected = [s.n for s in sections], [s["n"] for s in specs]
    if found != expected:
        report.error(t("verify", "sections_mismatch", found=found, expected=expected))

    by_n = {s.n: s for s in sections}
    visual_plan, plan_problems = visualplan.load(course, list(rules.get("visual_types") or []))
    report.family = "media"
    for problem in plan_problems:
        report.warn(problem)
    total_words = 0
    placeholders: list[Placeholder] = []
    covered: set[str] = set()
    margin = rules.get("word_margin", 0)
    words_per_hour = all_rules["pages_per_hour"] * all_rules["words_per_page"]
    think = float(decision.get("decision_seconds", 0))
    sim_words = lambda sims: sum(sim.time_words(words_per_hour, think) for sim in sims)  # noqa: E731
    assessment_sims: list[simmod.Simulation] = []
    if assessment_path.exists():  # their time belongs to the activities section of the unit
        quiet_lines = assessment_path.read_text(encoding="utf-8").splitlines()
        assessment_sims = parse_simulations(assessment_path, parse_directives(assessment_path, quiet_lines, rules, Report()), rules,
                                            Report())
    activities = next((s["n"] for s in specs if s["kind"] == "activities"), None)
    report.family = "simulations"
    if assessment_sims and activities is None:
        report.error(t("verify", "assessment_simulations_without_section", minutes=fmt(round(
            60 * sim_words(assessment_sims) / words_per_hour, 1))))
    unit_sims: list[simmod.Simulation] = []
    practised: set[str] = set()
    closing = next((s["n"] for s in specs if s["kind"] == "summary"), specs[-1]["n"] if specs else None)
    min_total = 0
    for spec in specs:
        sec = by_n.get(spec["n"])
        if sec is None:
            min_total += spec["min_words"]
            continue
        report.family = "structure"
        analyse_section(content_path, sec, rules, syntax, report)
        total_words += sec.words
        placeholders += sec.placeholders
        unit_sims += sec.simulations
        for sim in sec.simulations:
            practised.update(sim.objectives)
        label = f"content.md › {tokens['section']} {spec['n']}"
        minimum = spec["min_words"]
        played = sim_words(sec.simulations)
        if spec["n"] == activities:
            played += sim_words(assessment_sims)
        report.family = "simulations"
        for sim in sec.simulations + (assessment_sims if spec["n"] == activities else []):
            if sim.time_words(words_per_hour, think) > minimum:
                report.error(t("verify", "simulation_longer_than_section", label=label, id=sim.id,
                               minutes=fmt(sim.minutes(words_per_hour, think)), hours=fmt(spec["hours"])))
        sec.words += played  # a simulation takes the time of what is read in it, like the rest of the section
        total_words += played
        min_total += minimum
        report.family = "structure"
        if sec.title.strip() != spec["title"].strip():
            report.warn(t("verify", "title_differs", label=label, title=sec.title, design=spec["title"]))
        report.family = "readability"
        check_readability(course, label, sec.lines, report)
        if not imported:  # the text of an imported course is the client's: the review proposes how to split it
            check_stretches(course, label, sec.lines, report)
            check_paragraphs(course, label, sec.lines, report)
        report.family = "activities"
        needed_reflections = int(rules.get("reflections_per_unit") or 0)
        if spec["n"] == closing and sec.directives.count("reflection") < needed_reflections:
            report.warn(t("verify", "no_reflection", label=label, n=needed_reflections))
        report.family = "simulations"
        if decision_based and spec["kind"] == "content":
            if not opens_with_simulation(sec, simulations):
                report.error(t("verify", "section_not_opening_with_simulation", label=label))
            needed_sims = int(decision.get("min_simulations_per_content_section") or 0)
            if len(sec.simulations) < needed_sims:
                report.error(t("verify", "few_simulations", label=label, count=len(sec.simulations), needed=needed_sims))
        report.family = "words"
        if sec.words < minimum:
            shortfall(t("verify", "words_below_minimum", label=label, words=fmt(sec.words), minimum=fmt(minimum)))
        elif sec.words < minimum * (1 + margin):
            report.warn(t("verify", "words_below_margin", label=label, words=fmt(sec.words), margin=int(margin * 100)))
        elif rules.get("word_margin_max") is not None and sec.words > minimum * (1 + float(rules["word_margin_max"])):
            report.warn(t("verify", "words_above_margin", label=label, words=fmt(sec.words), minimum=fmt(minimum),
                          margin=round(float(rules["word_margin_max"]) * 100)))
        report.family = "media"
        check_visuals(sec, spec, rules, syntax, tokens, label, report, shortfall)
        planned = visual_plan.get((unit["n"], spec["n"])) or []
        kinds = set(rules.get("visual_types") or [])
        carried = [ph for ph in sec.placeholders if (syntax.media_type(ph.kind) or ph.kind) in kinds]
        if len(carried) < len(planned):
            report.warn(t("visualplan", "below_plan", label=label, planned=len(planned), count=len(carried),
                          what="; ".join(i["what"] for i in planned)))
        report.family = "structure"
        if spec["kind"] == "content":
            tags = [line for line in sec.lines if syntax.objective_tag.match(line)]
            if not tags:
                report.error(t("verify", "missing_objective_tag", label=label, objective=tokens["objective"]))
            for tag in tags:
                covered.update(re.findall(r"U\d+\.\d+", tag))
            report.family = "activities"
            interactive = {d for d in sec.directives if d in rules["interactive_directives"] or d in simulations}
            needed = max(rules["min_interactive_per_content_section"], math.ceil(spec["hours"] * rules["interactive_per_hour"]))
            if len(interactive) < needed:
                shortfall(t("verify", "few_interactive", label=label, count=len(interactive), needed=needed))

    report.family = "structure"
    if any(s["kind"] == "content" for s in specs):
        for obj in unit.get("objectives") or []:
            if obj["id"] not in covered:
                report.error(t("verify", "objective_not_tagged", id=obj["id"]))
            if decision_based and obj["id"] not in practised:
                report.error(t("verify", "objective_not_practised", id=obj["id"]))

    report.family = "media"
    allowed = ", ".join(tokens["media_types"][i] for i in rules["placeholder_types"] if i in tokens["media_types"])
    for ph in placeholders:
        if syntax.media_type(ph.kind) not in rules["placeholder_types"]:
            report.error(t("verify", "unknown_placeholder_type", line=ph.line, kind=ph.kind, allowed=allowed))
        missing = [f for f in syntax.placeholder_fields if f not in ph.fields]
        if missing:
            report.error(t("verify", "placeholder_missing_fields", line=ph.line, fields=", ".join(missing)))
        if syntax.media_type(ph.kind) == "job_aid" and not ph.body:
            report.error(t("verify", "job_aid_without_text", line=ph.line))
    check_anchors(course, unit, report)
    kinds = {syntax.media_type(ph.kind) or ph.kind for ph in placeholders}
    needed_ph = math.ceil(float(unit["hours"]) * rules["placeholders_per_hour"])
    needed_types = min(rules["min_placeholder_types"], needed_ph)
    if len(placeholders) < needed_ph:
        shortfall(t("verify", "few_placeholders", count=len(placeholders), needed=needed_ph))
    if len(kinds) < needed_types:
        shortfall(t("verify", "few_placeholder_types", count=len(kinds), needed=needed_types))
    check_visual_mix(placeholders, rules, syntax, report)
    check_photos([(by_n[spec["n"]], spec) for spec in specs if spec["n"] in by_n], rules, syntax, report)
    check_alt_texts(course, unit, report)

    report.family = "activities"
    quiet = list(parse_directives(Path("content.md"), text.splitlines(), rules, Report()))
    check_activity_types(unit, by_n, activities, rules, report)
    check_card_lengths(content_path, quiet, rules, report)
    content_questions = check_questions(content_path, quiet, rules, syntax, report)
    check_positional_feedback(content_path, quiet, rules, tokens, report)
    sims = course_simulations(course, rules)
    report.family = "simulations"
    adaptive = check_adaptive(content_path, text.splitlines(), unit["n"], sims, report)

    questions = 0
    assessment_directives: list = []
    if assessment_path.exists():
        a_text = assessment_path.read_text(encoding="utf-8")
        report.family = "style"
        check_pictographs(assessment_path, a_text, rules["allowed_symbols"], report)
        report.family = "language"
        check_forbidden(assessment_path.name, a_text.splitlines(), forbidden, report, registry)
        format_headings = tuple(f"### {tokens[k]}" for k in ("assessment_instructions", "assessment_bank"))
        check_inclusive(assessment_path.name, a_text.splitlines(), inclusive, tokens, report, format_headings)
        check_ableist(assessment_path.name, a_text.splitlines(), ableist, tokens, report)
        report.family = "activities"
        directives = list(parse_directives(assessment_path, a_text.splitlines(), rules, report))
        assessment_directives = directives
        questions = check_questions(assessment_path, directives, rules, syntax, report)
        check_positional_feedback(assessment_path, directives, rules, tokens, report)
        check_bank_overlap(course, quiet, directives, rules, syntax, report)
        check_bank_format(course, assessment_path, directives, rules, report)
        passing = float(((course.get("design") or {}).get("grading") or {}).get("passing_score") or 50)
        # with a test, the grade is the test's: a scored simulation of the content does not count (in any backend)
        report.family = "simulations"
        if any(syntax.activity.match(line) for line in a_text.splitlines()):
            for sim in unit_sims:
                if sim.scored:
                    report.warn(t("verify", "scored_outside_test", id=sim.id))
        unit_sims += parse_simulations(assessment_path, directives, rules, report, passing)
        adaptive += check_adaptive(assessment_path, a_text.splitlines(), unit["n"], sims, report)
        report.family = "activities"
        quizzes = [a for a in (unit.get("activities") or {}).get("assessment", []) if a.get("instrument") == "cuestionario"]
        quiz_objectives = {o for a in quizzes for o in a.get("objectives") or []}
        expected_q = rules["questions_per_objective"] * len(quiz_objectives)
        if questions < expected_q:
            report.warn(
                t("verify", "few_questions", questions=questions, expected=expected_q, per_objective=rules["questions_per_objective"])
            )
    else:
        report.family = "structure"
        report.error(t("verify", "file_missing", path=assessment_path.name))

    report.family = "simulations"
    places: dict[str, list[str]] = {}
    for n, sim_file, sim_line, sid, _, _ in sims:
        places.setdefault(sid, []).append(f"{t('verify', 'unit_word')} {n} {sim_file}:{sim_line}")
    for sid in sorted({sim.id for sim in unit_sims if sim.id}):
        if len(places.get(sid, [])) > 1:
            report.error(t("verify", "duplicate_simulation", id=sid, places=", ".join(places[sid])))
    report.family = "activities"
    check_misconceptions(course, unit, [(content_path.name, quiet), (assessment_path.name, assessment_directives)], unit_sims, report)
    report.family = "simulations"
    if decision_based and unit_sims:
        bible, problems = storymod.load(course)
        for problem in problems:
            report.error(problem)
        if bible is not None:
            cast = storymod.character_names(bible)
            for sim in unit_sims:
                people = [("character", sim.data.get("character"))] if sim.data.get("character") else []
                for sid, scene in (sim.data.get("scenes") or {}).items():
                    people += [(f"scenes.{sid}.characters", p.get("name")) for p in (scene or {}).get("characters") or []
                               if isinstance(p, dict)]
                for place, name in people:
                    if name and str(name).strip().casefold() not in cast:
                        report.error(f"{sim.id}: " + t("story", "unknown_character", place=place, name=name))
            for line_no, line in enumerate(text.splitlines(), 1):
                m = re.match(r"^\*\*(.+?):\*\*", line.strip())
                if m and in_dialog(text.splitlines(), line_no) and not storymod.is_learner(course, m.group(1)) \
                        and not storymod.is_anonymous(course, m.group(1)) and not storymod.avatar(course, m.group(1)) \
                        and storymod.canonical(course, m.group(1)) is None:
                    report.error(f"content.md:{line_no}: " + t("story", "unknown_speaker", name=m.group(1),
                                                                 learner=coursemod.tokens(course).get("learner", "")))
    report.family = "assembly"
    backend = coursemod.backend(course) if course.get("_project") else None
    checks = list(BACKEND_CHECKS)
    if backend == "creator":
        from coursekit.assemble import check_unit_fields

        errors, fitted = check_unit_fields(course, unit)
        checks.append(lambda _course, _unit: errors)
        for text in fitted:
            report.warn(t("verify", "assembly_warning", warning=text))
    elif backend == "html":
        from coursekit.htmlkit.build import check_unit as check_html_unit

        checks.append(check_html_unit)
    for check in checks:
        for err in check(course, unit):
            report.error(t("verify", "assembly_error", error=err))

    report.family = "words"
    if imported:  # the text is the client's: it is reused, not written again
        package = importermod.source_words(course["_dir"], unit["n"])
        growth = float(rules.get("import_max_growth") or 0)
        written = sum(sec.words for sec in sections)
        if package and growth and written > package * growth:
            report.error(t("verify", "unit_inflated", unit=unit["n"], words=fmt(written), package=fmt(package), times=growth))
        elif package and written < package * 0.5:
            report.warn(t("verify", "unit_trimmed", unit=unit["n"], words=fmt(written), package=fmt(package)))
    if imported and min_total:
        if total_words < min_total:
            report.warn(t("verify", "unit_short", unit=unit["n"], words=fmt(total_words), minimum=fmt(min_total), hours=fmt(unit["hours"])))
        elif rules.get("word_margin_max") is not None and total_words > min_total * (1 + float(rules["word_margin_max"])):
            report.warn(t("verify", "unit_long", unit=unit["n"], words=fmt(total_words), minimum=fmt(min_total), hours=fmt(unit["hours"])))
    report.summary = {
        "words": total_words,
        "min_words": min_total,
        "placeholders": len(placeholders),
        "placeholder_types": len(kinds),
        "formative_questions": content_questions,
        "bank_questions": questions,
        "simulations": len(unit_sims),
    }
    return report


def update_status(course: dict, unit: dict, report: Report) -> list[str]:
    """Move the unit forward when it passes, and back when its content changed or broke."""
    notes: list[str] = []
    current = unit.get("status") or "pending"
    target = current
    if not report.errors:
        if rank(current) < rank("verified"):
            target = "verified"
    elif rank(current) >= rank("verified"):
        target = "writing"  # verified content no longer passes
    elif current == "pending" and report.summary.get("words"):
        target = "writing"
    approval = next(
        (a for a in reversed(course.get("approvals") or []) if a.get("gate") == "content" and a.get("unit") == unit["n"]),
        None,
    )
    tokens = coursemod.tokens(course)
    ai_review = coursemod.ai_review_required(course)
    changed = changed_since_review(course["_dir"], unit, tokens) if ai_review and rank(current) >= rank("reviewed") else None
    if current == "approved" and approval:
        folder = coursemod.unit_dir(course["_dir"], unit["n"])
        now = {f.name: sha256_file(f) for f in (folder / "content.md", folder / "assessment.md") if f.exists()}
        if now != approval.get("files_sha256"):
            if changed:
                notes.append(t("verify", "changed_after_approval_parts", parts=", ".join(changed)))
            else:
                notes.append(t("verify", "changed_after_approval"))
            target = "writing" if report.errors else ("verified" if changed else "reviewed")
    if changed and not report.errors and rank(target) >= rank("reviewed"):
        notes.append(t("verify", "changed_after_review", parts=", ".join(changed)))
        target = "verified"
    review = None
    if not ai_review and not report.errors and rank(target) < rank("reviewed"):
        target, review = "reviewed", {"kind": "skipped", "at": timestamp()}  # no AI review in this project: verified is reviewed
        notes.append(t("verify", "review_skipped"))
    if target != current:
        old, new = set_unit_status(course["_dir"], unit["n"], target, review=review)
        if old != new:
            notes.append(t("verify", "status_change_course", current=current, target=target, old=old, new=new))
        else:
            notes.append(t("verify", "status_change", current=current, target=target))
        unit["status"] = target
    return notes
