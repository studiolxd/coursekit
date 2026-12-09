# Content format — `content.md` and `assessment.md`

Canonical format of a unit's content. The writing agent writes it, `coursekit verify` checks it
and the assembly turns it into the platform's blocks. Course language: {{language_name}}; the
format words below (section heading, objective tag, media placeholder) are in that language.

## 1. Structure of `content.md`

```markdown
# {{t_unit}} N — <unit title>

> unit header: duration, minimum pages and words, unit objectives (UN.1, UN.2…)

---

## {{t_section}} 1 — {{t_intro_title}} *(…)*
### Subsection
…
## {{t_section}} 2 — <title> *(…)*
…
*[{{t_objective}} UN.1 — Verb]*
…
## {{t_section}} N — {{t_summary_title}} *(…)*
```

- Each section opens with `## {{t_section}} N — <title> *(minimum)*`. Number, order, title and
  minimum come from the approved instructional design (`course.yaml › units › sections`): the
  minimum is {{words_per_hour}} words per hour of the section ({{pages_per_hour}} pages of
  {{words_per_page}} words).
- Each section becomes one lesson.
- Subsections with `###`. Prose, lists, Markdown tables and code blocks are converted as they are.
- Code blocks: write ```` ```bash ```` for commands (also PowerShell and `cmd`) and ```` ```text ```` for what a program prints or a
  conversation. Creator has no plain-text language, so a `text` block made only of commands is shown as `bash` and the rest
  uses the platform's automatic detection, which guesses badly with short code: keep outputs in `text` and commands in `bash`.
- The tag `*[{{t_objective}} UN.M — Verb]*`, one per line, closes each content section. It is
  editorial metadata: it is not published.

**Word count:** only text the learner reads counts. Media placeholders, objective tags, HTML
comments and the `:::` lines of directives do not count (the text inside a directive does).

Writing rules: {{language_name}}, {{address_rule}}, {{inclusive_rule}}, complete prose (no bare lists or unexpanded
outlines), **no emojis** (only `{{allowed_symbols}}` are allowed).

## 2. Interactive component directives

A component is written as a `:::name` … `:::` block and becomes one block of the assembly
platform. The full registry of directives, their block and when to use each one is
`coursekit config directives` (`directives` and `use`): it is the only valid list. Common
components that are not directives have their equivalent in `component_equivalents`.

Each content section includes **distinct** interactive directives in proportion to its hours
({{interactive_per_hour}} per hour, at least {{min_interactive_per_content_section}}). `note`,
`highlight` and `quote` do not count as interactive.

Internal structure (anything else fails at assembly):

| Directive | Internal structure |
|---|---|
| `accordion`, `tabs`, `carousel` | one `#### Title` per panel, tab or slide + Markdown text; optionally `{{k_icon}}: <name>` right under the title (an icon of the set of the project, shown small above the text when the panel carries no other medium) and one media placeholder (section 4). A list whose items each have a title and a description is written as `tabs` (two items) or `accordion` (more), and a process (steps in order) as `carousel`, one slide per step: never as a list |
| `timeline` | `#### <date> — <title>` per milestone (without " — ", all of it is the title) + text |
| `flashcards`, `flashcard-gallery` | `#### Front` + text of the back (at most {{card_max_words}} words). A glossary is a `flashcard-gallery`, never `flashcards`; with longer definitions, an `accordion` |
| `labelled-graphic` | `{{k_image}}: <exact title of the placeholder, as in `media/manifest.yaml`>` + `#### Point` + text; optional `{{k_position}}: x,y` (0–100) under each point. The placeholder goes in the same section, right before: the graphic shows the image (it does not also go alone) |
| `dialog` | `**Character:** line`, one per line |
| `carousel-quotes` | one quote per paragraph, with `— author` on its last line |
| `note` | optional `{{k_title}}: …`, optional `{{k_kind}}: {{w_tip}}` / `{{w_warning}}` / `{{w_info}}` / `{{w_example}}` (the icon of that kind of note) or `{{k_icon}}: <name>` (an icon of the set of the project) + text |
| `highlight` | text |
| `quote` | quote + `— author` on the last line |
| `reflection` | optional `{{k_title}}: …` + two or three open questions (summary section: what the learner did, what they would change, how they will apply it) |
| `word-search`, `wordle`, `hangman` | `- WORD` per line |
| `memory` | `- card content` per line |
| `pasapalabra` | `- A ({{w_starts}}): definition :: ANSWER` or `({{w_contains}})`; alternatives with `/` |
| `trivial` | `#### Category` + `{{k_question}}: …` blocks with `- [x]` / `- [ ]` options, separated by a blank line |

