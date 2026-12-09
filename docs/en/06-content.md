# Course content

How a course folder is laid out, the format of `content.md` and `assessment.md`, the interactive directives, and the rules `coursekit verify` enforces.

## Course folder

`coursekit new` creates the folder; every other file appears as the course moves through the workflow (see [02-workflow.md](02-workflow.md)).

```text
courses/PWD/
├── course.yaml                  record of the course: units, status, approvals, deliveries, history
├── brief/                       reference material (links.md, notes.md, sources/; text/ and index.md after `coursekit brief`)
├── decisions.md                 what people decided and checked: writing and review respect it
├── design/
│   ├── matrix.json              instructional design, exactly as exported from the platform
│   ├── PWD-instructional-design.xlsx   the file people review
│   ├── proposal-notes.md        notes of the design agent
│   ├── misconceptions.yaml      common errors per objective, signed with the design
│   ├── visuals.yaml             the visual plan: what the learner sees in each section, signed with the design
│   └── validation.json          validation findings (optional)
├── content/
│   └── unit-01/
│       ├── content.md           the lessons of the unit
│       └── assessment.md        summative activities and question bank
├── reviews/
│   └── unit-01-ai-review.md     report of the AI review
├── media/
│   ├── manifest.yaml            one entry per media placeholder
│   ├── scripts/ · src/ · files/ scripts, sources and produced files (see 07-media.md)
├── theme/                       own theme of the course (optional): tokens.json, tokens.css, maqueta.css (html backend)
├── assembly/
│   ├── unit-01.plan.json        generated plan, creator backend (see 08-assembly.md)
│   ├── unit-01.applied.json     what is loaded in the platform, creator backend
│   └── html/unit-01/            package built by the html backend (generated, not versioned)
└── delivery/
    └── PWD-U01-v1.0-scorm12.zip SCORM packages
```

`coursekit new` creates `brief/`, `design/`, `content/`, `media/` (with an empty `manifest.yaml`), `reviews/`, `decisions.md` and `course.yaml`. `assembly/` appears with the first `coursekit assemble plan` (creator backend) or `coursekit assemble build` (html backend) and `delivery/` with the first package. `theme/` exists only if the course has a theme of its own (`/define-theme PWD`); without it the course uses the project's `theme/` (next to `courses/`), which holds the design tokens every course inherits.

Two more folders of the project matter to the html backend, both next to `courses/` and both written by people:

| Path | What it is |
|---|---|
| `theme/maqueta.css` | The stylesheet that restyles the package of the html backend (the "maqueta"). A course can have its own in `courses/PWD/theme/maqueta.css`; it goes over the project's. `coursekit theme import theme/maqueta.css` derives the design tokens from its CSS variables |
| `components/` | Extra `*.css` (styles added to every package) and `*.js` (behaviour bundled into the player) of the project. Optional |

