# Configuration

Where every setting of a coursekit project lives, the order in which they combine, and how to see and change the value in force.

The examples use a generic project: client "ACME", a course on strong passwords with code `PWD`.

## Where each value lives

| Place | Committed | Who edits it | What it holds |
|---|---|---|---|
| Package defaults (inside coursekit) | no (ships with the tool) | nobody | The default production rules, directives, media options and delivery settings, and the default tool and model of each role. |
| `config/<name>.yaml` | yes | the team | Overrides of one of the five configurations: `rules`, `directives`, `media`, `delivery`, `import`. |
| `project.yaml` | yes | the team | Project identity, languages, assembly backend, slxd server, mirror folder, network. It can also carry `rules:`, `directives:`, `media:` and `delivery:` sections. |
| `course.yaml` | yes | commands and people | The record of one course. It can carry `rules:`, `directives:`, `media:` and `delivery:` sections that apply to that course only. |
| `theme/` and `courses/<CODE>/theme/` | yes | `coursekit theme import` (tokens); the team (`maqueta.css`) | Design tokens of the theme, derived from the theme of the assembly platform or, with the html backend, from the stylesheet (see [Theme tokens and cache folders](#theme-tokens-and-cache-folders)). Not a configuration layer: nobody edits the tokens by hand. With the html backend, `maqueta.css` is the stylesheet that restyles the package and is edited by hand (see [Files of the html backend](#files-of-the-html-backend)). |
| Per-machine store (outside every project) | no | `coursekit setup` and `coursekit uninstall` | Node dependencies shared by the projects and the record of what `coursekit setup` installed (see [The per-machine store](#the-per-machine-store)). Not a configuration layer. |
| `.env` (and the real environment) | no (git-ignored) | each person | Personal data: signing identity, interface language, local paths, tool and model of each role, API keys. |
| Command options | no | the person running it | `--agent` and `--model` for one launch. |

Rule of thumb: what must be the same for the whole team goes in versioned files (`project.yaml`, `config/`); what is personal or secret goes in `.env`. Production rules are never read from `.env`.

## How values combine

### The production configurations

`rules`, `directives`, `media`, `delivery` and `import` are built by merging, in this order (the last one wins):

1. Package defaults.
2. `config/<name>.yaml`, if it exists.
3. The `<name>:` section of `project.yaml`, if it exists.
4. The `<name>:` section of the course's `course.yaml`, when a course is involved.

Merging rules:

- A mapping merges key by key: you write only the keys you change.
- Anything else replaces the previous value. **Lists are replaced whole**, not appended to: to change one item of a list you must write the complete list.
- Setting a key to a new value never removes sibling keys.

### Personal settings

- A variable already set in the real environment (your shell) wins over the same variable in `.env`. An empty value in `.env` counts as not set.
- `--agent` and `--model` on a command win over `<ROLE>_AGENT` and `<ROLE>_MODEL` for that launch only. `--agent` without `--model` uses that tool's default model (it does not reuse the model from `.env`).

### Interface language

`coursekit` picks the language of its messages (`es` or `en`) in this order:

1. The language chosen in the `coursekit init` wizard, during that run.
2. `COURSEKIT_LANG` (real environment or `.env`).
3. `ui_language` in `project.yaml` (if missing, `content_language`).
4. The system language (`LC_ALL`, `LC_MESSAGES`, `LANG`).
5. English.

Every text, `--help` included, follows `COURSEKIT_LANG` (the shell variable, or the one in the `.env` of the project you are in), else `ui_language`, else the system language.

## See the value in force

```bash
coursekit config                     # the four configurations, every value with its origin
coursekit config rules               # only one: rules | directives | media | delivery | import
coursekit config rules --changed     # only what differs from the package defaults
coursekit config rules --course PWD  # include the overrides in courses/PWD/course.yaml
coursekit config delivery --json     # merged values as JSON
coursekit rules                      # shortcut for `coursekit config rules`
coursekit rules PWD --changed        # shortcut with a course and --changed
```

Each line is `key  value  (origin)`, where the origin is the layer that set the value: `package`, `config` (`config/<name>.yaml`), `project` (a section of `project.yaml`) or `course`. Nested keys are shown with dots, for example `defaults.grading.passing_score`.

Skills and commands receive the rules as numbers rendered when `coursekit agents` runs, using the project-level values (package, `config/`, `project.yaml`). After changing a rule, run `coursekit agents` (it also runs on `coursekit setup`, and after every `git pull` or checkout through the project's git hooks once `coursekit setup` has enabled them). Course-level overrides apply to the checks (`coursekit verify`, `coursekit sync`) but are not written into the skill texts.

## `project.yaml`

Created by `coursekit init` and then owned by the project: `coursekit init --update` never rewrites it. Edit it by hand.

| Key | Default | Allowed values | Meaning |
|---|---|---|---|
| `name` | folder name | free text | Project name. Shown to the agents as the name of the team. |
| `client` | empty | free text | Client name (for example `ACME`). Copied into the `course.yaml` of every new course. |
| `content_language` | `es` | `es`, `en` | Language of the course content. It selects the content format tokens (section heading word, objective tag, placeholder label), the default `language` of new courses and the default narration voices. A course can differ: `coursekit new --language`. |
| `ui_language` | same as `content_language` | `es`, `en` | Language of coursekit messages, of the catalog spreadsheet and of what agents say to people. A person can override the messages with `COURSEKIT_LANG`. |
| `tone` | empty | free text | Tone of the courses (for example "close and practical"). Copied into `design.tone` of new courses. When empty, agents are told to use the tone in `course.yaml`. |
| `address` | `tu` for `es`, `you` for `en` | `tu`, `usted` (Spanish); `you` (English) | How learners are addressed. Given to the agents as a writing rule. `coursekit init` rejects a value that does not fit the language. |
| `audience.who`, `audience.context`, `audience.knowledge`, `audience.level`, `audience.learning` | empty | free text | Who the courses of the project are for: the people (profile, roles, sector), where they are (the organisation, its policies and tools, the accounts, licences and devices they have), what they already know, their level and how they learn (time, device, place, mandatory or voluntary, what moves them). Every course starts from it; `course.yaml › design` changes it for one course (`audience` as text, which replaces `who`, or with the same keys; `level`; `prerequisites`, which replaces `knowledge`). The design agent builds the profile of the design from it; without a `level`, it sets one by the subject of the course, starting from basic; without `knowledge`, nothing is required and the course starts from zero. |
| `assembly.backend` | `creator` | `creator`, `html` | Where the courses are assembled. With `creator` the units are loaded into slxd creator (`coursekit assemble plan`, `diff`, `applied`, `link`) and `coursekit verify` also checks that the content can be turned into creator bricks. With `html` coursekit builds each unit as a SCORM package (`coursekit assemble build`) and `coursekit verify` also checks that every component can be rendered. The instructional design is always done in creator, so `platform.slxd.mcp_url` is needed with either backend. A course can use the other backend: `assembly.backend` in its `course.yaml` (see below). `coursekit init --backend` sets it. |
| `theme.source` | `tenant_default` | `tenant_default`, `branding` | Creator backend only: where the theme of the courses comes from. `tenant_default` uses the default theme of the organization in creator; `branding` makes `/define-theme` create one from the material in `theme/branding/` (without material, the tenant's default is used). With the html backend it is not used. The handoff reads it so it never has to ask. |
| `theme.roles` | empty | role → colour | The colour each role takes in the tokens instead of being derived by coursekit: the name of a colour of the palette of the platform theme, another role, or a hex (`{surface: grey-lightest, accent-ink: text}`). Applied by `coursekit theme import`, recorded in `origin.set`; the platform theme is not touched. `coursekit theme roles` lists the roles, where each is seen and the palette. See [Colours of the brand for the roles](07-media.md#colours-of-the-brand-for-the-roles). |
| `theme.radius`, `theme.shadow` | empty | px; `none` or a CSS shadow | The radius and the shadow of the tokens instead of the package defaults (the platform has none). They reach the simulations (`tokens.css`) and the videos. |
| `theme.border`, `theme.weights` | empty | px; `{normal, strong}` | The width of the borders and the two weights of the text of the brand (`{normal: 300, strong: 500}`), as `--border-width`, `--font-weight` and `--font-weight-strong` in `tokens.css` (the base classes of the simulations use them); the weights are also those of the videos when `config/video.yaml` sets none. |
| `platform.slxd.mcp_name` | `slxd-creator` | free text without spaces | Name of the slxd MCP server in `.mcp.json`, `opencode.json` and `.codex/config.toml`. |
| `platform.slxd.mcp_url` | empty | URL starting with `http://` or `https://` | Address of the slxd MCP server (for example `https://acme.example.com/mcp/creator`). Needed with the creator backend or a design made in slxd (`rules › defaults.design_tool`); a project with the html backend and local designs does without it. When empty, no server is configured in any tool, `coursekit doctor` says so and `coursekit init` warns at the end. |
| `platform.slxd.connector` | empty | free text | The creator connector you logged in at account level, by the name your AI tool lists it (for example `SLXD Creator Studio LXD`; the `claude.ai ` prefix is optional). When set, the sessions without an interface that coursekit starts (the handoff, `--headless`) may use its tools, in addition to the server of `mcp_name`. Claude Code names those tools `mcp__claude_ai_<name with underscores>__<tool>`. Without it only the project server is allowed. See [MCP server problems](11-troubleshooting.md#mcp-server-problems). |
| `platform.slxd.organization_id` | empty | free text | Reserved. coursekit does not read it today. |
| `mirror.provider` | `none` | `sharepoint`, `onedrive`, `google-drive`, `nextcloud`, `folder`, `none` | Kind of shared folder that mirrors the courses. `none` disables `coursekit publish`. |
| `mirror.url` | empty | URL (or, for `folder`, text with `{code}`) | Web address of the mirror folder, used to build the per-course links in the catalog. For `folder`, a `{code}` in the text is replaced by the course code. A SharePoint or OneDrive sharing link (`/:f:/s/...`) has no folder path, so per-course links cannot be built from it. `coursekit publish --check` tells you what link form is in use. |
| `network.ca_bundles` | `[]` | list of file paths | Extra CA certificates for networks that inspect TLS. Environment variables and `~` are expanded; the first file that exists is used. See `NODE_EXTRA_CA_CERTS` below. |

Minimal example:

```yaml
name: Strong passwords
client: ACME
content_language: en
ui_language: en
tone: close and practical
address: you

assembly:
  backend: creator   # creator | html

platform:
  slxd:
    mcp_name: slxd-creator
    mcp_url: https://acme.example.com/mcp/creator

mirror:
  provider: sharepoint
  url: https://acme.example.com/sites/training/Shared%20Documents/Courses

network:
  ca_bundles:
    - ~/certs/acme-proxy.pem
```

The local path of the mirror folder is personal and does not go here: it is `MIRROR_DIR` in `.env`.

Besides these keys, `project.yaml` accepts the sections `rules:`, `directives:`, `media:` and `delivery:` (see below).

## `.env`

`coursekit init` and `coursekit setup` create `.env` from `.env.example` when it is missing. `.env` is git-ignored; `.env.example` is generated by coursekit and refreshed by `coursekit init --update`.

File format: one `KEY=value` per line; lines starting with `#` are comments; `export KEY=value` is accepted; a value with spaces or `#` goes between quotes; an unquoted ` # comment` after a value is ignored.

### Identity and language

| Variable | Default | Meaning |
|---|---|---|
| `COURSEKIT_USER_NAME` | empty | Name that signs approvals (`coursekit approve`) and appears in the history of the course. |
| `COURSEKIT_USER_EMAIL` | empty | Email that goes with the name. Both are required to sign. `coursekit setup` asks for them (suggesting your git identity); `coursekit setup --identity` changes them, optionally with `--name` and `--email`. |
| `COURSEKIT_LANG` | `ui_language` of the project (written by `coursekit init`) | `es` or `en`. Language of coursekit messages for you. |

### Mirror folder

| Variable | Default | Meaning |
|---|---|---|
| `MIRROR_DIR` | empty | Local path of the mirror folder (`project.yaml` › `mirror`), the one your desktop sync client keeps in sync. Needed by `coursekit publish` and `coursekit doctor`. |

### Roles: tool and model

Six roles, two variables each. Full details in [Agents](05-agents.md).

| Variable | Default after `coursekit setup` | Meaning |
|---|---|---|
| `DESIGN_AGENT` / `DESIGN_MODEL` | `claude` / `opus` | Instructional design. |
| `WRITER_AGENT` / `WRITER_MODEL` | `claude` / `sonnet` | Writing units. |
| `REVIEWER_AGENT` / `REVIEWER_MODEL` | `claude` / `opus` | AI review of units. |
| `MEDIA_AGENT` / `MEDIA_MODEL` | `claude` / `opus` | Media production. |
| `ILLUSTRATION_AGENT` / `ILLUSTRATION_MODEL` | empty / empty | Drawing in SVG (scenes, characters and objects when there is no image generator, diagrams, infographics). Both empty: the media role's tool and model. |
| `ASSEMBLY_AGENT` / `ASSEMBLY_MODEL` | `claude` / `sonnet` | Assembly, delivery and directive sync. |

- `<ROLE>_AGENT` is `claude`, `opencode` or `codex`. If unset or empty, `claude`. Any other value is an error when the role is launched.
- `<ROLE>_MODEL` is an id that the tool understands (Claude Code: an alias such as `opus` or an id; opencode: `provider/model`). Empty means the tool's own default model.
- `.env.example` ships with empty models; `coursekit setup` fills in the proposed ones (see [Agents](05-agents.md)).

### Voice, subtitles and image providers (optional)

A provider is used only if its key is set. See [Media](07-media.md) for how coursekit chooses between them.

| Variable | Default | Meaning |
|---|---|---|
| `ELEVENLABS_API_KEY` | empty | ElevenLabs key. Enables narration with exact subtitles from character timestamps. |
| `ELEVENLABS_VOICE_ID` | empty | ElevenLabs voice. Required together with the key (there is no default voice). |
| `AZURE_SPEECH_KEY` | empty | Azure AI Speech key. |
| `AZURE_SPEECH_REGION` | empty | Azure region of that key. Required together with the key. |
| `AZURE_SPEECH_VOICE` | empty | Azure voice. Empty: `es-ES-ElviraNeural` (Spanish) or `en-GB-SoniaNeural` (English). |
| `GOOGLE_TTS_API_KEY` | empty | Google Cloud Text-to-Speech key. |
| `GOOGLE_TTS_VOICE` | empty | Google voice. Empty: `es-ES-Chirp3-HD-Aoede` (Spanish) or `en-GB-Chirp3-HD-Aoede` (English). |
| `GEMINI_API_KEY` | empty | Gemini API key (Google AI Studio), for the `gemini` voice. |
| `GEMINI_TTS_VOICE` | empty | Gemini voice. Empty: `Aoede`. |
| `PEXELS_API_KEY` | empty | Pexels key, for licensed photographs that need no credit (`coursekit media stock --photos`). |
| `YOUTUBE_API_KEY` | empty | YouTube Data API key: `coursekit videos find` searches the videos of the official channels with it (without it, with the search provider of `research`). |
| `MAGNIFIC_API_KEY` | empty | Magnific key, for generated images. coursekit checks that it is set; the media agent uses it. |
| `PIPER_VOICE` | empty | Path to a Piper voice model (`.onnx`) for local draft narration. `coursekit setup --media` downloads one and fills this in. |
| `PIPER_SPEAKER` | `0` in `.env.example` | Speaker number of the Piper voice. |

### Web research (optional)

[`coursekit research`](03-commands.md#coursekit-research) looks for official sources with one search API: the one `RESEARCH_PROVIDER` names, with its key. A key alone does nothing; without both, the agents use their own web search. In the tests of official sources made to choose them, Exa found the official source most often, above all for single facts; Perplexity, Brave and Tavily follow. The queries go to the provider, so they tell it the subject of the course: check its terms on the data it keeps. How it searches is in [`research`](#research-official-sources-through-a-search-api).

| Variable | Default | Meaning |
|---|---|---|
| `RESEARCH_PROVIDER` | empty | `exa`, `perplexity`, `brave` or `tavily`. |
| `EXA_API_KEY` | empty | Exa key. |
| `PERPLEXITY_API_KEY` | empty | Perplexity key (its Search API). |
| `BRAVE_API_KEY` | empty | Brave Search API key. |
| `TAVILY_API_KEY` | empty | Tavily key. |

### Variables outside `.env`

| Variable | Meaning |
|---|---|
| `COURSEKIT_PROJECT` | Real environment variable: path of the project root. When set, coursekit uses it instead of looking for `project.yaml` upwards from the current folder. |
| `COURSEKIT_HOME` | Real environment variable: folder of the per-machine store. When set, it replaces the default folder of the user's data (see [The per-machine store](#the-per-machine-store)). It is read by `coursekit setup`, `coursekit doctor` and `coursekit uninstall`: set it the same way for the three. |
| `NODE_EXTRA_CA_CERTS` | Path of the corporate CA certificate for Node tools (Claude Code, opencode, npm). If `network.ca_bundles` lists a file that exists, `coursekit setup` offers to set it (and `UV_NATIVE_TLS=1` for uv) permanently for your user, and `coursekit doctor` reports whether it is set. |
| `UV_NATIVE_TLS` | `1` makes uv use the system certificate store. `coursekit setup` sets it for its own run when a CA bundle is found. |
| `LC_ALL`, `LC_MESSAGES`, `LANG` | System language, used for the messages when nothing else says otherwise. |

## The `config/` files

The eight configurations are `rules`, `directives`, `media`, `delivery`, `import`, `capture`, `video` and `research`. Every project gets `config/<name>.example.yaml` with the complete package defaults (a reference, never read). To change something, create `config/<name>.yaml` with **only the keys you change**; `coursekit init --update` refreshes the examples without touching your overrides.

The same keys can be written in a `<name>:` section of `project.yaml` (wins over `config/`) or of a course's `course.yaml` (wins over both, for that course only).

### `rules`: production rules

Structure (units, sections, objectives, hours) is not set here: it comes from each course's approved instructional design. These are the checks applied on top of it.

| Key | Default | Meaning |
|---|---|---|
| `pages_per_hour` | `10` | Pages of learner-facing text per hour of study. |
| `words_per_page` | `500` | Words per page. Minimum words of a section = pages (rounded up) × `words_per_page`; the minimum is stored in `course.yaml` by `coursekit sync`. |
| `defaults.approach` | `expository` | Approach of new courses: `expository` or `decision-based` (see [Decision-based courses](06-content.md#decision-based-courses)). `coursekit new --approach` chooses it for one course. |
| `defaults.intro_section` | `true` | New courses start with an introduction-and-objectives section in every unit. |
| `defaults.summary_section` | `true` | New courses end every unit with a summary section. |
| `defaults.structure` | `sin_modulos` | Structure of new courses: `sin_modulos` or `con_modulos` (slxd structural pattern). |
| `defaults.design_tool` | `slxd` | Where the instructional design of new courses is made: `slxd` (the design matrix of slxd, through its MCP server) or `local` (`design/design.yaml` in the course, checked and exported by [`coursekit design`](03-commands.md#coursekit-design); no slxd needed). `coursekit init` writes `local` in `project.yaml › rules` when you choose it, and `coursekit new --design-tool` chooses it for one course. |
| `defaults.grading.passing_score` | `50` | Passing score of a test, when the design does not give that assessment activity its own (`notaAprobado`). |
| `defaults.grading.attempts` | `2` | Attempts allowed per test, when the design does not give that assessment activity its own (`intentosMax`; `0` is unlimited). |
| `inclusive_language` | `neutral` | How the texts name people. `none`: the generic masculine where the language has one (es: «los alumnos»). `neutral`: collective and epicene words, «quien», «la persona» (es: «el alumnado», «quien aprende»; en: singular they), with no doubling and no slashes. `split`: both forms in full where the language marks gender (es: «el alumno y la alumna»), a neutral word when there is one. `slash`: both forms with a slash (es: «el/la alumno/a»), hard to read and to hear in a screen reader. The design (also the texts of the matrix), the writing and the review follow it. `verify` warns, with the words of `lang/<code>.yaml › inclusive`: with `neutral`, about each word that names people in the generic masculine (its lines and the neutral alternative) and about the forms with a slash or an @; with `split`, about the slashes. A course may set its own in `course.yaml › rules`. |
| `ableist_language` | `warn` | Expressions that use a disability or a part of the body as a metaphor (es: «a ciegas», «con buen pie»; en: "turn a blind eye") or that name disabled people badly. `warn`: the writing avoids them and `verify` warns of those of `lang/<code>.yaml › ableist`, with an alternative; `off`: not checked. A project adds its own with `forbidden › terms`. |
| `expository.cycle` | `[problem, activation, demonstration, application, integration]` | Parts of a content section of an expository course, in order: a problem of the work of the audience, what the learner already knows or does, the principle shown on a worked example, the practice with less help each time, and how they will use it in their work. A project or a course keeps only the parts it wants (an empty list: no cycle). The introduction does the activation and the summary the integration; a content section does them only when it brings something of its own. See [Expository courses](06-content.md#expository-courses). |
| `decision_based.cycle` | `[challenge, explanation, practice, decide_again, closing]` | Order of the parts of a content section in a decision-based course: a simulation opens it (`challenge`), the explanation builds on what the learner lived through, then practice, an optional second simulation (`decide_again`) and the closing. |
| `decision_based.optional` | `[decide_again]` | Parts of the cycle the writer may leave out when the section has practised enough. |
| `decision_based.min_simulations_per_content_section` | `1` | Simulations required in every content section of a decision-based course. |
| `decision_based.rewind` | `true` | The learner may go back to a checkpoint of a simulation and try another path. |
| `decision_based.decision_seconds` | `15` | Thinking time of each decision. A simulation takes the time of what is read on its longest path (situation, variants, the decisions taken, their feedback, the debriefing) at the words-per-hour pace of the course, plus these seconds per decision: those words count in its section like any text. The scored simulations of `assessment.md` count in the activities section of their unit (a section without objectives); without one, `verify` fails. A simulation longer than its section fails too. |
| `design.competencies_per_course` | `"2–4"` | Guidance given to the design agent: competencies per course. |
| `design.objectives_per_unit` | `"2–4"` | Guidance: objectives per unit. |
| `design.unit_hours_step` | `0.5` | The hours of each unit are a multiple of this (whole or half hours; `0`: any): people see the hours of the units (the course sheet, the catalog, a certificate). The sections split their unit freely. `coursekit sync` warns about a unit that does not fit. |
| `design.intro_share`, `design.summary_share` | `0.05`, `0.05` | The most the introduction and the summary of a unit take of its hours (a unit of 2 h: 0.1 h each), rounded up to the next 0.05 h: they present and recap, they do not teach. `coursekit sync` warns about one that takes more (not in a migrated course). |
| `brief.passage_words` | `200` | The material is cut into passages of about this many words (and at every heading) for `coursekit brief --find` / `--section`. |
| `brief.passages` | `8` | Passages a search returns (`--top` changes it). |
| `brief.reference_sources_max` | `5` | When a course is about an application or a regulation, the design agent proposes at most this many official sources (the documentation of the application, the text of the regulation) to add to `brief/links.md`, and asks you to confirm them; in a session with no one to ask it adds them and says so. |
| `brief.large_words` | `20000` | Above this many words of material, the writer searches it per section (`coursekit brief CODE --section U.S`) instead of reading it. |
| `misconceptions.per_objective` | `2` | Common errors the design lists for each objective in `design/misconceptions.yaml`, signed with the design (`coursekit approve design` asks for them); the content shows and explains each one. `0`: the course does without them, and `verify` checks the file only if there is one. See [Common errors](06-content.md#common-errors). |
| `review.scripts` | `required` | `required` or `none`. `required`: a person approves the script of a screen recording and the montage of a video (`coursekit approve script CODE --asset ID`) before it is captured or voiced, and again if it changes. `none`: they are made without. The handoff signs them by itself. |
| `review.media_style` | `required` | `required` or `none`. `required`: a person signs the style guide of the media in force (`theme/branding/media-style.md`, signed once for the project with `coursekit approve media-style`, or the course's own, with `coursekit approve media-style CODE`) before any visual resource is marked produced, and again when it changes; the handoff signs it itself. `none`: the guide is used without a signature. |
| `review.ai` | `required` | `required` or `skip`. `required`: an AI review comes before each unit's sign-off. `skip`: a unit that passes `coursekit verify` counts as reviewed and the person's sign-off is the review. Either way a person can record their own review of a unit with `coursekit reviewed --by`. |
| `handoff.rounds` | `2` | Attempts per step of `coursekit handoff` (writing a unit, its review with its fixes, the design sign-off, media, assembly, delivery) before it stops. `--rounds` changes it for one run. |
| `handoff.stop_on_unchecked_videos` | `true` | While videos on a forbidden site that the agent proposed from an official channel (`coursekit videos`) wait for a person to approve or reject them, `coursekit handoff` stops before the content goes into creator and says so; `coursekit handoff CODE` carries on once they are settled. `false` lets it go on and lists them in its final message. |
| `handoff.media_tools` | `[]` | Programs the media agent may run when nobody can approve them (the handoff, `--headless`). Without this rule it may run `coursekit`, `npx`, Python and every program the recipes of the media configuration declare in `needs` (`bin`, `media`: `vhs`, `piper`, `stable-ts`…, also those of your own `config/media.yaml`). Add the rest here, for example `[blender, gs]`. `bash`, `sh` and `node` let the agent run any command and are never taken from the recipes: add them only if you accept that. `["*"]` (quoted in YAML) lets it run any program directly, with Claude Code: what is always denied (`git push`, `coursekit approve`…) stays denied. The agent may also read the folder of the store where the Remotion workspace lives. |
| `assembly.code_languages` | `[]` | Languages that creator adds to the list of its code block (`codeLanguage`) after this version of coursekit, for example `[toml]`. Every code block says its language, never `auto` (creator's guess, which goes wrong with short code and with what is not code): the language of the fence or its alias (`ts`, `sh`, `pwsh`, `patch`…) when creator has it; `shell` ("Terminal") for a `text` or unlabelled block that is a terminal session or a run of commands, and for `console`, `terminal`, `cmd`; `plaintext` for any other text (output, a conversation) and for a language creator lacks (`toml`, `ini`), until it is listed here. |
| `update.mode` | `off` | (Write `off`, `propose` or `apply`; a YAML `off` or `no` means off.) `coursekit config rules --course CODE` shows the one in force for a course. The optional check for out-of-date content ([Update out-of-date content](02-workflow.md#update-out-of-date-content-optional)): `off` (the handoff does not run it; `/update-unit` still works), `propose` (the handoff runs it before the AI review of each unit and writes only the report) or `apply` (it also writes the plain-fact changes that have an official source). |
| `forbidden.hosts` | `[]` | Sites whose address (link or plain URL, subdomains included) must not appear in `content.md` or `assessment.md`, e.g. `[youtube.com, youtu.be, vimeo.com]`: each occurrence is an error of `coursekit verify`, except a video that `coursekit videos` registered as approved (official channel) or proposed (a warning). A course sets its own in `course.yaml › rules › forbidden`. |
| `forbidden.allow_channels` | `[]` | Official channels whose videos are allowed on the sites of `forbidden.hosts`, by handle, id, name or address (for example `["@AcmeSupport", "UC…"]`): `coursekit videos check` approves a video whose channel is one of them. See [`coursekit videos`](03-commands.md#coursekit-videos). |
| `videos.channels` | `[]` | The official channels of the project (the makers of the applications and the bodies its courses teach), by handle, id, name or address: `coursekit videos find` searches their videos and `coursekit videos check` approves them as it does those of `forbidden.allow_channels`. A course sets its own in `course.yaml › rules › videos`. See [Videos of official channels](06-content.md#videos-of-official-channels). |
| `forbidden.terms` | `[]` | Words or phrases that must not appear (case-insensitive, whole words): each occurrence is an error of `verify`. Use it to be sure that what you asked the writer to remove (a region, a brand) is gone. |
| `content.import_max_growth` | `2.0` | Imported course (`design.origin: import`): `content.md` may have up to this many times the words of its package (the new activities of the design add some); above it `coursekit verify` fails, because the client's text is reused, not written again. The skeleton of an imported unit shows the page of the package each section comes from and its words, not a minimum. Below half of the words of the package it warns that text may be missing. |
| `content.word_margin` | `0.05` | Recommended margin over the minimum words (`0.05` = 5 %). Below it, `coursekit verify` warns; below the minimum itself it is an error. |
| `content.word_margin_max` | `0.15` | Above the minimum words of a section by more than this (`0.15` = 15 %), `coursekit verify` warns that the section takes longer than its hours. Only a warning. |
| `content.placeholders_per_hour` | `2.5` | Media placeholders required per unit hour (rounded up). |
| `content.min_placeholder_types` | `4` | Distinct placeholder types required per unit (capped by the number of placeholders required). |
| `content.interactive_per_hour` | `4` | Distinct interactive directives required per hour of a content section. |
| `content.min_interactive_per_content_section` | `1` | Floor for the previous rule: every content section needs at least this many. |
| `content.questions_per_objective` | `5` | Question bank size per objective of the unit (a shortfall is a warning). |
| `content.bank_practice_overlap` | `0.5` | A question of the test bank whose words (question and options, without feedback) are this share or more of all the words it and a practice question of `content.md` have between them repeats the situation of that practice: `verify` warns, because the test has to put the learner in a new one. `0`: not checked. |
| `content.reflections_per_unit` | `1` | `:::reflection` the summary section (or the last one) must have: the learner looks back at what they did and how they will apply it. A shortfall is a warning; `0` turns it off. |
| `content.card_max_words` | `35` | The most words of the back of a card (`:::flashcard-gallery`, `:::flashcards`): a longer definition does not fit in a card, and a glossary with long definitions goes as an `:::accordion`. `verify` warns; 0: not checked. |
| `content.chunk_max_words` | `250` | Cognitive load: the most words of prose the learner reads in a row, without a heading, a directive, a medium, a highlight (`>`), a list or a table (a blank line does not break the run). `verify` warns, except in an imported course; `0` turns it off. |
| `content.paragraph_max_words` | `70` | The most words of a paragraph of running prose: one idea per paragraph, read on a screen. `verify` warns, except in an imported course; `0` turns it off. |
| `readability.audience` | `general` | How demanding the prose may be: `basic`, `general` or `specialist` (a project may add its own with its numbers). Picks the values below. |
| `readability.long_sentence_words` | `basic: 25`, `general: 30`, `specialist: 40` | A sentence with more words is long. |
| `readability.long_share_max` | `0.2` | Share of long sentences of a section above which `verify` warns. |
| `readability.min_index` | `basic: 65`, `general: 55`, `specialist: 40` | Readability index of the language (Szigriszt-Pazos in Spanish, Flesch in English; 65 or more easy, 55–65 normal, 40–55 somewhat hard) below which `verify` warns. Other languages are measured only by the length of their sentences. |
| `readability.min_sentences` | `10` | A section with fewer sentences of prose is not measured. |
| `content.placeholder_types` | `image`, `illustration`, `icon`, `video`, `animated_gif`, `infographic`, `diagram`, `simulation`, `terminal_demo`, `audio`, `job_aid` | Placeholder types allowed in the content, by **id**. The author writes the word of the course language in the placeholder (`Infographic`, `Infografía`…) and `verify` maps it to the id; a type that is not in the list is an error. A list you write replaces the whole list, and the ids must match the keys of `types` in the `media` configuration. The table of ids and words is in [Resource types and directive keys by language](06-content.md#resource-types-and-directive-keys-by-language). |
| `content.visual_types` | `image`, `illustration`, `icon`, `infographic`, `diagram`, `animated_gif`, `video`, `terminal_demo` | The resources that count as visual support of a section (interactives do not). |
| `content.visual_sections` | `[intro, summary]` | The kinds of section that always carry at least one visual resource. |
| `content.visual_decision` | `true` | Every content section carries a visual resource, or says why not with `<!-- NO IMAGE: reason -->` (the word of the course language, `lang/<code>.yaml › no_visual`), so the writer always asks whether it would read better with one. |
| `content.visual_per_words` | `1500` | A content section carries one visual resource for every this many words of its own; `verify` warns (0: not checked). |
| `content.photo_types`, `content.photos_per_unit` | `[image]`, `1` | A unit carries at least this many resources of these types (photographs, captures of a real application), so it does not rest only on what is drawn; `verify` warns. |
| `content.photo_per_words` | `1000` | A unit carries about one photograph or capture (the types of `photo_types`) for every this many words of its content sections, each where the text describes the situation it shows: at the start, in the middle or at the end of a section. `verify` warns when there are fewer, and when three or more all open their sections; `0` turns it off. |
| `content.drawn_types`, `content.visual_mix_max` | `[infographic, diagram]`, `0.6` | In a unit with three visuals or more, no more than this share of them are of these types; `verify` warns (null: not checked). |
| `content.allowed_symbols` | `★✔✘·—‹›` | The only pictographic symbols allowed in the text; any other is an error. |

`defaults.*` only seeds **new** courses: it is copied into `course.yaml` by `coursekit new`. For an existing course, edit its `course.yaml` (see below).

### `directives`: directives and creator bricks

Registry of the `:::name` directives of the content format and the creator brick each one becomes.

| Key | Meaning |
|---|---|
| `synced_with_creator` | Date the registry was last compared with the creator brick catalog (`/sync-directives` updates it). |
| `directives.<name>.brick` | Creator brick type the directive becomes (for example `ACCORDION`). |
| `directives.<name>.role` | `interactive` (counts towards the interactive minimum), `question` (practice or assessment question) or `static` (highlighted text, does not count as interactive). |
| `directives.<name>.use` | One-line guidance on when to use it (written in English in the defaults). |
| `not_directives.<BRICK>` | Creator bricks that are not directives (plain Markdown, placeholders, unused), with a note. |
| `component_equivalents.<component>` | What to use instead of a common e-learning component that has no brick (shown as a hint when a writer uses it). The defaults cover `stepper`, `hotspots`, `reveal`, `toggle-compare`, `checklist`, `tooltips`, `modal`, `branching-scenario` and `simulated-terminal`. |
| `activity_types.<type>` | The directives that carry each type of learning activity of the design (`activities.learning[].type`, the ids of `design.yaml`): `verify` warns when the section of an activity (the one the design gives it, else the activities section of the unit) has none of them. Defaults: `classification` (`sorting-groups`, `match`), `interactive_decision` (`scenario`, `conversation`, `single-choice`), `branching_scenario` and `guided_simulation` (`scenario`, `conversation`), `hotspot_analysis` (`scenario`, with `hotspots`). A type not listed is not checked. |
| `shuffled_options` | The question directives whose options or items a platform may shuffle (Moodle, creator): `verify` gives an error when their feedback names an option by its position or letter ("the third one", "option b", "all of the above"). Default: `single-choice`, `multi-select`, `true-false`, `match`, `sorting`, `sorting-groups`, `order-words`. The words it looks for are those of the course language (`lang/<code>.yaml › positional_feedback`). |

The default directives are, by role: `interactive` (`accordion`, `tabs`, `carousel`, `carousel-quotes`, `flashcards`, `flashcard-gallery`, `labelled-graphic`, `timeline`, `dialog` and the games `word-search`, `wordle`, `hangman`, `pasapalabra`, `memory`, `trivial`), `question` (`single-choice`, `multi-select`, `true-false`, `sorting`, `match`, `sorting-groups`, `fill-in-the-blank`, `order-words`, `short-answer`) and `static` (`note`, `highlight`, `quote`). Because mappings merge, you can add a directive or change the `role` of one by writing just that entry. `coursekit directives check FILE` compares the registry with a saved `list_brick_types` result.

### `media`: production options

For each placeholder type, an ordered list of options; `coursekit media plan` keeps, for each asset, the options whose requirements are met.

| Key | Meaning |
|---|---|
| `visual.style` | Visual style of the scenes, characters and objects of the simulations and of the illustrations: `flat`, `pixel-art`, `3d`, `isometric`, `illustration` (default) or `photo`. A course changes it in `course.yaml › media › visual › style`; the details go in the [style guide of the media](07-media.md#the-style-guide-of-the-media). |
| `visual.fallback` | The style used when no image generator is available (default `flat`): the illustration role draws it as SVG. |
| `connectors` | `[]`: connectors that the media and illustration agents may use in the sessions without an interface (`--headless`, the handoff), by their name as Claude Code lists them, for example `[magnific, ElevenLabs]`. A name of a server of the project (`.mcp.json`) is that server; any other is a connector of the account in claude.ai. The options with `needs: {mcp: …}` come from them. A session without an interface cannot sign in: log in to each one once with `/mcp` in a session with an interface; if one is not connected, the stop says so. With an interface the person approves each tool. Only Claude Code: Codex and opencode do not read them. |
| `enlarge` | `null`: the resource types whose images open enlarged, full screen, when pressed (creator's `enableEnlarge`; the html package has no enlarged view), e.g. `[infographic, diagram, image]` to keep it for what has detail to read; a grid or a carousel of images is enlarged when one of its images is of a type of the list. `null`: the theme of creator decides for every image (`advancedStyles.lightboxStyles.enlargeImages`, on by default). |
| `icons` | `{base: {package: lucide-static, version: 1.66.0, license: ISC}}`: the free set whose shapes an icon the set of the project lacks may start from (`coursekit media icons --base`), always redrawn with the rules of the brand. See [The icon set of the project](07-media.md#the-icon-set-of-the-project). |
| `photos` | `{providers: [pexels, magnific], attribution: avoid, results: 12, orientation: null}`: the licensed photographs (`coursekit media stock --photos`). `providers`, searched in order, each only with its key in the `.env`; `attribution: avoid` puts first the photographs that ask for no credit (`any`: the order of the providers); `results` per provider; `orientation` (`landscape`, `portrait`, `square`) or `null`: the one asked when the specifications of the resource say none. See [Licensed photographs](07-media.md#licensed-photographs). |
| `stock` | `{color: black, ink: text, paper: background}`: the illustrations taken from the illustration sources of the brand (`coursekit media stock`). `color` filters the search (`black`, the line versions, and a colour one is refused; `null`, any); the SVG taken is recoloured, its dark colours to the role `ink` of the tokens and its light ones to `paper`. See [Illustration sources](07-media.md#illustration-sources). |
| `speakers` | `{learner: [], anonymous: [], avatars: {}}`: the speakers of the dialogues that get no portrait made for them, by the name written in the dialogues. `learner`: other names that stand for the learner (`You` always does). `anonymous`: speakers that stand for anyone (`Person`, `Client`): no portrait, and allowed outside the cast of a decision-based course. `avatars`: a speaker always shown with the same image of the brand (`{Assistant: theme/branding/assistant.png}`, a file of the course or of the project), which `media extract` takes as their portrait. See [Speakers without a portrait](07-media.md#speakers-without-a-portrait). |
| `fonts` | `auto`: the fonts of the brand every resource made on this machine is drawn with (a video, an SVG exported as PNG), so it does not depend on the fonts installed: a stylesheet of the project with `@font-face` rules. `auto` is `theme/branding/fonts/fonts.css` of the course, else of the project, when it exists (`coursekit brand` writes it); `null`, the fonts of the machine. |
| `voice` | Options for narration (Video and Audio). A course uses one provider for all its narration. |
| `subtitles` | Options for subtitles. |
| `types.<id>` | Options for each placeholder type, keyed by its id: `image`, `infographic`, `diagram`, `animated_gif`, `terminal_demo`, `video`, `audio`, `simulation`, `job_aid`. A project override of `types` uses the same ids (not the words of the content); mappings merge, so `types: {image: [...]}` replaces only the options of `image`. |
| `depicts` | `required_for`: the types whose resources say what they show (`--depicts interface|concept`) before they are produced with a generated recipe; `interface_recipes`: the only recipes that may make what shows a real interface (`imported`, `screenshot`, `screen-recording`, `vhs`, `asciinema`). See [The interface of a real application is never invented](07-media.md#the-interface-of-a-real-application-is-never-invented). |
| `checks` | What `coursekit media check` looks at: `loudness_lufs` (`-16`), `true_peak_db` (`-1`), `loudness_tolerance` (`1` LU), `max_cps` (`17` characters per second of a caption), `alt_max_chars` (`150`: the longest alternative text of an image; `media set`, `media plan` and `verify` warn of a longer one; `0` turns it off), and the contact sheet of `coursekit media sheet`: `sheet_frames` (`24`) and `sheet_width` (`480` px). |
| `statuses` | Life cycle of an asset: `pending`, `scripted`, `produced`, `uploaded`. |
| `job_aid` | The page and the style of the job aids, their own (paper is not a screen), set from the brand by `/define-theme`: `page` (`A4` by default, `A5`, `letter`, `legal` or a size such as `210mm 99mm`), `orientation` (`portrait` by default, or `landscape`), `margins` (`16mm 16mm 18mm`), `text` (the typography of `kicker`, `title`, `heading`, `subheading`, `body` and `quote`: `family` of the fonts of the brand, `size` in pt, `weight`, `style`, `transform`, `tracking` in em, `leading` and `color`, the name of a role of the theme; null: what the template draws) and `shapes` (`rule` and `rule_color` of the line under the header, `radius`, `border`, `fill`). A course changes it in `course.yaml › media › job_aid`. The template is `theme/templates/job-aid.html` of the course, else of the project, else the one of coursekit; see [Job aids](07-media.md#job-aids). |
| `uses_theme` | Placeholder types whose production uses the theme tokens. Type ids; default: `infographic`, `diagram`, `animated_gif`, `simulation`, `video`, `terminal_demo`, `job_aid`. For these types `coursekit media plan` warns when the tokens (the course's own, else the project's) are missing or were written by hand, and when an asset was made with other tokens; `coursekit media set --status produced` or `uploaded` is refused when the tokens are missing or were written by hand unless `--force` is given, and records the tokens the asset was made with. It is a list, so a list you write replaces the whole list. See [Theme tokens](07-media.md#theme-tokens). |

```yaml
# config/media.yaml: only licensed stock for images (the key is the id, not the word `Image`)
types:
  image:
    - {id: creator-stock, needs: {mcp: search_stock_images}, how: "Licensed stock only"}
```

Each option has `id`, `how` (description), `needs` (requirements) and optionally `only` (restricts the option to some content: `terminal` or `decorative`) and, for a generator, `model`, `resolution` and `variants` (versions generated per image to choose from; 1 when absent), which the media agent must use: they keep the cost in credits under control. `coursekit media plan` prints them. `needs` can combine:

| Requirement | Met when |
|---|---|
| `env: VAR` | the variable is set (`.env` or shell); a list `[A, B]` needs all of them |
| `bin: CMD` | the command is installed |
| `mcp: TOOL` | the agent has that MCP tool (only the agent can check it) |
| `media: X` | the command `X` is on the `PATH` (`coursekit setup --media` installs `piper` and `stable-ts`) |
| `path: P` | the path exists inside the project (for example `tools/remotion/node_modules`) |
| `none` | always |

The default voice chain is `elevenlabs-api`, `azure-api`, `google-api`, `gemini-api`, `elevenlabs-mcp`, `piper`; subtitles: `elevenlabs-timestamps`, `stable-ts`. Remember that lists are replaced whole: to remove one voice option, write the complete `voice` list without it. The `gemini` block (`model`, `style`, `chunk_bytes`, `tier`, `flex_fallback`) sets the Gemini voice ([The Gemini voice](07-media.md#the-gemini-voice)).

### `delivery`: SCORM export and client review

With the creator backend the `export.*` keys go to the creator export. With the html backend coursekit builds the package itself and reads only `export.standard` (the SCORM version of `imsmanifest.xml` and of the player) and `file_name` (the name of the zip); `deliveryType`, `reporting` and `scoreSource` do not apply.

| Key | Default | Meaning |
|---|---|---|
| `export.deliveryType` | `lms` | Delivery type passed to the creator export. |
| `export.standard` | `scorm_1_2` | `scorm_1_2` or `scorm_2004`. Both backends use it. |
| `export.reporting` | `passed_incomplete` | `passed_incomplete` or `completed_incomplete`. |
| `export.scoreSource` | `quiz` | `quiz` or `lessonProgress`. |
| `file_name` | `{code}-U{unit:02d}-v{version}-{standard}.zip` | Name of each package inside `courses/<CODE>/delivery/`. `{standard}` is the standard without underscores (`scorm12`, `scorm2004`). `coursekit delivery name CODE --unit N --version V` prints the expected name. |
| `assessment.placement` | `unit` | Where the tests of the course go: `unit` (inside the package of their unit) or `separate` (all of them in one package of their own after the units, one more unit to assemble and deliver; the units then report their progress and that package the score). See [Where the tests go](08-assembly.md#where-the-tests-go). |
| `assessment.format` | `platform` | `platform` (the tests are lessons of the packages, in creator or html) or a question bank the LMS imports: `aiken` (single choice only), `gift` or `moodle-xml` (single choice, multiple choice, true/false, matching, sorting into groups as matching, short answer and fill in the blanks) or `qti` (IMS QTI 2.1, those and sorting; creator backend only). Moodle XML also takes sorting (the ordering type of Moodle 4.4 or later). With a bank the questions leave the packages (with the creator backend creator exports it from a content of their own, except `aiken`; with html `coursekit delivery questions` writes it), the scored simulations stay in one, and `verify` refuses in `assessment.md` the question types the format cannot take. |
| `shuffle_options.practice`, `shuffle_options.assessment` | `true`, `true` | Whether each learner sees the options of a question in a different order, in the practice of the content and in the tests. It applies to `single-choice`, `multi-select` and `sorting-groups` (`sorting` and `order-words` are always shuffled, `true-false` never). A question sets its own with `shuffle: yes` or `shuffle: no` (`barajar: sí` / `barajar: no` in Spanish). creator: the `shuffleOptions` of the brick; html: the player; Moodle XML: the `shuffleanswers` of the question. GIFT and Aiken cannot say it: the quiz of Moodle decides. |
| `shuffle_questions` | `true` | Whether each learner sees the questions of a test in a different order (in the html backend, each time the test is opened). creator: the `shuffleQuestions` of the quiz of the lesson; html: the player. A question bank (`aiken`, `gift`, `moodle-xml`, `qti`) cannot carry it: the order is a setting of the quiz of the LMS (in Moodle, "Shuffle" in the questions page of the quiz), and `coursekit delivery questions` reminds of it. |
| `client_review.required` | `false` | Whether the client must review the assembled course before it is delivered. With `true`, the delivery commands (`coursekit delivery check`, `name` and `add`, that is, `/deliver`) are refused until the last round of `coursekit client` is `approved` or `skipped` (`coursekit client CODE skip --reason "..."`). With `false`, delivering needs no round, and you can still open one. |

The client review is the optional stage between `assembly` and `delivered`; see [Workflow](02-workflow.md#client-review-optional). Like every key of `delivery`, `client_review.required` can be overridden per project (`config/delivery.yaml` or the `delivery:` section of `project.yaml`) and per course, so one course can require the review in a project that does not:

```yaml
# courses/PWD/course.yaml
delivery:
  client_review:
    required: true
```

### `import`: eXeLearning packages

What `coursekit import` and the `.elp` files dropped in `brief/sources/` become. The tree of pages becomes headings, the text becomes Markdown, and the interactive iDevices keep their kind of interactivity; only the generic iDevices (made in the iDevice editor of eXeLearning, such as the "Warning" or "Definition" boxes of a template) need a rule, because they only have a title and a label.

| Key | Default | Meaning |
|---|---|---|
| `idevices` | a list of rules | Rules tried in order; the first whose `match` (a case-insensitive regular expression tested on `<title of the iDevice> <label of its first field>`) matches wins. `action` is `drop` (left out, counted with its text in the import report), `text` (plain paragraphs, what an iDevice with no rule gets), `note`, `highlight`, `reflection` or `quote` (the directive of the same name, with the label as its title). |

The default rules drop the prompt that comes before an interactive (`click`; ours bring their own), and turn warning, definition, example, "did you know" and reflection boxes into `:::note`, `:::highlight` and `:::reflection`. A list is replaced whole: to add a rule for your template, copy the default list into `config/import.yaml` and add yours. Details of the conversion: [Import from eXeLearning](02-workflow.md#import-from-exelearning).

### `capture`: real captures of an application

The profiles of the web applications, the permissions of [`coursekit capture`](03-commands.md#coursekit-capture) and what is covered in a capture. Nothing is captured until a project turns it on.

| Key | Default | Meaning |
|---|---|---|
| `enabled` | `false` | Whether the project captures at all. |
| `grant_minutes` | `480` | How long a permission of `coursekit capture allow` lasts unless it says `--minutes`. `0`: it does not expire, it lasts until `coursekit capture revoke`. |
| `modes` | `[browser, desktop, terminal]` | The ways of capturing the project allows: `browser` (a web application in a browser coursekit opens), `desktop` (a window of a program of the machine) and `terminal` (a shell of its own in a stage of the course, macOS and Linux). |
| `profiles` | `{}` | The web applications, one profile each. The key is the name `coursekit capture login` uses (lowercase letters, digits and hyphens). Each one has `start_url` (where it opens), `allow_domains` (the only domains it may open; a domain covers its subdomains, and the single sign-on domain goes here too if the login goes through one) `account` (only a label of which account it is, never a user name or a password), optionally `login: false` (a site that needs no account: no `capture login`, and `start_url` may be left out when the brief says where to start) and, optionally, `login_url` (the start of the address of the login page: landing there ends a capture session, and a person logs in again). The name `course` is taken: it is the built-in profile that records the course itself ([`coursekit capture`](03-commands.md#coursekit-capture)). |
| `browser.visible` | `true` | The browser is seen while it captures (a person can watch); `false` runs it hidden, for a machine with no screen. |
| `screenshot.max_edge` | `1920` | Pixels of the largest side of what the agent sees; its coordinates are in that space. |
| `screenshot.device_scale` | `2` | Browser: pixels per CSS pixel of the saved captures (2 is sharp on high-density screens). |
| `redact.patterns` | `email`, `iban`, `card`, `national_id`, `phone`, `ip` | The kinds of personal data, by id, with the regular expression that finds each one (Python syntax). Where the text is exact (the text of a page) coursekit also checks the known ids: the digits of a phone, the check digits of an IBAN, a card or a Spanish DNI/NIE, the numbers of an IP. On the pixels every text with the shape is covered, because the reading can be wrong. Add your own (an employee number, a file reference) with an id and an expression; the mapping merges key by key, so `card: null` turns one off. The first kind of the list wins when two overlap. |
| `redact.names` | `true` | Names of people: a known first name (`lang/<code>.yaml › capture_people`, the lists of every language) followed by one or two capitalised words. |
| `redact.extra_terms` | `[]` | Words always covered, whatever case (a real company, a project, a place). |
| `redact.selectors` | `[]` | Browser: CSS of the parts of a page that are always blurred (an account menu, a photo). Photos and avatars whose class, id or alt says so are blurred anyway. |
| `redact.pixel_check` | `true` | Browser: every screen is also read on the pixels (text in images, a canvas) and what is still there is covered. Without an OCR it says so, and only the page is cleaned. |
| `redact.faces` | `true` | Faces in photos and avatars, with the face detector of OpenCV (the `capture` extra). Without it, the review says the faces were not looked for. |
| `redact.pixels` | `pixelate` | How it is covered on the pixels: `pixelate`, `blur` or `solid`. |
| `redact.padding` | `4` | Pixels of margin around what is covered. |
| `redact.ocr` | `auto` | Who reads the text of the pixels: `vision` (Apple Vision, on macOS: it reads the accents of Spanish well and gives the exact box of each word), `rapidocr`, both installed with the `capture` extra, `tesseract` (the program of the machine, with the Spanish data for a Spanish course if installed) or `auto` (Vision on macOS, else rapidocr, else tesseract). A name is found also when the reading lost its accents. |
| `redact.video_fps` | `4` | Readings per second of a video; what one finds stays covered until the next one. |
| `replay.pause_ms` | `700` | `coursekit capture replay`: milliseconds of pause after each step. |
| `replay.move_ms` | `450` | Milliseconds the pointer takes to travel to each target. |
| `replay.type_delay_ms` | `70` | Milliseconds between letters. |
| `replay.fps` | `30` | Frames per second of the video. |
| `replay.cursor` | `true` | A visible pointer and a ring on each click (the screencast does not draw the one of the system). |
| `terminal.cols`, `terminal.rows` | `120`, `34` | Terminal mode: the size of the terminal, unless the `capture` block of the brief says `terminal: {cols, rows}`. |
| `terminal.width` | `1920` | Pixels wide of the images and the video the terminal is drawn in (the font size follows). The frame is always 16:9, the screen in its middle on its own background. |
| `terminal.font` | `""` | Path of a monospaced font; empty: the first found (Menlo on macOS, DejaVu Sans Mono on Linux). |
| `terminal.idle_limit` | `2` | Seconds: a longer pause of the recording (the model thinking between actions) is shortened to this. |
| `terminal.busy_limit` | `1.5` | Seconds: a wait of the program (only a spinner or a counter changes, nothing typed) is sped up to last this, never cut. `0` turns it off. |
| `terminal.busy_cells` | `40` | Cells that change at most in a piece of output that counts as part of such a wait. |
| `terminal.folder` | `projects` | Where a stage is mounted, inside the home folder (a `stage.yaml` can say its own `folder`). |
| `terminal.setup_timeout` | `600` | Seconds for each command of the `setup` of a stage. |
| `terminal.palette` | light, high contrast | `background`, `foreground` and the 16 `ansi` colors the terminal is drawn with; the player of a `.cast` gets them too. A program that paints its own colors keeps them. |
| `raw.keep_days` | `7` | Days the original of a recording is kept outside the project (to cover it again after a rejection); it is deleted when the capture is approved. |

```yaml
# config/capture.yaml
enabled: true
profiles:
  acme-admin:
    start_url: https://app.acme.example/
    allow_domains: [app.acme.example, sso.acme.example]
    account: demo administrator
```

### `video`: the style of the videos made as a montage

On top of the theme of the course (its colours and font families come from `theme/tokens.json`, never from here; the files of those fonts, the shapes and the weights can be set here), the style of the videos of [`coursekit video`](03-commands.md#coursekit-video). A course changes it in the `video:` section of its `course.yaml` (for example, a calmer motion for one course).

| Key | Default | Meaning |
|---|---|---|
| `motion.character` | `balanced` | How things move: `calm` (slow entrances, soft springs), `balanced`, `lively` (quick, snappy) or `none` (everything appears at its moment, with no movement inside the scene). |
| `motion.entrance` | `auto` | How things enter: `auto` (each piece its own way: rising, from its side, growing), `fade` (they appear), `rise` (they rise a little), `slide` (from their side), `scale` (they grow) or `none`. A scene changes it with its `entrance`, and with `reveal` whether its items enter one by one, as the narration names them, or all together; `scenes` can limit both like any other prop. |
| `motion.enter`, `motion.stagger`, `motion.fade`, `motion.damping` | of the character | One by one over the preset: frames an element takes to enter, frames between the items of a list, frames of the fade of a scene, damping of the springs (higher is calmer). A montage can also set them in its `motion:`. |
| `transition.type` | `auto` | How one scene gives way to the next: `cut`, `fade` (one dissolves into the other; with the same background only the content changes), `dip` (through the background colour), `push` (the new one pushes the old one aside), `wipe` (a band of the accent crosses the frame and uncovers the next) or `auto` (coursekit picks: `fade` between scenes on the same background, `dip` when it changes, `wipe` into a `chapter`, `fade` into the `outro`). A scene asks for its own with `transition:` in the script. |
| `transition.frames` | `null` | How long a transition lasts, in frames (`null`: those of `motion.fade`). The two scenes overlap for that time, taken from the margin after the narration of the scene before (`pad_seconds`): `coursekit video check` warns when it is longer, since the voices would overlap. |
| `transition.direction` | `left` | Where `push` and `wipe` move: `left`, `right`, `up` or `down`. |
| `transition.allow` | `[]` | The types a script may ask for (empty: all); another one is an error of `coursekit video check` (a warning in the handoff). |
| `chart` | `series: [accent]`, `single: null`, `bar: 56`, `end: null`, `rest: dim`, `rest_color: border` | The charts of the videos (`chart` scene), from the rules of data graphics of the brand: `series`, the colours of the series in order (a role of the theme or a hex); `single`, the colour of a chart of one series, as the bars of the `chart` scene (`null`: the first of `series`); `bar`, px of thickness of a bar; `end`, px of rounding of its end, the base straight (`null`: the corner of the style); `rest`, with `stress`, the bars that do not stand out: `dim` (their colour at 35 %) or `muted` (in `rest_color`). |
| `progress` | `track: border`, `fill: accent-ink`, `outline: false`, `height: 10` | The bars that show an advance (the pause of a `question`, the `progress` layer): `track`, the colour of the rail; `fill`, the colour of what is done (a role of the theme or a hex); `outline`, a line of `fill` around the rail, so an empty rail still shows; `height`, px of height of the bar of a question, which takes the whole width of the content. |
| `badge` | `fill: accent`, `ink: null` | The number of a step or of an item of a list (its circle, or a square with the radius of `shapes`): `fill`, its colour; `ink`, the colour of the number; each a role of the theme or a hex of the brand. `ink: null`: the one that reads on the fill (`on-accent` on the accent; else the text or the background colour, whichever contrasts more). |
| `stress` | `underline` | How a scene marks the word the narration stresses (`stress` of a quote, a key phrase, a title): `underline` (a line that draws itself under it), `highlight` (a band of the accent behind it) or `colour` (the word turns to the accent). |
| `background` | `shape` | The background of the scenes that do not ask for one: `plain`, `shape` (soft shapes of the accent) or `band`. |
| `photo_veil` | `color: background`, `opacity: 0.82` | The veil over a photo for background (`background: photo` of a scene), so its texts read: `color`, a colour of the theme (`background`, `surface` or `accent`; the texts take the colours that read on it) or `none` (no veil, only for a calm, light photo); `opacity`, from 0 (the photo as it is) to 1 (no photo). A scene may change both with `veil` and `veil_opacity`. |
| `logo.file` | `null` | A logo, by its path from the project (an image of `theme/branding/`, for example); it goes into the video as data. |
| `logo.corner`, `logo.scenes`, `logo.size` | `bottom-right`, `[title, outro]`, `64` | Where it goes, on which types of scene, and its height in px. |
| `shapes.radius` | `null` | Px of the corners of the panels and images (`0`: square). `null`: the radius of the theme; a theme from creator brings none, and then each piece draws its own. |
| `shapes.shadow` | `null` | `none` takes away the soft shadow of the panels and of the lower third; `null` keeps it. |
| `shapes.border` | `null` | Px of the border of the panels; `null`: `2`. |
| `weights.normal`, `weights.strong` | `null` | The weights of the text: what a piece draws at 600 or more takes `strong`, the rest `normal` (for a brand with two weights, e.g. `300` and `500`). `null`: those of the theme (`project.yaml › theme › weights`), else what each piece draws. |
| `fonts` | `null` | A stylesheet of the project with `@font-face` rules (e.g. `theme/branding/fonts/fonts.css`): the font files it points to (relative to it, inside the project) go inside the video, and the render waits until they are loaded, so a video does not depend on the fonts of the machine. The family names are those of the theme. A font loaded from the internet, or a file that is missing, stops the render with a message. `null`: the fonts of the brand (`media › fonts`), else those of the theme by name. |
| `format` | `{width: 1920, height: 1080, fps: 30}` | The frame of a video whose montage does not say it. |
| `pad_seconds` | `0.5` | Seconds of air after the narration of each scene. |
| `screencast.scale` | `1.4` | The zooms of a screen recording (the `screencast` scene), kept for details: how close a zoom goes at most. A focus with the box of what it shows goes only as close as the box fits. |
| `screencast.ease` | `1.2` | Seconds a zoom takes to go in and out. |
| `screencast.lead` | `0.4` | Seconds it starts going in before its words are said. |
| `screencast.min_hold` | `3.5` | Seconds a zoom stays at least (else until the end of the sentence that names it). |
| `screencast.margin` | `0.06` | Share of the frame left around the box of a focus. |
| `screencast.pad_seconds` | `1.0` | Seconds the recording goes on after the narration of a screencast scene (instead of `pad_seconds`). |
| `screencast.mark` | `true` | A mark around what a focus shows, when its box is known: its shape (`rect`, `round`, `ellipse`) and its tone come from the event. |
| `screencast.max_per_minute`, `screencast.min_gap` | `2`, `4` | `coursekit video check` warns above this many zooms a minute of recording, and of a zoom less than these seconds after another. |
| `text` | the look of today | The typography of each role of the text: `display` (the title of a cover), `heading` (the title of the other scenes), `subheading`, `kicker`, `body`, `quote`, `statement`, `label`, `stat` (the figure of a stat), `step` (the number of a step), `caption` and `code` (the code of a code scene; a monospaced font when the brand fixes none). For each: `family` (a family of the fonts of the brand, `theme/branding/fonts/fonts.css`; another one is warned of and left out), `size` (px of a 1920 x 1080 frame: it scales every text of the role in proportion, and a long title still shrinks to fit), `weight`, `style` (`normal`, `italic`), `transform` (`none`, `uppercase`, `lowercase`, `capitalize`), `tracking` (px between letters), `leading` (line height), `color` (the name of a role of the theme, never a hex; a text on the accent or on a dark photo keeps its ink), `numeric` (`tabular`, in `stat` and `step`) and `measure` (the longest line in characters, in `body`, `quote` and `statement`). `null`: what each piece draws; by default only the kicker is changed (uppercase, tracking 2). The live gallery shows them all in its Typography page. |
| `scenes` | `{}` | What the brand allows of the scenes and layers: coursekit offers every possibility and the project (or a course) narrows them. For each piece, `allow` gives the values a prop may take, `defaults` the value it takes when the script says nothing (with one value allowed, that one), and `<name>: false` leaves the piece out; `"*"` is for every piece that has the prop, and the piece's own rule wins over it. The catalog the agent reads and both galleries show only what is allowed; `coursekit video check` refuses the rest as an error and the render does not start, except in the handoff, where it is a warning that its log lists. A rule that leaves a prop without any value its piece has is warned of. Example: `scenes: {"*": {allow: {align: [left]}}, quote: false}`. |

### `research`: official sources through a search API

How [`coursekit research`](03-commands.md#coursekit-research) searches. Which API is personal, in the `.env` ([Web research](#web-research-optional)); the rest is here.

| Key | Default | Meaning |
|---|---|---|
| `results` | `10` | Candidates asked to the provider per search. |
| `show` | `5` | Candidates printed (and looked for in the language of the course). |
| `country` | `auto` | ISO code of the country of the search (`ES`, `MX`...). `auto`: `ES` for content in Spanish, none for any other language. |
| `prefer_domains` | `[]` | Official domains the project trusts (a domain covers its subdomains): their candidates go first. It reorders, never filters. |
| `localize` | `true` | Look for each candidate in the language of the course: the translation its page declares (`hreflang`), its address with the language changed, then `localize_rules`. Taken only when the page says it is in that language. |
| `localize_rules` | `[]` | Rewrites for sites that have the translation but neither declare it nor follow the usual pattern: `{host, from, to}`, with `{lang}` for the language of the course. |
| `max_per_course` | `150` | Searches per course (counted in `brief/research-log.md`) before the command refuses. |
| `warn_at` | `0.8` | Fraction of the limit from which it warns. |
| `providers.<id>` | | What each provider receives: `exa.type` (`auto`), `perplexity.search_type` (`web`), `brave.extra_snippets` (`true`), `tavily.search_depth` (`basic`). |

```yaml
# config/research.yaml
prefer_domains: [boe.es, aepd.es, incibe.es]
localize_rules:
  - {host: docs.python.org, from: "/3/", to: "/{lang}/3/"}
```

## `course.yaml`: what a person may set per course

`course.yaml` is the record of a course and is mostly maintained by commands. These are the keys that a person may edit by hand:

| Key | Meaning |
|---|---|
| `language` | Language of this course (`es` or `en`); by default the project's `content_language`. |
| `assembly.backend` | `creator` or `html`: the backend that assembles this course, instead of the project's (`project.yaml › assembly.backend`). The key is absent by default, so the course follows the project; add it only for a course that needs the other backend. `coursekit status CODE` prints the one in force. |
| `client` | Client of the course. |
| `design.hours` | Total hours. `coursekit sync` reports a mismatch with the sum of the unit hours of the approved design. |
| `design.structure` | `sin_modulos` or `con_modulos`. |
| `design.tool` | `slxd` or `local`: where the instructional design of this course is made (see [Local design](02-workflow.md#local-design)). Without it, `slxd`. |
| `design.approach` | `expository` or `decision-based` (see [Decision-based courses](06-content.md#decision-based-courses)). |
| `design.origin` | `new`, or `import` for a course created by `coursekit import` from eXeLearning packages. In an imported course `coursekit verify` only **warns** (it does not fail) when a section falls short of its words, of its interactives or of the media placeholders, and when a unit falls short of or runs over the words of its hours, naming the unit; the content is the client's, so the size is told, not forced. Everything else is checked as usual. |
| `design.intro_section`, `design.summary_section` | Whether every unit opens with an introduction and closes with a summary. |
| `design.audience`, `design.level`, `design.prerequisites` | Free text for the design agent. |
| `design.tone`, `design.notes` | Tone and extra instructions for this course. |
| `design.grading.passing_score`, `attempts` | Grading of this course: the pass mark and the attempts a test has when the design does not set them for its assessment activity. See [Grading of a test](08-assembly.md#grading-of-a-test). |
| `owners.*` | Who leads each stage (`instructional_design`, `writing`, `review`, `media`, `assembly`); shown in the catalog. |
| `rules:`, `directives:`, `media:`, `delivery:` | Overrides for this course only, with the same keys as the `config/` files. For example `delivery › client_review › required` makes the client review mandatory for this course (see above). |
| `theme:` | `roles`, `radius`, `shadow` for the own tokens of this course (`coursekit theme import --course`), role by role over those of `project.yaml › theme`. |

Do not edit by hand: `units` (written by `coursekit sync`), `approvals` (written only by `coursekit approve`), `deliveries`, `history`, `client_review` and `hold`. The `slxd` block (`matrix_id`, `folder_id`, `theme_id`, `organization_id`) is filled in by the agents as they work; `theme_id` is also written by `coursekit theme import --course`.

Fields written by commands, which you can read but should not edit:

| Key | Written by | Content |
|---|---|---|
| `status` | the commands of each phase | Course status. `client_review` and `on_hold` are set by `coursekit client` and `coursekit hold` |
| `client_review` | `coursekit client` | List of rounds of review by the client. Each one has `round`, `sent_at`, `sent_by`, `to`, `links` (the review links sent), `outcome` (empty while open, then `changes`, `approved` or `skipped`), `closed_at`, `by` (who approved on behalf of the client) and `note`. Not to be confused with the setting `delivery › client_review` above |
| `slxd.theme_id` | `coursekit theme import --course` | Id of the platform theme the course's own tokens were derived from. The assembly links the theme to the contents with it |
| `hold` | `coursekit hold` | Only while the course is `on_hold`: `previous` (status before the pause), `reason`, `by` and `at`. `coursekit resume` removes it |
| `units[].links.preview` | `coursekit assemble link --preview` | Live preview of the unit, without comments |
| `units[].links.review` | `coursekit assemble link --review` | Review link of the unit, where the client comments |

The links are per unit because each unit is its own content in creator. There is no course-level `links` block.

One thing to know about `media:` in `course.yaml`: its `voice` key is where `coursekit voice set` stores the voice chosen for the course. The same key in `project.yaml › media` is the voice of the project (`coursekit voice set <provider>`), which every course without its own inherits; neither is the list of providers of `media.yaml › voice`. See [Media](07-media.md).

## Theme tokens and cache folders

The design tokens of the theme are data derived from the platform, not configuration. They are versioned with the project.

| Path | Written by | Content |
|---|---|---|
| `theme/tokens.json` | `coursekit theme import FILE` | Tokens of the project theme: `color`, `font`, `radius`, `space`, `shadow`, and `origin` |
| `theme/tokens.css` | `coursekit theme import`, `coursekit theme tokens` | The same tokens as CSS custom properties, plus base classes for simulations |
| `courses/<CODE>/theme/tokens.json`, `tokens.css` | `coursekit theme import FILE --course CODE` | The own tokens of a course. A course uses them when they exist; otherwise it uses the project's |
| `.cache/theme/get_theme.json` | the design agent | Saved result of the platform tool `get_theme`, the input of the import with the creator backend. `.cache/` is git-ignored |
| `theme/maqueta.css`, `courses/<CODE>/theme/maqueta.css` | the team | The stylesheet of the html backend, the input of the import with that backend (see [Files of the html backend](#files-of-the-html-backend)). Written by hand, unlike the tokens |

`origin` in `tokens.json` records where the tokens come from:

| Key | Content |
|---|---|
| `source` | `creator` when derived from the theme of the platform; `css` when derived from the stylesheet of the html backend. A file with neither counts as written by hand: `coursekit doctor` and `coursekit media` treat it as not derived |
| `theme_id`, `name`, `version` | Id, name and version of the platform theme (`creator` only) |
| `file`, `sha256` | The name of the stylesheet and the first 12 characters of the hash of its content (`css` only). `coursekit theme show` prints them as the fingerprint |
| `imported_at` | Date and time of the import |
| `derived` | Tokens that the platform does not have and coursekit derived from its colours (`text-muted`, `surface`, `surface-highlight`, `border`, `accent-ink`, `correct-ink`, `wrong-ink`) (`creator` only) |
| `defaults` | Groups that are package defaults, because the platform has none (`radius`, `space`, `shadow`) (`creator` only) |
| `notes` | Notes of the import, for example that the theme has a dark mode and the tokens are the light mode, or (`css`) a colour variable that is not a plain value |

Do not edit these files: to change a colour or a font, change the theme in the platform (or, with the html backend, `theme/maqueta.css`) and import it again. See [Theme tokens](07-media.md#theme-tokens) for the flow and `coursekit theme` in [03-commands.md](03-commands.md#coursekit-theme).

## Files of the html backend

With the html backend (`project.yaml › assembly.backend: html`, or `assembly.backend: html` in one `course.yaml`) `coursekit assemble build` builds each unit as a SCORM package. These are the files of the project that shape it, and what it generates:

| Path | Versioned | What it is |
|---|---|---|
| `theme/maqueta.css` | yes | The stylesheet of the project ("maqueta" is the Spanish word for layout). It restyles the package and, through the CSS variables it declares (`--color-accent`, `--font-family`, `--radius`…), is the theme: `coursekit theme import theme/maqueta.css` derives the tokens from it. The variables you can change are the `:root` of the base layout of the package, listed in [Theme tokens](07-media.md#theme-tokens). |
| `courses/<CODE>/theme/maqueta.css` | yes | The same for one course: it is added after the project's, only in the packages of that course. `coursekit theme import courses/<CODE>/theme/maqueta.css --course CODE` derives that course's own tokens. |
| `components/*.css` | yes | Extra styles, added to the package after the stylesheets above, in alphabetical order. |
| `components/*.js` | yes | Extra behaviour, bundled with esbuild into the player (`assets/player.js`) of every package, before the code of the player. |
| `components/skins/<name>.yaml` and `.js` | yes | A skin of the simulations of the project: its declaration and how it is drawn (see [Skins of the project](06-content.md#skins-of-the-project)). |
| `courses/<CODE>/assembly/html/unit-NN/` | no (`.gitignore`) | The package of a unit, rebuilt by `coursekit assemble build` and openable from the disk. |
| `courses/<CODE>/delivery/<name>.zip` | no (`.gitignore`) | The zip of a unit, written by `coursekit assemble build --version X.Y`. |

The styles of a package (`assets/styles.css`) are put together in this order, so each layer wins over the previous ones: the base layout of the package; the `tokens.css` that applies to the course (if the course has tokens); `theme/maqueta.css`; `courses/<CODE>/theme/maqueta.css`; `components/*.css`.

`coursekit theme import` derives the tokens from the one file you give it, over the base layout of the package, not over the other layers. Edit `maqueta.css`, import it again, and the tokens (and the media guard) follow; the package already uses the stylesheet itself without importing it. See [`coursekit theme`](03-commands.md#coursekit-theme) and, for what the build does, [`coursekit assemble`](03-commands.md#coursekit-assemble) and [08-assembly.md](08-assembly.md).

The builder that bundles the player (`@studiolxd/scorm` and `esbuild`) is not in the project: it lives in the [per-machine store](#the-per-machine-store).

## The per-machine store

Some things are installed once per machine, not per project, so that ten projects do not download the same dependencies ten times. They live in the store: a folder outside every project that coursekit creates when it first needs it.

Where it is, in order of precedence:

| Where | Path |
|---|---|
| `COURSEKIT_HOME` is set | That folder. |
| macOS | `~/Library/Application Support/coursekit` |
| Linux | `$XDG_DATA_HOME/coursekit`, or `~/.local/share/coursekit` when `XDG_DATA_HOME` is not set |
| Windows | `%LOCALAPPDATA%\coursekit` |

What it holds:

| Path (inside the store) | Written by | Content |
|---|---|---|
| `workspaces/<name>-<hash>/` | `coursekit setup --media` (Remotion); `coursekit setup` and `coursekit assemble build` (html builder); `coursekit assemble check` (html checker) | A Node workspace installed once with `npm install`: the Remotion one (`workspaces/remotion-<hash>/`), the builder of the html backend (`workspaces/html-builder-<hash>/`, with `@studiolxd/scorm` and `esbuild`) and its checker (`workspaces/html-checker-<hash>/`, with `playwright-core` and `axe-core`; it uses the installed browser and downloads none). `<hash>` is computed from its `package.json` and `package-lock.json`: projects with the same dependencies share the folder, and a project that edits its `package.json` gets another one. The html builder takes its `package.json` from coursekit, so every project of the same version shares it. |
| `capture/<project>-<hash>/` | `coursekit capture login`, `allow` and `redact` | The browser profiles of a project (`profiles/<name>/`, with the logged-in session, and `profiles/<name>.json`, when and by whom) its permissions to capture (`grants/<CODE>.json`) and the originals of the recordings `redact` covered (`raw/<CODE>/`, until approved or `raw › keep_days`). Readable only by its owner; `coursekit capture logout` deletes a profile. |
| `installed.json` | `coursekit setup`, `coursekit assemble build` | The record of what coursekit installed outside the projects, so that `coursekit uninstall` can take it away. |

`installed.json` is a JSON file with one list per kind of thing:

| Key | Holds |
|---|---|
| `uv_tools` | Names of the `uv` tools `setup` installed (`piper-tts`, `stable-ts`). |
| `files` | Paths of the voice files `setup` downloaded (`.onnx` and `.onnx.json`). |
| `shell_lines` | The lines `setup` added to `~/.zshrc` or `~/.bashrc` (file and variable name): the certificate variables for a TLS-inspecting proxy, preceded by the comment `# coursekit (TLS-inspecting proxy)`. |
| `windows_env` | Names of the user variables `setup` defined on Windows. |
| `system` | Packages `setup` installed with Homebrew or winget (`manager` and `packages`). `coursekit uninstall` never removes them: it lists them. |
| `workspaces` | Names of the folders of `workspaces/` that coursekit installed (`remotion-<hash>`, `html-builder-<hash>`), whether `setup` or the first `coursekit assemble build` did it. |

Do not edit it by hand. It is only a record: if it is lost, the shell-file lines, the `uv` tools of coursekit and the folders of `workspaces/` are still recognised by `coursekit uninstall`, but the voice files, the Windows variables and the system packages are not.

### What is per machine and what is per project

| Per machine (outside the project) | Per project |
|---|---|
| The store: `workspaces/` and `installed.json`. | `tools/remotion/`: the sources of the Remotion workspace (`package.json`, compositions), versioned with the project. |
| The `uv` tools (`piper-tts`, `stable-ts`), in the folders of `uv`. | `tools/remotion/node_modules`: a link to `workspaces/remotion-<hash>/node_modules` in the store (a symbolic link; a junction on Windows). It is not versioned. |
| The Piper voice files, in `~/.local/share/piper` (`%LOCALAPPDATA%\piper` on Windows). | `.env`: `PIPER_VOICE` points at the voice file. |
| The lines in the shell files and the user variables of Windows. | `project.yaml › network`: which CA certificate to use. |
| The system packages (`ffmpeg`, `node`, `vhs`, `asciinema`). | |
| `workspaces/html-builder-<hash>/`: the builder of the html backend (`@studiolxd/scorm`, `esbuild`). | Nothing: the project keeps no copy or link; `coursekit assemble build` uses the one in the store. |
| `workspaces/html-checker-<hash>/`: the checker of the html backend (`playwright-core`, `axe-core`). | Nothing: `coursekit assemble check` prepares it again the next time. |

The `.gitignore` that `coursekit init` writes ignores `node_modules/` (`coursekit init --update` refreshes the `.gitignore` unless you edited it by hand), so the link is never committed. If the link cannot be made, or `tools/remotion/` already has a real `node_modules` folder, that folder is used as it is.

`coursekit doctor` shows the path and size of the store and whether the Remotion dependencies are reachable; `coursekit uninstall` takes the store apart. See [`coursekit setup`](03-commands.md#coursekit-setup), [`coursekit doctor`](03-commands.md#coursekit-doctor) and [`coursekit uninstall`](03-commands.md#coursekit-uninstall).

## Worked examples

### Change the passing score

For new courses, in `config/rules.yaml`:

```yaml
defaults:
  grading:
    passing_score: 70
```

```bash
coursekit rules --changed
# defaults.grading.passing_score  70  (config)
```

Courses that already exist keep the value they were created with. To change `PWD`, edit `courses/PWD/course.yaml`:

```yaml
design:
  grading:
    passing_score: 70
```

and reassemble so that the quizzes in creator get the new value.

### Change the SCORM standard

In `config/delivery.yaml`:

```yaml
export:
  standard: scorm_2004
```

```bash
coursekit config delivery --changed
# export.standard  scorm_2004  (config)
coursekit delivery name PWD --unit 1 --version 2
# PWD-U01-v2-scorm2004.zip
```

For a single course, put the same two lines in a `delivery:` section of `courses/PWD/course.yaml`.

### Change words per page

In `config/rules.yaml`:

```yaml
words_per_page: 450
```

The minimums are stored in each course, so refresh them:

```bash
coursekit agents              # skills show the new number
coursekit sync PWD --check    # preview
coursekit sync PWD            # write the new minimums into course.yaml
```

### Require the client's review

For every course of the project, in `config/delivery.yaml`:

```yaml
client_review:
  required: true
```

```bash
coursekit config delivery --changed
# client_review.required  true  (config)
coursekit delivery check PWD
# PWD needs the client's review before it is delivered (delivery.yaml › client_review.required): `coursekit client PWD send`
```

For a single course, use the `delivery:` section of its `course.yaml` (see above). `coursekit config delivery --course PWD` shows the value in force with its origin.

### Make one course stricter

In `courses/PWD/course.yaml`:

```yaml
rules:
  content:
    questions_per_objective: 8
```

```bash
coursekit rules PWD --changed
# content.questions_per_objective  8  (course)
```

Next: [Agents](05-agents.md)