A plain blockquote (`> text`) becomes a highlight.

## 2.1 Simulations (`scenario`, `conversation`)

Decision-based courses (`course.yaml › design.approach: decision-based`) open every content section with a simulation; any
course may use them. The body is **YAML with a fixed schema in English**; only the texts are in {{language_name}}. It is not
counted as text: what is read on its longest path counts as words of its section, plus `decision_based.decision_seconds`
per decision (`coursekit config rules --course <CODE>`); scored simulations of `assessment.md` count in the activities section of the unit.

```markdown
:::scenario
id: call
title: The support call
skin: phone
objective: [U1.1, U1.2]
scored: true
state: {risk: 0, trust: 2, called: false}
scenes:
  begin:
    background: Marta's desk at ACME
    characters: [{name: Technician, expression: hurried}]
    text: |
      It is 9:10 and your phone rings. Someone from support needs your password
      "to migrate your mailbox before 10".
    checkpoint: true
    choices:
      - {text: I give it to him, goto: leak, effects: {risk: 3}, score: -2}
      - {text: I ask for his extension and call him back, goto: safe, set: {called: true}, score: 2}
      - {text: I check with my manager first, goto: safe, if: "trust >= 2 && !called", score: 1}
    hotspots:
      - {label: Sticky note on the monitor, area: [62, 30, 8, 6], goto: note, effects: {risk: 1}}
  note:
    text: Your password is written on the sticky note.
    next: [{if: "risk >= 1", goto: leak}, {goto: safe}]
  safe:
    text: The "technician" hangs up.
    ending: good
    debriefing: Checking through another channel breaks the trick.
  leak:
    text: Three days later your account sends 400 emails to customers.
    variants: [{if: "risk >= 4", text: "And the sticky note was still on the monitor."}]
    ending: bad
    debriefing: Urgency is the usual lever of social engineering.
:::
```

| Key | Value |
|---|---|
| `id` | unique in the course: lower case, digits and `_` (no `-`); the content reads its state as `id.variable` |
| `title` | title shown to the learner |
| `skin` | optional: `mail-desktop`, `mail-web`, `chat-workspace`, `messenger`, `phone`, `browser` |
| `screen` | with a `skin`, what the application shows (each scene may add its own `screen`); keys per skin below |
| `character` | `conversation` only, required: the person the learner talks to |
| `objective` | `U1.2` or a list: the objectives it practises (every objective of the unit, in decision-based courses) |
| `scored`, `weight` | counts for the grade (default `false`), and its weight among the scored ones (default 1) |
| `audio` | `true`: each scene is narrated (its `text`) in the voice of the character of a conversation or of the course; use it when listening adds something (a call, a conversation) |
| `pass_requires` | scored only: the condition every passing path meets (the key behaviour, e.g. `"reported"`); verify fails otherwise and warns when a good ending fails or a bad one passes |
| `state` | variables and their initial value (numbers, `true`, `false`) |
| `start` | first scene (default: the first one) |
| `scenes.<id>` | `skin` (optional: the scene happens in another application, e.g. from the chat to the email; it shows only its own `screen`; a scene with `background` happens in that place instead of on the screen), `text` (required), `background`, `layers` (`image`, `area`, `if`), `characters` (`name`, `expression`, `position`: `left`, `right` or `center`), `variants` (`if`, `text`: extra text when the condition holds), `checkpoint`, and **one** way out: `choices`, `hotspots`, `next` or `ending` |
| choice / hotspot | `text` (choice) or `label` + `area` `[x, y]` or `[x, y, w, h]` in % (hotspot); `goto`; optional `if`, `effects` (adds to variables), `set` (gives them a value), `score` (points, `+` or `-`), `feedback`, `error` (the id of the common error of `design/misconceptions.yaml` it represents) |
| hotspot `target` | instead of `area`, a part of the screen of the skin (keys per skin below) |
| `next` | moves on without a decision: list of `{if, goto}`, the first that holds |
| `symptoms` | diagnosis: what the learner observes (a list); the causes are the scene's `choices` |
| `clues`, `min_clues` | investigation: `{label, text}` the learner opens; the decisions appear after `min_clues` (default all); they change no state |
| `inbox` | sort messages: `categories`, `items` (`{text, answer}`), `points`, `store` (a `state` variable: how many right); goes on by `next` with conditions on `store`, never `choices` |
| `allocation` | share up to `total` among `options` (`{label, target: [min, max]}`, 1 to total, minimums ≤ total); `points`, `store` and `next` as an inbox |
| `ending` | `good`, `mixed` or `bad`, with its `debriefing` (required) |