Both are explained in [Styles](08-assembly.md#styles).

### Who writes what

| Path | Created by | Changed by |
|---|---|---|
| `course.yaml` | `coursekit new` | coursekit commands write `units`, `status`, `history`, `approvals` and `deliveries`; people and agents fill `owners`, `links`, `design` and `slxd`. Do not edit `units` or `approvals` by hand |
| `design/*` | design agent | design agent. `matrix.json` is never edited by hand: signing the design records its hash |
| `content/unit-NN/*.md` | `coursekit sync` (skeleton, only when missing) | writer agent; people for editorial changes |
| `reviews/unit-NN-ai-review.md` | reviewer agent | reviewer agent |
| `media/manifest.yaml` | `coursekit media extract` | `coursekit media extract` and `coursekit media set` |
| `media/scripts`, `src`, `files` | media agent | media agent |
| `theme/{tokens.json,tokens.css}` (project) and `courses/<CODE>/theme/{tokens.json,tokens.css}` (course) | `coursekit theme import` (run by `/define-theme`) | `coursekit theme import` again, `coursekit theme tokens` for the CSS. Never by hand: they are derived from the theme of the platform and carry its `origin` (theme id, name, version, date). `course.yaml › slxd.theme_id` is written by the import for a course with its own theme |
| `theme/maqueta.css` and `courses/<CODE>/theme/maqueta.css`, `components/*` (html backend) | People | People. They are the one place where the look of the html package is written; the package itself is never edited |
| `assembly/*.json` | `coursekit assemble` (creator backend) | `coursekit assemble` (never by hand) |
| `assembly/html/` | `coursekit assemble build` (html backend) | `coursekit assemble build` rebuilds it from scratch; it is generated and git-ignored |
| `delivery/*.zip` | assembly agent (download, creator backend) or `coursekit assemble build --version` (html backend) | recorded with `coursekit delivery add` |
| `brief/` | `coursekit new` | people drop material in it; `coursekit brief` converts it |
| `decisions.md` | `coursekit new` (or `coursekit brief`) | people, or an agent a person dictates it to |

Approvals (`approvals` in `course.yaml`) are written only by `coursekit approve`, and only a person runs it.

### Course decisions

`courses/PWD/decisions.md` is the record of what a person has already decided or checked in the course, so that writing and review do not open it again. `coursekit new` creates it, in the language of the interface, and `coursekit brief CODE` creates it in a course made before it existed. It has two parts:

- **Decisions**: one line each, with the date and who took it (`- 2026-10-18 · Ana: the heading of the units stays as it is`).
- **Checked interface labels**: the texts of the real interface (menus, buttons, tabs, options) as they appear in the version the course teaches, checked by a person (a capture, the application open). The writer uses them exactly as they are; the reviewer does not question them, and a label of the unit that differs from them is a finding.

A person writes it, or an agent when a person dictates it in the conversation, never an agent on its own; to change a decision, change its line. The reviewer never proposes against it, and before repeating a proposal of an earlier review it checks it against the current state of the unit, of the design and of this file: what has been done or decided leaves the list of proposals awaiting a decision.

## Content language and UI language

| | Setting | What it controls |
|---|---|---|
| Content language | `content_language` in `project.yaml` (`language` in `course.yaml` overrides it per course; `coursekit new --language`) | The words of the content format (section heading, objective tag, placeholder, field names), the skeleton templates, the number format (`5,000` in English, `5.000` in Spanish), the language the agents write in and the form of address (`tu` / `usted` / `you`) |
| UI language | `ui_language` in `project.yaml`; `COURSEKIT_LANG` in `.env` overrides it for one person | Messages of coursekit (including the findings of `verify`), review reports, design notes and the language of the catalog Excel |

Both take `es` or `en`. If `ui_language` is not set, `content_language` is used. A course language such as `es-ES` is read as `es`.

## Format of `content.md`

The format words below come from `src/coursekit/lang/en.yaml` and `es.yaml`. `verify`, `outline`, `media` and `assemble` all read them, so the headings must be typed exactly as shown. The words of the content are the ones of the course language: do not mix them (see [Resource types and directive keys by language](#resource-types-and-directive-keys-by-language)).

| Element | English content | Spanish content |
|---|---|---|
| Unit title | `# Unit N — <title>` | `# Unidad N — <título>` |
| Section heading | `## Section N — <title> *(min. 1,000 words)*` | `## Apartado N — <título> *(mín. 1.000 palabras)*` |
| Objective tag | `*[Objective U1.2 — Verb]*` | `*[Objetivo U1.2 — Verbo]*` |
| Media placeholder | `> **[MEDIA ASSET — <type>]**` (`<type>`: `Image`, `Infographic`…) | `> **[RECURSO MULTIMEDIA — <tipo>]**` (`<tipo>`: `Imagen`, `Infografía`…) |
| Placeholder fields | `Title`, `Description`, `How it is made`, `Specifications` | `Título`, `Descripción`, `Cómo se elabora`, `Especificaciones` |
| Assessment activity heading | `## ASSESSMENT ACTIVITY N.M — <name>` | `## ACTIVIDAD DE EVALUACIÓN N.M — <nombre>` |
| Question objective key | `objective:` | `objetivo:` |
| Other directive keys and words | `question:`, `answer:`, `feedback-correct:`, `true`/`false`, `(starts)` | `pregunta:`, `respuesta:`, `feedback-correcto:`, `verdadero`/`falso`, `(empieza)` |
| Introduction title (default) | `Introduction and objectives` | `Introducción y objetivos` |
| Summary title (default) | `Summary` | `Resumen` |

### Unit header and sections

`coursekit sync` writes the skeleton. Replace each `<!-- kind … -->` comment with the content of that section:

```markdown
# Unit 1 — Passwords that protect

> **Duration:** 1 hours · **Minimum pages:** 10 · **Minimum words:** 5,000
> **Unit objectives:**
> - **U1.1** — Create strong passwords
> - **U1.2** — Identify weak passwords

---

## Section 1 — Introduction and objectives *(min. 1,000 words)*

<!-- kind: intro -->

## Section 2 — What makes a password strong *(min. 3,000 words)*

<!-- kind: content · objectives: U1.1, U1.2 -->
```

- The number, order and title of each section come from the approved design. The `*(min. …)*` part is optional and informative. The dash can be `—` or `-`.
- Each section becomes one lesson. Use `###` for subsections; prose, lists, Markdown tables and code blocks are converted as they are.
- Every section has a `kind`: `intro` (first section, when `design.intro_section` is `true`), `summary` (last section, when `design.summary_section` is `true`), `content` (it develops objectives) or `activities` (no objectives: learning activities).
- Complete prose, no bare lists, **no emojis** (see the allowed symbols below). Only the emoji rule is checked by `verify`; the quality of the prose is an editorial rule.

### Objective tags

Every `content` section ends with one tag per objective it covers, one per line:

```markdown
*[Objective U1.1 — Create]*
*[Objective U1.2 — Identify]*
```

The tag is editorial metadata: it is not published. `verify` reads the ids (`U1.1`) to check that each objective of the unit is covered at least once. It only requires one tag per `content` section (tags in other kinds of section are not read) and every unit objective tagged somewhere: it does not compare the tags with the objectives the design gives to that section, nor check that an id exists.

### Media placeholders

A placeholder reserves the place of an image, video or other resource until it is produced:

```markdown
> **[MEDIA ASSET — Image]**
> **Title:** Sticky note on a monitor
> **Description:** A password written on a note stuck to a screen.
> **How it is made:** Licensed stock photo.
> **Specifications:** 1280x720 px, alt text required.
```

The four fields are mandatory. The `<type>` is one of eleven resource types, written with the word of the course language (in English: `Image`, `Illustration`, `Icon`, `Video`, `Animated GIF`, `Infographic`, `Diagram`, `Interactive simulation`, `Interactive terminal demo`, `Audio`, `Job aid`; the Spanish words are in the table below). Each type also has an id (`image`, `illustration`, `icon`, `video`, `animated_gif`, `infographic`, `diagram`, `simulation`, `terminal_demo`, `audio`, `job_aid`) used in the configuration and the manifest. A **job aid** (a checklist or a quick guide the learner downloads as a PDF) has, after the four fields, its text in Markdown on lines that also start with `>` (`> ## Check`, `> - [ ] …` for a checkbox, `> 1. …`); its words do not count, and `verify` fails when it has none (see [Job aids](07-media.md#job-aids)). Production is explained in [07-media.md](07-media.md).

**Where a resource goes and how it is laid out.** Alone between paragraphs, it is a figure with its caption. An image placeholder with a fifth field, `> **Layout:** beside the text` (in a Spanish course `> **Disposición:** junto al texto`), goes beside the paragraph written right after it, and only that one: the paragraphs after it go below, at full width. Beside a list it takes the list; a paragraph that introduces a list (it ends with a colon) takes its list along, as the objectives of an introduction. Several placeholders in a row, with nothing between them, go together: as a grid up to four images, as a carousel of images beyond. Inside a panel of `:::accordion`, `:::tabs` or `:::carousel` (among the text of a `#### ` panel) a placeholder becomes the medium of that panel, one per panel: a procedure on a screen is a carousel whose every step carries its capture. In any other directive it would be lost, and `coursekit verify` fails; it fails too with two placeholders in one panel. Placeholders inside panels are numbered with those of their section, in the order they are written.

**The visual plan.** The design decides what the learner will see in each section, in `design/visuals.yaml`, signed with it by `coursekit approve design` (a later change asks for a new signature, as one of `matrix.json`):

```yaml
U1.S2:                         # unit 1, section 2, as `coursekit sync CODE --check` prints it
  - {type: image, what: Capture of the settings window, with the minimum length field}
  - {type: infographic, what: Length against complexity, side by side}
```

`coursekit sync` shows each section's plan in its skeleton (`<!-- kind: content · … · visuals: Image: …; Infographic: … -->`), the writer writes a placeholder for each one, and `coursekit verify` warns when a section carries fewer visual resources than its plan, or when a key is not a section or a type is not visual.

**Visual support.** Every section is seen, not only read, and interactives are not images. Before writing one, the writer decides what the learner will see in it, by the kind of content: a capture of the application for each step of a procedure on a real screen; a photograph (an `Image`) of a situation of work, a place or an object, never a generic one; an `Illustration` of an idea, in the line of the reference illustrations of the brand; an `Icon` made large for one idea in one sign; an infographic or a diagram for a comparison, a structure or a process at a glance; a video or an animated GIF for what moves. The introduction and the summary always carry one (the introduction, an illustration beside its objectives: with `Layout: beside the text`, the sentence that introduces them, ending in a colon, and their list go beside it); a content section left without any says why, with a comment where it would have gone, only when no picture would help:

```markdown
<!-- NO IMAGE: a definition of three lines -->
```

(in a Spanish course, `<!-- SIN IMAGEN: … -->`). Interactives do not count. `coursekit verify` checks it (`content.visual_types`, `visual_sections` and `visual_decision`) and warns, never fails, when a unit falls short: a content section with one visual for more than `visual_per_words` words of its own, a unit with fewer than `photos_per_unit` photographs or captures (`photo_types`) or with fewer than one for every `photo_per_words` words of its content sections, a unit whose three or more photographs all open their section (a photograph goes where the text describes the situation it shows: at the start, in the middle or at the end), and a unit with three visuals or more of which over `visual_mix_max` are infographics or diagrams (`drawn_types`); see [Rules and real numbers](#rules-and-real-numbers). The AI review adds the placeholders that are missing and judges whether each one carries its idea. An image that only sets the scene is worth having too: "decorative" only means it has no alternative text ([Decorative images](07-media.md#decorative-images)).

### What counts as a word

Only text the learner reads counts: the placeholder box (its `>` lines, up to the first line that does not start with `>`), objective tags (each on a line of its own), HTML comments and the `:::` lines of directives are left out. The text *inside* a directive does count, and so does a plain blockquote (`> text`). Words are the whitespace-separated tokens of what is left, so a list marker, a `####` or the pipes of a table count as one each. They are counted per section; the unit header is not counted.

`coursekit outline` shows a different, approximate figure: it counts every word of the section without comments, including placeholder boxes, tags and directive names, so it is higher than the figure of `verify`. The number that counts is the one `verify` prints.

### Resource types and directive keys by language

Some words of the format are written in the language of the course, but the configuration and the manifest must not depend on that language. So a resource type has an **id** (always in English, the same in every course) and a **word** per content language (`media_types` in `src/coursekit/lang/<code>.yaml`):

| Id | Spanish content | English content |
|---|---|---|
| `image` | `Imagen` | `Image` |
| `illustration` | `Ilustración` | `Illustration` |
| `icon` | `Icono` | `Icon` |
| `video` | `Vídeo` | `Video` |
| `animated_gif` | `GIF animado` | `Animated GIF` |
| `infographic` | `Infografía` | `Infographic` |
| `diagram` | `Esquema/Diagrama` | `Diagram` |
| `simulation` | `Simulación interactiva` | `Interactive simulation` |
| `terminal_demo` | `Demo interactiva en terminal` | `Interactive terminal demo` |
| `audio` | `Audio` | `Audio` |
| `job_aid` | `Ayuda de trabajo` | `Job aid` |

- In `content.md` you write the **word** of the course language in the placeholder (`> **[MEDIA ASSET — Infographic]**`). Case and surrounding spaces do not matter, but accents do: in a Spanish course `Video` and `Infografia` are errors, only `Vídeo` and `Infografía` are accepted. The dash of the placeholder heading can be `—` or `-`.
- Everywhere else the **id** is used: `content.placeholder_types` in `config/rules.yaml`, the keys of `types` and the `uses_theme` list in `config/media.yaml` (see [04-configuration.md](04-configuration.md)), and `type` in `media/manifest.yaml › assets`. `coursekit media extract` converts the word to the id, so the manifest is the same whatever the language of the course.
- A word of the other language is an error: in an English course, `Infografía` fails with `unknown or not allowed placeholder type 'Infografía' (use: Image, Video, Animated GIF, …)`.

The keys of the `key: value` lines inside directives, and the few words some of them take, follow the content language too (`directive_keys` and `directive_words` in the same file; the objective key is `question_objective_key`):

| Used for | English content | Spanish content |
|---|---|---|
| Question text | `question:` | `pregunta:` |
| Answer of `true-false` | `answer:` | `respuesta:` |
| Accepted answers of `short-answer` | `answers:` | `respuestas:` |
| General, correct and incorrect feedback | `feedback:` · `feedback-correct:` · `feedback-incorrect:` | `feedback:` · `feedback-correcto:` · `feedback-incorrecto:` |
| Image of `labelled-graphic` | `image:` | `imagen:` |
| Position of a point | `position:` | `posición:` |
| Title of `note` | `title:` | `título:` |
| Kind of `note` and icon of a note or a panel | `kind:` (`tip`, `warning`, `info`, `example`) · `icon:` | `tipo:` (`consejo`, `aviso`, `información`, `ejemplo`) · `icono:` |
| Objective of a question | `objective:` | `objetivo:` |
| Shuffle the options of a question (`single-choice`, `multi-select`, `sorting-groups`) | `shuffle: yes` · `shuffle: no` | `barajar: sí` · `barajar: no` |
| Value of `true-false` | `true` · `false` | `verdadero` · `falso` |
| Mode of a `pasapalabra` item | `(starts)` · `(contains)` | `(empieza)` · `(contiene)` |

The directive **names** (`:::single-choice`, `:::tabs`…) are the same in both languages. A key that belongs to the other language is not ignored: `coursekit assemble plan` and `coursekit verify` fail with `the key 'pregunta:' belongs to the language 'es'; this course uses: …` and list the valid ones. The format reference that the agents read (`.coursekit/docs/content-format.md`) shows the words of the course language. A new language needs `media_types`, `directive_keys` and `directive_words` in its `lang/<code>.yaml` (see `CONTRIBUTING.md`).

### Videos of official channels

A video of an official channel (the maker of the application, the body behind a regulation) is written as a line of its own, not as a placeholder:

```markdown
> **[Video]** https://www.youtube.com/watch?v=abc123 How to set the minimum length of a password
```

The label is `Video` or the word of the course language (`Vídeo`); the text after the address is its caption. A YouTube or Vimeo address, or the address of a video file, becomes a player in the course (`VIDEO` with `videoUrl` in creator; the privacy-enhanced player of YouTube, `youtube-nocookie.com`, in the html backend, with the address under it for an LMS without internet); any other address stays as text. The writer finds them with [`coursekit videos find`](03-commands.md#coursekit-videos) among the official channels of `rules › videos › channels`; on a site `rules › forbidden` lists, the video has to be approved or proposed in `coursekit videos`, or `verify` fails.

### Doubts and VERIFICAR markers

When the writer cannot confirm a fact (a version, a command, an option, a product name) from the reference material in `brief/`, it looks for its official source with `coursekit research --fact` and, when it finds one, adds it to `brief/links.md` and cites the brief (the review approves or removes it). When it finds none, it does not invent the fact: it leaves `<!-- VERIFICAR: what to check -->` next to the text. It is an HTML comment, so it is not counted as words and is not published. `coursekit verify` does not look for these markers, and a unit passes with them still in: they are a convention between the writer and the reviewer. The reviewer finds each one, resolves it with the material or an official source it finds (a claim that contradicts the material is a blocking finding) and removes it. In [handoff mode](02-workflow.md#handoff-mode), where nobody can be asked, the doubts stay written in the units and in the reports. The improvements that change the approach are not applied by the reviewer: they go under "Proposals awaiting a human decision" in `reviews/unit-NN-ai-review.md`, for the person to resolve before signing.

## Format of `assessment.md`

The summative activities of the unit, in the order they are done. One `##` heading per activity of the design, with these `###` subsections:

```markdown
# Unit 1 — Assessment activities

## ASSESSMENT ACTIVITY 1.1 — Unit test
### Objectives assessed
### Instructions for the learner
### Development and implementation
### Automatic marking and scoring
### Attempts and feedback
### Question bank
```

| English | Spanish |
|---|---|
| `Objectives assessed` | `Objetivos que evalúa` |
| `Instructions for the learner` | `Instrucciones para el alumnado` |
| `Development and implementation` | `Desarrollo e implementación` |
| `Automatic marking and scoring` | `Corrección automática y puntuación` |
| `Attempts and feedback` | `Intentos y retroalimentación` |
| `Question bank` | `Banco de preguntas` |

The assembly loads only what is under **Instructions for the learner** and **Question bank** (text and directives) into the platform's assessment lesson; the other subsections document the activity for the team. Put the question directives (see below) in the bank. Every question carries the objective key and feedback.

- `verify` does not check the headings of `assessment.md`, but the assembly matches them exactly, with the words of the course language: a misspelled `### Question bank` loads no questions. One assessment lesson is built per `## ASSESSMENT ACTIVITY` heading.
- `verify` counts every question directive of the file, wherever it is. One placed in another subsection counts for `verify` but never reaches the learner.
- The pass mark, the attempts and the weight of a test are not read from the Markdown: they come from its assessment activity in the design (`notaAprobado`, `intentosMax`, `peso`) and, for what the design leaves empty, from `course.yaml › design.grading` (`passing_score` and `attempts`; see [Grading of a test](08-assembly.md#grading-of-a-test)). The subsections `Automatic marking and scoring` and `Attempts and feedback` only document the activity.

## Directives

A directive is a block that becomes one interactive element of the course:

```markdown
:::tabs
#### Length
Length matters more than complexity.
#### Uniqueness
Never reuse a password.
:::
```

`:::name` opens the block and a line with only `:::` closes it. Directives cannot be nested (only the [adaptive blocks](#adaptive-blocks) hold other directives), and lines inside code fences are ignored. The registry lives in `src/coursekit/defaults/directives.yaml`; a project can change it in `config/directives.yaml` (its complete copy is in `config/directives.example.yaml`).

### Roles

| Role | Meaning |
|---|---|
| `interactive` | Counts towards the interactive minimum of a `content` section |
| `question` | Practice or assessment question; needs the objective key |
| `static` | Highlighted text; does **not** count as interactive |
| `simulation` | A decision-based simulation (`scenario`, `conversation`); its body is YAML (see [Simulations](#simulations)); counts as interactive |

### Directive table

| Directive | Creator brick | Role | Use | Html backend |
|---|---|---|---|---|
| `accordion` | `ACCORDION` | interactive | Long content split into collapsible sections opened on demand | ✔ |
| `tabs` | `TABS` | interactive | Alternative views of related content in tabs | ✔ |
| `carousel` | `CAROUSEL` | interactive | Step-by-step slides, with optional cover and summary | ✔ |
| `carousel-quotes` | `CAROUSEL_QUOTES` | interactive | Rotating set of quotes or testimonials | ✔ |
| `flashcards` | `FLASHCARD_CAROUSEL` | interactive | Memorise and recall, one card at a time (term ↔ definition) | ✔ |
| `flashcard-gallery` | `FLASHCARD_GALLERY` | interactive | Grid of cards to self-assess recall | ✔ |
| `labelled-graphic` | `LABELLED_GRAPHIC` | interactive | Image with hotspots that explain its parts (diagrams) | ✔ |
| `timeline` | `TIMELINE` | interactive | Chronological or sequential facts or steps | ✔ |
| `dialog` | `DIALOG` | interactive | Scripted conversation between characters (role play, worked examples) | ✔ |
| `word-search` | `WORD_SEARCH` | interactive | Word search; vocabulary reinforcement | ✔ |
| `wordle` | `WORDLE` | interactive | Guess the word; vocabulary | ✔ |
| `hangman` | `HANGMAN` | interactive | Hangman; vocabulary | ✔ |
| `pasapalabra` | `PASAPALABRA` | interactive | Letter wheel with one clue per letter; broad review of a topic | ✔ |
| `memory` | `MEMORY` | interactive | Matching pairs; recall and association | ✔ |
| `trivial` | `TRIVIAL` | interactive | Trivia by category; gamified review | ✔ |
| `single-choice` | `SINGLE_CHOICE` | question | Check understanding with a single correct option | ✔ |
| `multi-select` | `MULTI_SELECT` | question | Assess when several options can be correct | ✔ |
| `true-false` | `TRUE_FALSE` | question | Quick check of a statement | ✔ |
| `sorting` | `SORTING` | question | Put items in the correct sequence | ✔ |
| `match` | `MATCH` | question | Pair items on the left with items on the right | ✔ |
| `sorting-groups` | `SORTING_GROUPS` | question | Classify items into their categories | ✔ |
| `fill-in-the-blank` | `FILL_IN_THE_BLANK` | question | Recall specific words inside a sentence (blanks) | ✔ |
| `order-words` | `ORDER_WORDS` | question | Rebuild sentences from scrambled words | ✔ |
| `short-answer` | `SHORT_ANSWER` | question | Free answer compared with a list of accepted answers | ✔ |
| `note` | `NOTE` | static | Note, tip or warning set apart from the main text | ✔ |
| `highlight` | `HIGHLIGHT` | static | Highlight a key idea | ✔ |
| `quote` | `QUOTE` | static | Quote from an expert or source, with attribution | ✔ |
| `reflection` | `NOTE` | static | Closing reflection of a unit: open questions on what the learner did, what they would change and how they will apply it | ✔ |

The games (`word-search` to `trivial`) count as interactive; use them sparingly, for review or reward. They are practice: nothing is graded nor sent to the LMS. Every directive, games included, is built as described in [Components](08-assembly.md#components). A plain blockquote (`> text`) that is not a placeholder becomes a `HIGHLIGHT` brick.

Everything else in Markdown maps to a brick without a directive: paragraphs to `TEXT`, `###`–`######` headings to `HEADING`, lists to `LIST`, tables to `TABLE`, code fences to `CODE`. Media placeholders are explained in [07-media.md](07-media.md).

### Internal structure

Anything that does not follow these shapes fails when the unit is converted (`verify` reports it).

| Directive | Internal structure |
|---|---|
| `accordion`, `tabs`, `carousel` | One `#### Title` per panel, tab or slide, followed by Markdown text; optionally `icon: <name>` right under the title (an icon of the set of the project, small above the text when the panel carries no other medium) and one media placeholder |
| `timeline` | `#### <date> — <title>` per milestone (without ` — `, the whole line is the title) + text |
| `flashcards`, `flashcard-gallery` | `#### Front` + text of the back |
| `labelled-graphic` | `image: <exact title of the image placeholder>`, then `#### Point` + text; optional `position: x,y` (0–100) under each point |
| `dialog` | `**Character:** line`, one per line |
| `carousel-quotes` | One quote per paragraph, with `— author` on its last line |
| `note` | Optional `title: …` line (default title: `Note`), optional `kind: tip`, `warning`, `info` or `example` (the icon of that kind of note, `media › icons › note`) or `icon: <name>` (an icon of the set of the project) + text |
| `highlight` | Text |
| `quote` | Quote + `— author` on the last line |
| `reflection` | Optional `title: …` line (default title: `Think it over`) + two or three open questions; it goes in the summary section |
| `word-search`, `wordle`, `hangman` | `- WORD` per line |
| `memory` | `- card content` per line |
| `pasapalabra` | `- A (starts): definition :: ANSWER` (or `(contains)`) per line; the answer takes alternatives separated by `/` (`ANSWER/OTHER`) |
| `trivial` | `#### Category`, then blocks with `question: …` and `- [x]` / `- [ ]` options, separated by a blank line |

The `image:` of a `labelled-graphic` is matched against the title of a resource in `media/manifest.yaml`, so the placeholder must exist in the manifest (run `coursekit media extract` first) and be produced. Otherwise `assemble` only warns (`labelled-graphic: image 'X' not produced yet`) and the graphic has no image. Only the lines before the first `####` are keys of the graphic itself; a `position:` goes under the point it belongs to. The media agent gives the positions looking at the image and `coursekit media anchors` draws a crosshair where each point goes, which stays in the image ([Images with points](07-media.md#images-with-points)).

An image is either seen or explored, never both. The placeholder of a `labelled-graphic` goes in the same section, right before it, and only declares the resource: the graphic shows the image, which `assemble` does not also put alone (while it is not produced, the placeholder keeps its note). `verify` warns when the graphic names a placeholder of another section, which would show the image alone there. The image of a graphic is a base for the points, not an infographic: the parts with short labels, and what each part means in its point. When an idea is understood at a glance (a comparison, a process), it is an infographic on its own and the section takes another interactive.

Inside a directive, a line that starts with a lowercase word and a colon (`tip: …`) is read as a key, not as text. In `note`, `highlight`, `quote` and `carousel-quotes` it is silently removed from the published text; in the other directives a key of the other language raises the error described above. Write `Tip:` with a capital or reword the sentence. Keys go on a line of their own, not after a list marker.

### Question directives

```markdown
:::single-choice
objective: U1.1
question: Which password is the strongest?
- [ ] Summer2024!
- [x] correct horse battery staple river
- [ ] P@ssw0rd
feedback-correct: Length and randomness win.
feedback-incorrect: Review the section on length.
:::
```

| Directive | Body |
|---|---|
| `single-choice` | Options `- [x]` / `- [ ]`; exactly one `- [x]` |
| `multi-select` | Options `- [x]` / `- [ ]` |
| `true-false` | `answer: true` or `answer: false` |
| `sorting` | A list in the right order |
| `match` | Lines `- term :: definition` |
| `sorting-groups` | `#### Category` + list of its items |
| `fill-in-the-blank` | Blanks written in `question:` with the correct word in braces, as `{long}` (several accepted answers: `{a/b}`); there is no `answer:` line |
| `order-words` | One `- full sentence` per sentence |
| `short-answer` | `answers: a \| b \| c` |

Each key goes on one line. The key names inside directives (`question:`, `answer:`, `answers:`, `feedback-correct:`, `feedback-incorrect:`, `feedback:`, `title:`, `image:`, `position:`, `shuffle:`) and the objective key (`objective:`) are the ones of the content language shown here; a Spanish course writes `pregunta:`, `respuesta:`, `objetivo:`… (see [Resource types and directive keys by language](#resource-types-and-directive-keys-by-language)). Mixing languages is an error.

The options of a `single-choice`, a `multi-select` or a `sorting-groups` are shown in a different order to each learner, in the practice and in the tests (`delivery › shuffle_options`, see [Configuration](04-configuration.md)). A question that must keep its order (a scale from less to more, options that only read well in sequence) says so with `shuffle: no`; one that must be shuffled when the course does not, with `shuffle: yes`. The key goes only in those three directives (in another one it is an error) and takes the words of the course language.

`question:` is required, but `verify` only warns when `objective:` is missing. A question without `question:`, a `multi-select` with no `- [x]`, a `match` with no `::` pair or a `short-answer` without `answers:` passes `verify` and is published empty or broken, so check them by hand. `objective:` takes a unit objective id (`U1.1`); its value is not validated. Every question should also carry feedback (`feedback-correct:`, `feedback-incorrect:` or `feedback:`); that is an editorial rule that `verify` does not check.

The text the learner reads names the objectives by what they say, never by their id: the introduction lists "Break a project down into small tasks", not "U6.1 — Break a project down…". The ids go only in the objective tags, the `objective:` key of the questions, the simulations and the comments; `verify` gives an error for an id anywhere else in `content.md`.

What `verify` cannot check, the writer follows and the review checks (skills `content-writing` and `content-review`):

- Only the interface, the rule or the product as it is in the version the course teaches: never what it used to be ("it has been removed", "it used to be called"), unless the change is what the objective teaches.
- A glossary goes as `:::flashcard-gallery` (cards in a grid), never as the carousel `:::flashcards`; when its definitions do not fit in a card (over `content.card_max_words`), the whole glossary goes as `:::accordion` (`verify` warns of a card too long).
- A list whose items each have a title and a description is never a list: two items go as `:::tabs`, more as `:::accordion`, one `#### Title` per item. A process (steps in order) always goes as `:::carousel`, one slide per step, never as a numbered list; a job aid keeps its numbered steps (`verify` warns when it finds one of these lists).
- A `sorting` or `order-words` question has only one defensible order, and its correct feedback says why.
- The test bank puts the learner in new situations, not those of the practice (`verify` warns when a bank question shares too many words with a practice question, `rules › content.bank_practice_overlap`).
- Every feedback is pedagogical: the correct one says why the answer is right, the incorrect one why the choice is wrong and why the right answer is right (the calculation, the reason), because whoever fails reads it too; "Correct" or "Review section 2" alone is not feedback. It names the options by their content ("the right answer is the one that says…"), never by their position or letter, nor with "both", "all of the above" or "none of the above" (`verify` gives an error for the positional ones); the text before an activity does not give the answer; a `fill-in-the-blank` accepts the synonyms a learner would write and never asks for a name the content made up.
- Each learning activity keeps the type the design gives it (`verify` warns when its section has none of the directives of `directives › activity_types`; a `hotspot_analysis` is a scenario with `hotspots`, not a multi-select).
- When the design is out of date (it contradicts the brief, the notes, `decisions.md` or the real interface), the writer follows it, marks the spot with `<!-- VERIFICAR -->` and lists it in its summary under "Design out of date" for a person to decide; it never writes around it.
- The specifications of a media placeholder respect the style guide of the media (`theme/branding/media-style.md`), which the writer reads before describing a resource.

### Common errors

What the audience gets wrong today, and why, is part of the design: `design/misconceptions.yaml` lists, per objective,
at least `misconceptions.per_objective` common errors (2 by default), written by the design agent in the course
language and signed with the design. The content puts every error of a unit's objectives in front of the learner and
explains it:

```yaml
U1.1:
  short: Thinking eight characters are enough if they have symbols
  year: Changing only the year of the usual password
U1.2:
  pet: Using the pet's name because nobody knows it
```

- In `single-choice` and `multi-select`, each distractor is one of those errors and ends with its id between `‹ ›`:
  `- [ ] Summer2024! ‹year›`. The learner never sees it (it is removed when assembling) and the feedback says why the
  option is wrong.
- In a simulation, a decision that represents one says so with `error: year`; its `feedback` or the debriefing
  explains it. `coursekit paths` shows it next to the decision.

`coursekit verify` fails when an error of the unit's objectives appears in no distractor or decision of the unit, when a
`‹id›` or `error:` is not in the file, and when the right option carries one; it warns of distractors and of decisions
that lose points without one. Without the file it only warns (a course signed before it existed); `coursekit approve
design` asks for it when `misconceptions.per_objective` is above 0.

### Components that are not directives

If a directive name is not in the registry, `verify` fails and suggests the equivalent:

| Common component | Use instead |
|---|---|
| stepper | `carousel` (or `timeline` for a time sequence) |
| hotspots | `labelled-graphic` |
| reveal | `accordion` or `flashcards` |
| toggle-compare | `tabs` |
| checklist | `multi-select` (as self-assessment) |
| tooltips | `note`, or a glossary in an `accordion` |
| modal | `accordion` |
| branching-scenario | `dialog` (complex branches: `Interactive simulation` placeholder) |
| simulated-terminal | `Interactive terminal demo` placeholder |

## Expository courses

In an expository course (`design.approach: expository`) every content section follows the cycle of `rules › expository ›
cycle`, built on the first principles of instruction and on how adults learn (they want to see what something is for in
their work, and they start from what they already know or do):

| Part | What it is |
|---|---|
| `problem` | the section opens with a task or a situation of the work of the audience and what is at stake, not with a definition |
| `activation` | what the learner already knows or does, or what the previous unit taught, to build on it |
| `demonstration` | the principle explained and shown on a worked example, step by step, with the reason of each step |
| `application` | the learning activities of the section, with less help each time: first one to complete, then the whole problem |
| `integration` | how the learner will use it in their own work |

A project (`config/rules.yaml`) or a course (`course.yaml › rules`) keeps only the parts it wants; an empty list leaves the
sections with no fixed order. The **introduction** of the unit presents it from the problem it solves and, with
`activation`, connects with what the learner already does; the **summary** does the `integration` in its `:::reflection`.
Neither takes more words for it. A content section repeats the activation or the integration only when it brings something
of its own, so that every section does not end with the same line.

The writing also follows rules of **cognitive load**: runs of prose of at most `content.chunk_max_words` words, split by ideas
(a heading that names the idea, a directive that orders the content; never a list put there only to break the text), one
idea per paragraph of at most `content.paragraph_max_words` words, headings that say the idea, the key term in bold when it is defined, the same term for the same thing,
the terms before the procedure that uses them, processes as a `:::carousel`, a slide per step, nothing decorative, the text that explains a
medium next to it, and in a video the voice does not read what is on screen. Some learning activities bring back an
objective of an earlier unit (spaced practice). `coursekit verify` checks only the runs of prose and the length of the paragraphs; the review checks the
rest with its criterion of pedagogy. In an imported course the cycle and the runs are not applied to the client's text: the
review only proposes how to improve it.

## Decision-based courses

A course has an **approach** (`course.yaml › design.approach`, chosen with `coursekit new --approach`; the default is
`rules › defaults.approach`):

- `expository`: each section explains, then practises and assesses, following the cycle of [Expository courses](#expository-courses). Everything above in this page describes it.
- `decision-based`: the learner does not start by reading. Every content section opens with a **simulation** where they
  decide, get it wrong or right and see the consequences; the explanation comes afterwards and builds on what they lived
  through. The course keeps every directive and resource of an expository course around the simulations.

The parts of a content section follow `rules › decision_based › cycle`:

| Part | What it is |
|---|---|
| `challenge` | a simulation opens the section, with no text before it |
| `explanation` | any content (text, tabs, labelled graphics, video, dialogs…), built on what the learner has just lived through |
| `practice` | interactive directives and questions on what was explained |
| `decide_again` | a second, shorter simulation or a variant, applying what was learnt (optional: `decision_based › optional`) |
| `closing` | the key idea and the link to the next challenge |

The rules of the approach are in [`rules`](04-configuration.md#rules-production-rules) (`decision_based.*`). In a
decision-based course `coursekit verify` also checks that every content section **opens with a simulation** (only headings
and comments before it), that it has `decision_based.min_simulations_per_content_section` of them, and that every
objective of the unit is practised in one (`objective`).

This approach is being built: the agents design, write and review it (action map, story bible, simulations, adaptive
blocks, [`coursekit paths`](03-commands.md#coursekit-paths) for the review of every path) and `coursekit verify` checks it,
and both backends assemble it: html plays it in the package ([Components](08-assembly.md#components)); creator
takes each simulation as an EMBED of its own package and the neutral branch of the adaptive blocks, and the score of the
simulations does not reach its SCORM ([Simulations in creator](08-assembly.md#simulations-in-creator)).

### Story bible

A decision-based course has **one story** for the whole course. The design agent writes it with the design in
`courses/<CODE>/design/story.md`, taking into account the *Historia* (story) section of `brief/notes.md` (of the course and
of the project), where you can describe the world, the sector, the tone and the characters you want. It is Markdown with a
YAML front matter that coursekit reads:

```markdown
---
world: ACME, a mid-sized insurance company, today
protagonist: {role: new administrative assistant, mission: keep the team's accounts safe during the move to the cloud}
characters:
  - name: Marta
    role: head of IT security
    personality: calm, direct
    speech: short sentences
    look: in her forties, short grey hair, glasses, navy blazer
    expressions: [neutral, worried, satisfied]
    voice: ""
---
# Story bible — Strong passwords

## World
## Protagonist
## Cast
## Arc
## Simulation map
```

The keys of a character are `name` (required and unique), `role`, `personality`, `speech`, `look` (for the
illustrations), `expressions` (the ones the simulations need) and `voice` (chosen with the media). The rest of the file is
prose for the agents and for you: the world, the arc of the course and the simulation map (which simulation goes in each
section, the objectives it practises and what is at stake).

[`coursekit approve design`](03-commands.md#coursekit-approve) signs it with the design: it refuses when it is missing or
its front matter is not valid (`world`, `protagonist` and `characters` required), and a later change of `story.md`
invalidates the signature, like a change of `matrix.json`. `coursekit verify` checks that every character a simulation
uses (`character`, `characters` of the scenes) is in the cast, and so is everyone who speaks in a `:::dialog`: by their full name, by their first name when no one else in the cast has it ("Aisha" for "Aisha Benali"), or as `Tú` / `You`, the learner, who has no portrait.

### Simulations

`:::scenario` and `:::conversation` (any course may use them). Their body is **YAML with a fixed schema in English**; only
the texts are in the course language. What is read on its longest path (situation, variants, the decisions taken, their
feedback, the debriefing) counts as words of its section, at the same pace as the rest of the course, plus
`decision_based.decision_seconds` per decision. Scored simulations of `assessment.md` count in the activities section of
their unit, which the design reserves for them; a simulation can never take longer than its section.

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
| `id` | Unique in the course: lower case, digits and `_` (no `-`). The content reads its state as `id.variable`. |
| `title` | Title shown to the learner. |
| `skin` | Optional: the application it happens in: `mail-desktop`, `mail-web`, `chat-workspace`, `messenger`, `phone`, `browser` (see [Skins](#skins)). |
| `screen` | With a `skin`: what the application shows, for every scene (each scene may add its own `screen`). |
| `character` | `conversation` only, required: the person the learner talks to. |
| `objective` | `U1.2` or a list: the objectives it practises. |
| `scored`, `weight` | Whether it counts for the grade (default `false`) and its weight among the scored ones (default 1). |
| `audio` | `true`: each scene has its narration (its `text`; the variants are not narrated), in the voice of the character of a conversation or of the course; `coursekit media narrate` produces it and the player offers it under the scene, without playing it by itself (default `false`). |
| `pass_requires` | Scored only: a condition every passing path must meet, for the behaviour without which nobody should pass (e.g. `"reported"`). `coursekit verify` fails when a path passes without it, and warns when a path reaches a `good` ending and fails, or a `bad` one and passes (pass mark: `design.grading.passing_score`). |
| `state` | Variables and their initial value: numbers, `true`, `false`. |
| `start` | First scene; by default the first one. |
| `scenes.<id>` | `text` (required), `skin` (another application for this scene), `screen`, `background`, `layers` (`image`, `area`, `if`), `characters` (`name`, `expression`, `position`: `left`, `right` or `center` in a scene with a background), `variants` (`if`, `text`: extra text when the condition holds), `checkpoint` (the learner may come back here when `decision_based.rewind` is on) and **one** way out: `choices`, `hotspots`, `next` or `ending`. |
| A choice or hotspot | `text` (choice) or `label` and either `area` `[x, y]` or `[x, y, w, h]` in % of the scene or `target`, a part of the screen of the skin (hotspot); `goto`; optionally `if`, `effects` (adds to variables), `set` (gives them a value), `score` (points, positive or negative), `feedback` and `error` (the [common error](#common-errors) it represents). |
| `next` | Moves on without a decision: a list of `{if, goto}`; the first that holds. |
| `symptoms` | Diagnosis: a list of what the learner observes, shown under the text; the possible causes are the scene's `choices`. |
| `clues`, `min_clues` | Investigation: a list of `{label, text}` the learner opens one by one; the decisions appear once `min_clues` are open (default: all). They do not change the state. The scene needs `choices` or `hotspots`. |
| `inbox` | Sort each message into a category: `categories` (two or more), `items` (`{text, answer}`, `answer` one of the categories), `points` per item right (default 1) and `store`, a variable of `state` that keeps how many were right. The learner answers all, confirms, sees which were right and goes on by the scene's `next` (with conditions on `store`); no `choices`. Each possible result (0 to all right) is one way out for `paths` and `verify`. |
| `allocation` | Share up to `total` (a whole number) among `options` (`{label, target: [minimum, maximum]}`, whole numbers from 1 to `total`, minimums adding up to `total` at most); an option is right when its share falls in its target. `points` and `store` and the way on as in `inbox`. |
| `ending` | `good`, `mixed` or `bad`, with its `debriefing` (required). |

**Conditions** use code syntax, the same in every language: `risk >= 3 && !called || trust < 2`, with numbers, `true`,
`false`, `+`, `-`, `==`, `!=`, `<`, `<=`, `>`, `>=`, `!`, `&&`, `||` and parentheses (quoted in YAML).

**Points:** each decision adds or subtracts its `score`. The grade of a scored simulation is the points of the learner's path
over the maximum reachable, which `coursekit verify` computes; a scored simulation needs some path that earns points.

[`coursekit paths`](03-commands.md#coursekit-paths) writes every path with a flowchart for the review. `coursekit verify` walks every path of every simulation with its state and reports unknown or unreachable scenes, dead ends
(a scene where, with some state, no option is left), endings without debriefing, undeclared variables, invalid
conditions, and ids repeated in the course.

### Skins

With `skin`, the simulation happens inside an application drawn in HTML: real text (readable by screen readers,
translatable, editable without new images), the look of the applications people use every day, but never their names,
logos or icons. What it shows comes from `screen`: the one of the simulation, completed by the one of each scene (a scene
writes only what changes). A scene with a `background` happens in that place, not on the screen; a scene may happen in another application with its own `skin` (a chat message sends you to
your email): it then shows only its own `screen`, and going back to the first application finds it as it was. `body` and
`text` are Markdown.

| Skin | Recalls | `screen` | `target` of a hotspot |
|---|---|---|---|
| `mail-desktop` | a desktop mail client: title bar, ribbon, folders, list and reading pane | `app`, `account`, `folder`, `inbox` (list of `from`, `subject`, `preview`, `time`, `unread`), `message` (`from`, `address`, `to`, `subject`, `time`, `body`, `attachments`) | `sender`, `address`, `subject`, `attachment:N`, `link:N`, `inbox:N` |
| `mail-web` | a web mail: search bar, compose button, the open message or the list | as `mail-desktop` | as `mail-desktop` |
| `chat-workspace` | a team chat: rail, channels, conversation | `app`, `team`, `channel`, `channels`, `messages` (list of `from`, `time`, `text`, `me`) | `message:N`, `link:N` |
| `messenger` | a mobile messaging app: header with the contact, bubbles with ticks | `contact`, `status`, `messages` | `message:N`, `link:N` |
| `phone` | a mobile phone: an incoming call, a call, or text messages | `caller`, `number`, `state` (`incoming`, `call`, `sms`), `time`, `messages` | `caller`, `number`, `message:N`, `link:N` |
| `browser` | a web browser: tab, address bar with its security state, the page | `url`, `title`, `secure` (`false` shows "Not secure"), `body` | `url`, `lock`, `link:N` |

A hotspot with `target` makes that part of the screen the thing to click (for example the address of the sender of a
suspicious email, or a link: `link:1` is the first link of the message or the page), instead of an `area` of a
background. Links never leave the course. In the chat skins (`chat-workspace`, `messenger`, `phone`) the `messages` of each scene add
up along the path, as in the real application: each scene writes only its new messages. In a `conversation` with one of
them, the exchange appears inside the application.

```yaml
skin: mail-desktop
screen:
  inbox:
    - {from: Finance, subject: "URGENT: unpaid invoice", time: "9:14", unread: true}
  message:
    from: Finance
    address: finance@acme-payments.example
    subject: "URGENT: unpaid invoice"
    body: |
      Approve invoice 2024-118 **before 12:00** from this [secure link](https://acme-payments.example/invoice).
scenes:
  start:
    text: This email is at the top of your inbox. What catches your attention?
    hotspots:
      - {label: The address of the sender, target: address, goto: spotted, score: 2}
      - {label: The link, target: "link:1", goto: clicked, score: -2}
```

#### Skins of the project

A project can add its own skins (a ticket desk, an internal tool, a till) without changing coursekit: two files in
`components/skins/`, named after the skin (lower case, digits and `-`, none of the built-in names).

```yaml
# components/skins/ticket-desk.yaml
screen: [queue, ticket]               # the keys its `screen` may have
targets: [requester, priority, "ticket:"]   # the parts a hotspot can point at ("part:" counts from 1)
chat: false                           # true: the messages of the scenes add up, as in the chat skins
```

```js
// components/skins/ticket-desk.js: it registers itself before the player starts
window.coursekitSkins = window.coursekitSkins || {};
window.coursekitSkins["ticket-desk"] = {
  chat: false,
  draw(screen, ui, messages, h) {           // h: el, icon, numberLinks, avatar, chatLines (the built-in skins' helpers)
    const app = h.el("div", { class: "ck-td" });
    app.appendChild(h.el("p", { "data-target": "requester" }, screen.ticket.requester));
    return app;
  },
};
```

`coursekit verify` checks the `screen` and the `target` of the simulations against the YAML, and reports a file badly
declared or without its `.js`; the skills tell the writer which skins the project has. The `.js` goes into the player of the
html backend and into the EMBED package of each simulation in creator; its styles, in `components/*.css`.

### Adaptive blocks

Content may change with what the learner decided in an earlier simulation:

```markdown
:::if call.risk >= 3
You gave your password to the "technician". Let us see which levers he used.
:::elif call.kind == "mixed"
You did not give it, but you doubted. Let us see what made you doubt.
:::else
You did not fall for it, but many people do. Let us see why.
:::
```

The learner sees the first branch whose condition holds (`:::if`, then each `:::elif`, up to 10); if none holds, or the
simulations it reads have not reached an ending yet, the `:::else` branch, which is required: it is the version for
everyone else, and the one creator shows while it cannot adapt content. A condition reads, of each simulation that comes
before it in the same unit, its variables (`id.variable`) and its result: `id.grade` (0–100), `id.score`, `id.maxScore`,
`id.ending` (the id of its ending scene) and `id.kind` (`"good"`, `"mixed"` or `"bad"`). Texts go in double quotes
(`\"` and `\\` inside) and are only compared with `==` and `!=`. There are no conversions between types: `+`, `-`, `<`,
`<=`, `>`, `>=` take numbers; `==` and `!=` two values of the same type; `!`, `&&` and `||` booleans; and a condition gives
true or false (`call.risk` alone is not one; `call.risk > 0` is). Comparisons do not chain (`1 < call.risk < 3` is an
error), and `==` and `!=` bind less tightly than `<` and the rest. Those five names are reserved: no variable of a simulation's `state` may be called
like them. Each unit is its own package, with its own saved state, so a block cannot read what was decided in another
unit. The branches may hold any content and directives; the words of the `:::else` branch count.

`verify` checks the types of each condition with the initial values of the `state` and keeps the blocks within creator's limits: at most 10 branches with a condition, 500 characters per condition and
8 different simulations per block; no block inside another; a condition cannot read a simulation that is inside the block,
and a simulation inside a branch cannot be scored; never in a test or its question bank.

In a unit with a test, the grade is the test's: a scored simulation (`scored: true`) placed in `content.md` does not
count for it, and `verify` warns. Scored simulations go in `assessment.md`; in the content they practise.

## `coursekit sync` and `coursekit outline`

### `coursekit sync CODE [--check]`

Reads `design/matrix.json` and rewrites the `units` of `course.yaml`: title, hours, objectives (relabelled `U1.1`, `U1.2`… in order of appearance), sections (`kind`, `title`, `hours`, `min_words`, objectives, subsections) and activities. Then, for each unit that has no `content.md`, it writes the skeleton of `content.md` and `assessment.md` in the content language.

- Existing content is never overwritten. `content.md` is regenerated only while it is still the untouched skeleton of a previous design, and `assessment.md` is written only when it is missing or still the blank template. If the headings of `content.md` differ from the design, sync warns and you update them by hand.
- Progress fields (`content_id`, `status`, `written_with`, `reviewed_with`, `reviewed_parts`, `review`, `links`) are kept, matched by the platform id of the unit.
- `--check` only reports what would be synced and writes nothing.
- It warns when a section has no hours, when unit hours do not add up to the section hours, when units do not add up to the course hours, or when the first/last section is not an introduction/summary while `intro_section`/`summary_section` is on (the title must match `^\s*introduction` and `^\s*(summary|wrap-up|conclusion)`; in Spanish `introducci[oó]n` and `resumen|síntesis|conclusión`).
- Minimum words of a section: `ceil(hours × 10)` pages × 500 words (1 hour = 5,000 words; 0.2 h = 1,000; 0.6 h = 3,000).

`coursekit approve design` runs `sync` itself when you sign. Editing `matrix.json` after the signature makes `verify` refuse to run until the design is approved again.

### `coursekit outline CODE [--section U.S]`

A compact map for agents and people: every unit with status, objectives, and each section with its objectives, minimum words and how much is written. `--section 1.2` prints only the text of section 2 of unit 1 (comments removed) so you can check what an earlier unit says without reading it whole. A bad value (`x`) exits with code 2; a section that is not written prints `section 1.2: not written`.

```text
U1 Passwords that protect · 1 h · pending
  U1.1 (apply): Create strong passwords
  1.2 What makes a password strong [U1.1, U1.2] · min. 3,000 · 3,200 words written
```

## `coursekit verify`

```bash
coursekit verify PWD              # every unit
coursekit verify PWD --unit 1     # one unit
coursekit verify PWD --no-update  # do not move unit and course status
```

The exit code is 1 if any unit has errors; warnings never fail. The design must be approved and unchanged first; otherwise the command stops with `PWD: the instructional design is not approved yet (coursekit approve design PWD)` or `design/matrix.json changed after the approval: the design must be approved again`.

### Rules and real numbers

The numbers are the package defaults (`src/coursekit/defaults/rules.yaml`). A project overrides them in `config/rules.yaml` or `project.yaml › rules`, and a course in `course.yaml › rules` (see [04-configuration.md](04-configuration.md)).

| Check | Rule | Default | Severity |
|---|---|---|---|
| Sections | Section numbers in `content.md` equal the design's | — | error |
| Section title | Same title as the design | — | warning |
| Minimum words | `ceil(hours × pages_per_hour)` pages of `words_per_page` words per section | 10 pages/hour, 500 words/page (5,000 words per hour) | error |
| Word margin | Recommended margin over the minimum (`word_margin`) | 5 % | warning |
| Objective tag | Each `content` section has at least one tag; each unit objective is tagged somewhere | — | error |
| Interactive minimum | Distinct interactive directives per `content` section: `max(min_interactive_per_content_section, ceil(hours × interactive_per_hour))` | 4 per hour, at least 1 (0.6 h needs 3) | error |
| Placeholders | At least `ceil(unit hours × placeholders_per_hour)` in the unit | 2.5 per hour (1 h needs 3) | error |
| Placeholder types | At least `min(min_placeholder_types, placeholders required)` different types | 4 (1 h needs 3) | error |
| Placeholder form | Known type (a word of the course language) and the four fields present | 11 types | error |
| Visual support | An introduction and a summary carry a visual resource; a content section carries one or a `<!-- NO IMAGE: reason -->` | `visual_sections: [intro, summary]`, `visual_decision: true` | error |
| Amount and mix of visuals | A content section carries one visual for every `visual_per_words` words; a unit carries `photos_per_unit` photographs or captures, and no more than `visual_mix_max` of its visuals are infographics or diagrams | `visual_per_words: 1500`, `photos_per_unit: 1`, `visual_mix_max: 0.6` | warning |
| Photographs through the text | A unit carries about one photograph or capture for every `photo_per_words` words of its content sections; and when it has three or more, not all of them open their section | `photo_per_words: 1000` | warning |
| Alternative texts | Each resource of the unit already made has an alternative text of at most `media › checks › alt_max_chars` characters | 150 | warning |
| Directives | Known name, closed, not nested | — | error |
| Question objective | Every question directive has the objective key (`objective:` / `objetivo:`) | — | warning |
| Common errors | Every error of `design/misconceptions.yaml` of the unit's objectives is in a distractor (`‹id›`) or a decision (`error:`); every id exists; no right option carries one | — | error (a distractor or a decision that loses points without one: warning) |
| Question bank | `questions_per_objective` × number of distinct objectives assessed by an activity whose instrument is `cuestionario` (the value of the instrument field of the design, whatever the course language) | 5 per objective | warning |
| Activity type | Each learning activity of the design is written, in its section (else the activities section), with a directive of its type (`directives › activity_types`) | see [`directives`](04-configuration.md#directives-directives-and-creator-bricks) | warning |
| New situations in the test | No question of the bank shares `bank_practice_overlap` or more of its words with a practice question of `content.md` | 0.5 | warning |
| Consequence of an error | In a simulation, a decision with `error` does not lead straight to a `good` ending, nor go where a right decision of its scene goes with no points, changes of state or feedback | — | warning |
| Reflection | The summary section (the last one without it) has at least `reflections_per_unit` `:::reflection` | 1 | warning |
| Long cards | A card of `:::flashcard-gallery` or `:::flashcards` whose back goes over `content.card_max_words`: it does not fit, and a glossary with long definitions goes as `:::accordion` | 35 words | warning |
| Lists | In `content.md`, outside directives, a numbered list of two or more items: it is a process, laid out as `:::carousel` (a slide per step). And a bulleted list of two or more items where every item has a title and a description (`**Title.** text`, or a short title ended by a full stop or a colon and a longer description): it is laid out as `:::tabs` with two items and as `:::accordion` with more | — | warning |
| Runs of prose | Per section, each run of prose longer than `content.chunk_max_words` without a heading, a directive, a medium, a highlight, a list or a table; not in an imported course | 250 words | warning |
| Long paragraphs | Per section, each paragraph of running prose longer than `content.paragraph_max_words`; not in an imported course | 70 words | warning |
| Readability | Per section, the share of sentences longer than `readability.long_sentence_words` and the readability index of the language (Szigriszt-Pazos in Spanish, Flesch in English), by the audience `readability.audience`; a section with fewer than `readability.min_sentences` sentences of prose is not measured | general audience: 30 words, at most 20 % long, index 55 | warning |
| Inclusive language | `rules › inclusive_language`: with `neutral`, the words of `lang/<code>.yaml › inclusive` that name people in the generic masculine (one warning per word, with its lines and the neutral alternative) and the forms with a slash or an @; with `split`, the slashes. Code, comments and addresses are left out | `neutral` | warning |
| Ableist language | `rules › ableist_language: warn`: the expressions of `lang/<code>.yaml › ableist` that use a disability or a part of the body as a metaphor or name disabled people badly, each with its lines and an alternative | `warn` | warning |
| Questions of a bank | With `delivery › assessment › format` `aiken`, `gift`, `moodle-xml` or `qti`, every question directive of `assessment.md` is a type the format takes (aiken: `single-choice`; gift and moodle-xml: also `multi-select`, `true-false`, `match`, `sorting-groups`, `short-answer`, `fill-in-the-blank`; moodle-xml and qti: also `sorting`), and in gift a `fill-in-the-blank` has a single blank. See [Where the tests go](08-assembly.md#where-the-tests-go) | `platform`: not checked | error |
| Positional feedback | In the directives of `directives › shuffled_options`, a line of feedback that names an option by its position or letter ("the correct answer is the third one", "the first two", "option b", "all of the above"): the platform may shuffle the options and it would point at another one. An ordinal counts only next to a word such as answer, correct or option, so "the first time" passes | `single-choice`, `multi-select`, `true-false`, `match`, `sorting`, `sorting-groups`, `order-words` | error |
| Crosshairs | Each point of a `labelled-graphic` has a `position` (warning), its placeholder is in the same section (warning), and the crosshairs drawn on a produced image are the ones the content says (`coursekit media anchors`) | — | error (a point without a position: warning) |
| Symbols | No emoji or pictograph outside `allowed_symbols` | `★ ✔ ✘ · — ‹ ›` | error |
| Assembly | The Markdown converts to bricks (same parse as `assemble plan`). With the html backend it also reports a directive it cannot render | — | error |
| Files | `content.md` and `assessment.md` exist | — | error |

Notes: the interactive minimum counts **distinct** directive names, so repeating `tabs` three times counts once; `note`, `highlight`, `quote` and question directives do not count. Only `content` sections need tags and interactive directives; `intro`, `summary` and `activities` sections only need their words. Questions are counted in `content.md` (formative questions) and `assessment.md` (bank); only the bank is compared with the expected number, and only as a total: `verify` does not check how the questions are spread among the objectives, nor the value of their `objective:`.

The symbols check reads `content.md` and `assessment.md` in full, comments and code blocks included. It rejects emoji and the symbol blocks U+2300–23FF, U+2600–27BF and U+2B00–2BFF, so a check mark such as U+2713 or a warning sign such as U+26A0 fails: use `✔` or `✘`. Arrows are not affected.

### Reading the messages

```text
[FAIL] PWD · U1 — Passwords that protect
  words 0/5,000 · placeholders 0 (0 types) · formative questions 0 · bank questions 0
  ERROR   content.md › Section 1: 0 words < minimum 1,000
  ERROR   content.md › Section 2: 0 words < minimum 3,000
  ERROR   content.md › Section 2: missing objective tag *[Objective UN.M — …]*
  ERROR   content.md › Section 2: 0 distinct interactive directives < 3
  ERROR   content.md › Section 3: 0 words < minimum 1,000
  ERROR   content.md: objective U1.1 is not tagged in any content section
  ERROR   content.md: objective U1.2 is not tagged in any content section
  ERROR   content.md: 0 placeholders < 3
  ERROR   content.md: 0 placeholder types < 3
  WARNING assessment.md: 0 questions in the bank, expected 5 (5 per objective assessed by questionnaire)
```

This is the output for the untouched skeleton of the worked example below.

The header says `[OK]` or `[FAIL]`. The second line gives words (written/minimum), placeholders (and distinct types), formative questions and bank questions. Then one line per finding: `ERROR` fails the unit, `WARNING` does not. A finding about a section is labelled `content.md › Section N`; syntax findings carry `file:line`.

| Message | What to do |
|---|---|
| `Section N: X words < minimum Y` | Write more; placeholders, tags, comments and `:::` lines do not count |
| `Section N: X words, below the recommended 5 % margin` | Aim a little above the minimum (warning) |
| `Section N: missing objective tag *[Objective UN.M — …]*` | Add the tag line at the end of the section |
| `objective U1.1 is not tagged in any content section` | Cover that objective in a `content` section and tag it |
| `Section N: X distinct interactive directives < Y` | Add directives of other kinds |
| `X placeholders < Y` · `X placeholder types < Y` | Add placeholders, or vary their type |
| `unknown or not allowed placeholder type 'Imagen' (use: Image, Video, …)` | Use one of the words listed, which are those of the course language (in an English course `Image`, not `Imagen`) |
| `placeholder missing fields: …` | Add the missing `> **Field:** …` lines |
| `unknown directive ':::name'` (`use: …`) | Use a registry directive; the hint names the equivalent |
| `nested directive inside ':::tabs'` · `directive ':::tabs' is not closed` | One directive at a time; close it with `:::` |
| `question without 'objective:'` | Add `objective: U1.1` as the first line of the question |
| `assembly: U1-S2: the key 'pregunta:' belongs to the language 'es'; this course uses: …` | A key of the other language: write the one of the course language (`question:`) |
| `emoji/pictograph not allowed (U+…)` | Remove it, or use one of the allowed symbols |
| `sections [1, 2] do not match the design [1, 2, 3]` | Restore the missing or extra `## Section N` heading |
| `title 'X' differs from the design 'Y'` | Warning: align the heading with the design |
| `assembly: …` | The Markdown does not convert (for example `:::single-choice needs exactly one correct option`); fix it in the `.md` |
| `missing …/content.md` · `missing assessment.md` | Run `coursekit sync` or create the file |

### What `verify` does to the unit status

Unless you pass `--no-update`, `verify` also moves the unit. A unit with no errors becomes `verified`; the exception is a project with `review.ai: skip` (see [04-configuration.md](04-configuration.md)), where it becomes `reviewed` straight away (`review.kind: skipped`) and your sign-off is the review. A unit with errors goes back to `writing` if it was `verified` or later, or if it was `pending` and already has words; a `pending` unit with no words stays `pending`. It prints a line such as `status: unit pending -> verified · course design_approved -> ai_review`. Statuses are explained in [02-workflow.md](02-workflow.md).

### What changed since the AI review

When the AI review is required, `coursekit reviewed` stores a fingerprint of every part of the unit in `course.yaml › units[N].reviewed_parts`: each section of `content.md` (`section 2`) and each activity of `assessment.md` (`activity 1.1`), from its `##` heading to the next one, comments included. Text before the first `##` heading (the unit header, the title of `assessment.md`) belongs to no part. A part counts as changed when its text differs in any way, even a space or a `VERIFICAR` comment, or when it is added or removed.

| After an edit, `verify` finds | The unit goes to |
|---|---|
| Errors | `writing` |
| `reviewed` unit, no errors, a part changed | `verified`, with `changed after the AI review: section 2 (coursekit review: partial review)`; the next `coursekit review` covers only those parts |
| `approved` unit, no errors, a part changed | `verified`; the earlier approval stays in the history and you sign again |
| `approved` unit, no errors, a file changed but no part (for example the unit header) | `reviewed` |
| Any passing unit with `review.ai: skip` | `reviewed` |

## Worked example

A one-hour course on strong passwords (code `PWD`, client ACME) whose design has been exported to `courses/PWD/design/matrix.json` and signed.

```bash
coursekit new "Strong passwords" 1 --code PWD
# the design agent saves design/matrix.json; a person signs it:
coursekit sync PWD
```

```text
1 unit, 3 sections, 5,000 minimum words · synced into course.yaml
  written: content/unit-01/content.md
```

The writer agent fills `content/unit-01/content.md`. Section 2 (0.6 h) needs at least 3,000 words, 3 distinct interactive directives and both objective tags; the unit needs 3 placeholders of 3 different types and a bank of 5 questions per objective assessed by the unit test (5 here, because the design's test assesses one objective; 10 if it assessed both). The excerpt below shows only part of what `verify` counts:

```markdown
## Section 2 — What makes a password strong *(min. 3,000 words)*

Length matters more than complexity. A long passphrase is easier to remember and much harder to guess…

:::tabs
#### Length
Every extra character multiplies the work of a guessing attack.
#### Uniqueness
Never reuse a password.
:::

> **[MEDIA ASSET — Infographic]**
> **Title:** Anatomy of a strong password
> **Description:** Diagram of length, variety and uniqueness.
> **How it is made:** SVG with theme tokens.
> **Specifications:** 1280 px wide, alt text.

*[Objective U1.1 — Create]*
*[Objective U1.2 — Identify]*
```

```bash
coursekit verify PWD --unit 1
```

```text
[OK] PWD · U1 — Passwords that protect
  words 5,947/5,000 · placeholders 3 (3 types) · formative questions 1 · bank questions 5
```

The unit is now `verified`. Next come the AI review and the signature (see [02-workflow.md](02-workflow.md)), then media ([07-media.md](07-media.md)).

Next: [07-media.md](07-media.md)