- **Quote the texts** that hold `#` (a YAML comment after a space: the rest of the text is lost), `: ` or a comma inside
  `{…}`; `coursekit verify` fails on a `#` without quotes.
- **Conditions** use code syntax, the same in every language: `risk >= 3 && !called || trust < 2`; numbers, `true`, `false`,
  `+`, `-`, `==`, `!=`, `<`, `<=`, `>`, `>=`, `!`, `&&`, `||` and parentheses. Quote them in YAML.
- **Points:** each decision adds or subtracts `score`; the grade of a scored simulation is the points of the path over the
  maximum reachable, which `coursekit verify` computes. A scored simulation needs some path that earns points.
- **Consequences:** a decision changes the state; later scenes show it with `variants`, `layers` with `if`, conditional
  choices and `next`. Make the bad consequence appear later, as in real life, and give paths to recover.
- **Realism:** every option is something a real person would do; none is obviously right; the feedback explains, it does not
  preach. The debriefing says what happened, what an expert would have done and why.
- `background` and `layers.image` describe the image (one image per description in the whole course: repeat the same
  text to reuse it); portraits come from the cast of the story bible with the `expression` of each scene. They are not
  media placeholders.
- **Mechanics** beyond choosing, when the situation asks for them: a diagnosis (`symptoms` + choices), an investigation
  (`clues` before deciding), sorting a full inbox (`inbox`), sharing a limited resource (`allocation`). A task (inbox,
  allocation) is graded by how many things are right; plan its `next` for few, some and all right.
- `coursekit verify` walks every path: unknown scenes, unreachable scenes, dead ends (a state with no option left), endings
  without debriefing, undeclared variables, ids repeated in the course.

### Skins

The application is drawn in HTML with real text; it recalls the everyday ones but never write their brand names. `body` and
`text` are Markdown.

| Skin | `screen` | `target` |
|---|---|---|
| `mail-desktop`, `mail-web` | `app`, `account`, `folder`, `inbox` (list: `from`, `subject`, `preview`, `time`, `unread`), `message` (`from`, `address`, `to`, `subject`, `time`, `body`, `attachments`) | `sender`, `address`, `subject`, `attachment:N`, `link:N`, `inbox:N` |
| `chat-workspace` | `app`, `team`, `channel`, `channels`, `messages` (list: `from`, `time`, `text`, `me`) | `message:N`, `link:N` |
| `messenger` | `contact`, `status`, `messages` | `message:N`, `link:N` |
| `phone` | `caller`, `number`, `state` (`incoming`, `call`, `sms`), `time`, `messages` | `caller`, `number`, `message:N`, `link:N` |
| `browser` | `url`, `title`, `secure`, `body` | `url`, `lock`, `link:N` |

Skins of this project (`components/skins/`, usable as any other): {{project_skins}}.

In the chat skins (`chat-workspace`, `messenger`, `phone`) the `messages` of each scene add up along the path: each scene
writes only its new messages. Use a skin whenever the situation happens on a screen (an email, a chat, a call, a web page): spotting the signal in a
realistic screen (`hotspots` with `target`) is the decision. Addresses and domains are invented (`.example`).

### Adaptive blocks

Content after a simulation may change with what the learner decided:

```markdown
:::if call.risk >= 3
You gave your password to the "technician". Let us see which levers he used.
:::elif call.kind == "mixed"
You did not give it, but you doubted. Let us see what made you doubt.
:::else
You did not fall for it, but many people do. Let us see why.
:::
```

The first branch that holds is shown (`:::if`, then each `:::elif`, up to 10); `:::else` is required (it is the version
for everyone else and the one creator shows). A condition reads, of simulations that come before in the unit, their
variables (`id.variable`) and their result: `id.grade`, `id.score`, `id.maxScore`, `id.ending`, `id.kind` (`"good"`,
`"mixed"`, `"bad"`); texts in double quotes, only with `==` and `!=`. Never call a `state` variable grade, score,
maxScore, ending or kind. At most 500 characters per condition and 8 simulations per block; no scored simulation inside a
branch, and no block in `assessment.md`. The branches may hold any content and directives; the words of the `:::else`
branch count.

## 3. Question directives (practice activities and tests)

The directives with `role: question`: `single-choice`, `multi-select`, `true-false`, `sorting`,
`match`, `sorting-groups`, `fill-in-the-blank`, `order-words`, `short-answer`.

```markdown
:::single-choice
{{t_question_key}} U1.2
{{k_question}}: <question>
- [ ] <distractor> ‹<error id>›
- [x] <correct answer>
- [ ] <distractor> ‹<error id>›
{{k_feedback_correct}}: <why it is right, naming the answer by its content>
{{k_feedback_incorrect}}: <why the choice is wrong and the right one is right; which section to review>
:::
```

- The options and items of a question are one line of plain text with bold or italic at most: inline code, links and line
  breaks do not reach the learner in creator (they go as plain text). When the option is a command, write it in the
  question or the feedback, or name it in words.
- `single-choice` (exactly one `- [x]`) and `multi-select`: options `- [x]` / `- [ ]`. Each distractor ends with the id
  of the common error it represents, between `‹ ›` (`design/misconceptions.yaml`); the learner does not see it.
- `match`: lines `- term :: definition`. `sorting`: list in the right order. `order-words`:
  `- full sentence` per sentence. `sorting-groups`: `#### Category` + list of items.
  `true-false`: `{{k_answer}}: {{w_true}}|{{w_false}}`. `fill-in-the-blank`: blanks in `{{k_question}}:` as
  `{{{k_answer}}}` (several accepted: `{a/b}`). `short-answer`: `{{k_answers}}: a | b | c`.
- The options of `single-choice`, `multi-select` and `sorting-groups` are shown in a different order to each learner
  (`delivery › shuffle_options`). A question that must keep its order (a scale, a sequence) carries
  `{{k_shuffle}}: {{w_no}}`; never write the options counting on their order.
- Common keys: `{{t_question_key}}`, `{{k_question}}:`, `{{k_feedback_correct}}:`, `{{k_feedback_incorrect}}:`,
  `{{k_feedback}}:`. Each key on one line. Every question carries `{{t_question_key}}` and feedback.
- The feedback explains: the correct one why the answer is right, the incorrect one why the choice is wrong and why the
  right answer is right (then, which section to review). A bare "Correct" or "Review section 2" is not feedback.
- The feedback names an option by its content ("the right answer is the one that says…"), never by its position or letter
  ("the third one", "the first two", "option b") nor with "both", "all of the above" or "none of the above": the platform
  may shuffle the options. `coursekit verify` fails on it.

## 4. Media placeholders

Exact format (shown as a visible box until the asset is produced):

```markdown
> **[{{t_placeholder}} — <type>]**
{{placeholder_field_lines}}
```

A **job aid** (`{{t_job_aid}}`) has, after the fields, its text in Markdown on lines that start with `>` too (`> ## Check`,
`> - [ ] …`, `> 1. …`): it is printed to the PDF the learner downloads.

**Where it goes, and how it is laid out:**

- Alone, between paragraphs: a figure with its caption.
- **Beside its paragraph**: an image placeholder with a fifth field, `> **{{t_layout_field}}:** {{t_layout_beside}}`, goes beside
  the paragraph written right after it (one paragraph: the next ones go below, at full width). Before a list it takes the
  list; a paragraph that introduces a list (ending in a colon) takes its list along (the objectives of the introduction).
- **Several in a row**, with nothing between them: the images go together, as a grid (up to four) or a carousel of images.
- **Inside a panel** of `:::accordion`, `:::tabs` or `:::carousel` (after the `#### Title` of the panel, among its text): it
  becomes the medium of that panel, one per panel. A procedure on a screen is a carousel whose every step carries its capture.
  In any other directive a placeholder would be lost: `coursekit verify` fails.

**A video of an official channel** is not a placeholder: a line of its own, `> **[{{t_video}}]** <address> <what it shows>`
(YouTube, Vimeo or the address of a video file), becomes a player in the course, with the text after the address as its
caption.

Allowed types (what is written in the placeholder, and its id in the configuration): {{placeholder_types}}. Per unit: {{placeholders_per_hour}} placeholders per hour
of the unit and at least {{min_placeholder_types}} different types.

## 5. `assessment.md`

The summative activities of the unit, in order:

```markdown
## {{t_assessment}} N.M — <name>
### (objectives assessed · instructions for the learner · development · automatic marking and
###  scoring · attempts and feedback · question bank)
:::single-choice
…
:::
```

The unit test bank has {{questions_per_objective}} questions per objective assessed by
questionnaire. The learner sees the instructions, the simulations (wherever they are in the activity) and the question
bank, as written; the other subsections are for people. An activity made only of a scored simulation leaves its bank
empty, and it is graded by itself when the simulation ends (no submit button).
