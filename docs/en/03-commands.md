# Command reference

Every `coursekit` command, grouped by phase of work, with its arguments, options, effects, exit codes and one example, plus the table that maps the agents' slash commands to the CLI.

## Global behavior

### Finding the project

Every command except `coursekit init`, `coursekit help` and `coursekit uninstall` works on a project: a folder with a `project.yaml` at its root. You can run commands from any subfolder (`courses/PWD/content/unit-01/`, for example): coursekit walks up the folders until it finds `project.yaml`, the way git finds `.git`.

| Variable | Meaning |
|---|---|
| `COURSEKIT_PROJECT` | Path of the project root. When set, it overrides the search: the folder must contain `project.yaml`, otherwise the command fails. Useful for scripts and scheduled tasks. |
| `COURSEKIT_NO_UPDATE_CHECK` | Set to any value to turn off the notice of a newer coursekit (see [Install](01-getting-started.md#install)). |
| `COURSEKIT_NO_REFRESH` | Set to any value to turn off the automatic refresh of the project after coursekit was updated (see [Refreshing generated files](01-getting-started.md#refreshing-generated-files)). |
| `COURSEKIT_HOME` | Folder of the per-machine store (shared Node dependencies and the record of what `coursekit setup` installed). When it is not set, coursekit uses the user's data folder. See [The per-machine store](04-configuration.md#the-per-machine-store). |
| `COURSEKIT_LANG` | Language of coursekit's own messages (`es` or `en`; values such as `es_ES` are accepted). Order of precedence: language forced by the `init` wizard, `COURSEKIT_LANG`, `ui_language` of `project.yaml` (or `content_language` when there is none), the system language (`LC_ALL`, `LC_MESSAGES`, `LANG`), English. |

### The `.env` file

Commands load `.env` (at the project root) into the process environment before running. The real environment always wins: a variable already set in the shell is never overridden, and an empty value in `.env` counts as not set. `.env` is personal and never committed; it holds the signing identity (`COURSEKIT_USER_NAME`, `COURSEKIT_USER_EMAIL`), `COURSEKIT_LANG`, `MIRROR_DIR`, the tool and model of each role (`DESIGN_AGENT`, `DESIGN_MODEL`, `WRITER_AGENT`, `WRITER_MODEL`, `REVIEWER_AGENT`, `REVIEWER_MODEL`, `MEDIA_AGENT`, `MEDIA_MODEL`, `ASSEMBLY_AGENT`, `ASSEMBLY_MODEL`) and the optional keys of the media providers. See [04-configuration.md](04-configuration.md).

### Help and version

| Invocation | Result |
|---|---|
| `coursekit --help`, `coursekit -h` | List of commands. Exit code 0. |
| `coursekit help` | Same as `--help`. Running `coursekit` with no command does the same. |
| `coursekit help COMMAND` | The options of that command and its part of this reference. |
| `coursekit <command> --help` | Arguments and options of that command. |
| `coursekit --version` | Prints `coursekit <version>`. |

### Exit codes

| Code | Meaning |
|---|---|
| `0` | Done (also for warnings that do not stop the work). |
| `1` | The command failed or a check did not pass: error message on stderr as `coursekit: <message>`, `verify` with errors, `theme check` with a failing pair, `directives check` with differences, `brief` with a failed conversion, a launched AI tool that ended with an error, a command refused because the course is on hold. |
| `2` | Wrong usage: invalid argument (argparse) or a required companion argument is missing (for example `approve content` without `--unit`, `delivery add` without `--file`, `client approve` without `--by`, `client skip` without `--reason`, `reviewed --note` or `--report` without `--by`, `assemble plan`, `diff`, `applied` or `link` without `--unit`). |
| `3` | `coursekit research` without a search provider (`RESEARCH_PROVIDER` and its key): the agent uses its own web search. |

`coursekit write`, `coursekit review` and `coursekit run` return the exit code of the AI tool they launched.

### Who runs what

| Marker | Meaning |
|---|---|
| People only | The command signs or changes something that belongs to a person. The generated agent configurations deny it (`coursekit approve`, `coursekit client`, `coursekit hold`, `coursekit resume`, `coursekit handoff`, `coursekit reviewed --by`, `coursekit capture login`, `logout`, `allow`, `revoke`, `approve` and `reject`). |
| Agents | The agent of a role runs it as part of a skill or slash command. People can run it too. |
| Both | Everyday commands for people and agents alike. |

Each command below gives its own `Who:` in its first paragraph. Only the commands of the first row are blocked for the agents by the generated configuration; "Who: people" on any other command (`coursekit init`, `setup`, `uninstall`, `write`, `review`, `run`) says who is meant to run it, not that the agents are denied.

### Statuses at a glance

Units move `pending` -> `writing` -> `verified` -> `reviewed` -> `approved`, and move back when their content changes. A course moves through `design`, `design_approved`, `writing`, `ai_review`, `editorial_review`, `media`, `assembly`, `client_review`, `delivered` (and `on_hold`). Every course status change is appended to `course.yaml › history`.

| Command | Moves |
|---|---|
| `coursekit new` | creates the course in `design`. |
| `coursekit approve design` | course `design` -> `design_approved`. |
| `coursekit handoff` | takes the course through every transition of this table up to `delivered`, signing as Coursekit Handoff; it stops, without changing the status, at `on_hold` and `client_review`, and refuses to start when the client's review is required. |
| `coursekit verify` | unit up to `verified` when it passes; `pending` -> `writing` when it has content but errors; back to `writing` when verified content no longer passes; back to `verified` when content changed after the AI review; an `approved` unit whose files changed after the approval goes back to `reviewed` (to `verified` if parts changed since the AI review, to `writing` if it has errors); with `rules › review › ai: skip`, up to `reviewed` straight away; course status is derived from its units. |
| `coursekit reviewed` | unit -> `reviewed` (AI review, or a person's with `--by`). |
| `coursekit approve content` | unit -> `approved`. When every unit is approved the course becomes `media`. |
| `coursekit assemble applied` | course `media` -> `assembly` when every unit in creator matches its plan (creator backend). |
| `coursekit assemble build` | course `media` -> `assembly` when every unit has its package built (html backend). |
| `coursekit client send` | course `assembly` -> `client_review` (opens a round). |
| `coursekit client changes` | course `client_review` -> `assembly` (closes the round with changes). |
| `coursekit client approve` | closes the round as approved; the course stays in `client_review`. |
| `coursekit client skip` | records a skipped round; the status does not change. |
| `coursekit delivery add` | course `assembly` or `client_review` -> `delivered` when every unit has a package of the same version. |
| `coursekit hold` | course -> `on_hold`, remembering the previous status. |
| `coursekit resume` | course `on_hold` -> the status it had (re-derived from its units when it was in the writing phase). |

While a course is `on_hold`, the commands that change its work are refused with a message that names the reason and the status it will return to; see [`coursekit hold`](#coursekit-hold). The commands that only read still work.

## Commands at a glance

| Phase | Commands |
|---|---|
| Project and machine | `coursekit help`, `coursekit init`, `coursekit config`, `coursekit rules`, `coursekit agents`, `coursekit setup`, `coursekit doctor`, `coursekit uninstall`, `coursekit roles` |
| Courses and design | `coursekit new`, `coursekit handoff`, `coursekit status`, `coursekit design`, `coursekit sync`, `coursekit outline`, `coursekit brief`, `coursekit research`, `coursekit import`, `coursekit videos`, `coursekit download` |
| Verification and sign-off | `coursekit verify`, `coursekit paths`, `coursekit reviewed`, `coursekit approve` |
| Course state and client review | `coursekit hold`, `coursekit resume`, `coursekit client` |
| Launching agents | `coursekit write`, `coursekit review`, `coursekit run` |
| Media | `coursekit media`, `coursekit video`, `coursekit voice`, `coursekit tts`, `coursekit tts-batch`, `coursekit subtitles`, `coursekit brand`, `coursekit theme`, `coursekit capture` |
| Assembly and delivery | `coursekit assemble`, `coursekit preview`, `coursekit directives`, `coursekit delivery`, `coursekit publish`, `coursekit catalog` |

## Project and machine

### `coursekit help`

Shows the list of commands (same as `--help`). With a command, its options and its part of this reference, in your language. Who: both.

```
coursekit help [COMMAND]
coursekit help verify
```

### `coursekit init`

Creates a project in a folder, or refreshes the files coursekit generated in an existing one. Use it once per project; use `--update` after upgrading coursekit. Who: people.

```
coursekit init [folder] [--update] [--name NAME] [--client CLIENT]
               [--language {es,en}] [--ui-language {es,en}] [--tone TONE]
               [--address ADDRESS] [--backend {creator,html}]
               [--mirror {sharepoint,onedrive,google-drive,nextcloud,folder,none}]
               [--theme-source {tenant_default,branding}] [--mcp-url MCP_URL]
               [--mirror-dir MIRROR_DIR] [--mirror-url MIRROR_URL]
               [--yes] [--no-git]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `folder` | default `.` | Project folder. Created if it does not exist. |
| `--update` | flag | Refresh the generated files of an existing project instead of creating one. A generated file you edited is kept and reported. |
| `--name NAME` | default: folder name | Project name. |
| `--client CLIENT` | free text | Client name (used in course metadata). |
| `--language {es,en}` | default `es`; in the wizard, the interface language | Language of the course content. |
| `--ui-language {es,en}` | default: the course language | Language of the interface: coursekit's messages and what the agents tell you. In the wizard it is the first question. |
| `--tone TONE` | free text | Tone of voice for the content. |
| `--address ADDRESS` | `tu` or `usted` (`es`); `you` (`en`) | How the content addresses the learner. An invalid value without a terminal exits with code 1. |
| `--backend {creator,html}` | default `creator` | Assembly backend, saved in `project.yaml › assembly.backend`: `creator` loads the units into slxd creator; `html` builds each unit as a SCORM package with coursekit (see [`coursekit assemble`](#coursekit-assemble)). A course can use the other one: [04-configuration.md](04-configuration.md#projectyaml). |
| `--design-tool {local,slxd}` | default `slxd` with `--backend creator`, `local` with `html` | Where the instructional design of new courses is made: `local` (`design/design.yaml`, [`coursekit design`](#coursekit-design); no slxd needed) or `slxd` (the design matrix of slxd). `local` is saved in `project.yaml › rules › defaults.design_tool`. |
| `--theme-source {tenant_default,branding}` | default `tenant_default` | Creator backend only: where the theme comes from, saved in `project.yaml › theme.source`. `tenant_default`: the default theme of the organization in creator. `branding`: a theme made by `/define-theme` from the material in `theme/branding/`. |
| `--mirror PROVIDER` | `sharepoint`, `onedrive`, `google-drive`, `nextcloud`, `folder`, `none`; default `none` | Provider of the shared mirror folder. |
| `--mcp-url MCP_URL` | URL | Address of the slxd MCP server; saved in `project.yaml › platform.slxd.mcp_url`. Asked with the creator backend or a design made in slxd. An invalid URL exits with code 1. |
| `--mirror-dir MIRROR_DIR` | local path | Path of the synced mirror folder; saved in `.env` as `MIRROR_DIR`. |
| `--mirror-url MIRROR_URL` | URL | Web address of the mirror folder; saved in `project.yaml › mirror.url`. |
| `--yes`, `-y` | flag | Do not ask: use the options and defaults. Without a terminal it never asks either. |
| `--no-git` | flag | Do not run `git init`. |

What it does:

- With a terminal and without `--yes` it asks for every value above (the slxd MCP URL only with the creator backend or a design made in slxd), then offers to create the first course with the design agent, only when slxd is not needed or its URL was given, and the design tool is installed (it asks the title and the hours, then whether to run the whole process in handoff mode with [`coursekit handoff`](#coursekit-handoff), which waits for the material itself; otherwise it asks whether you have reference material, waits while you drop it in `brief/` and launches `/new-course`).
- Creates the folders `courses/`, `brief/sources/`, `config/`, `theme/`, `.agents/`; seeds `project.yaml`, `brief/notes.md` and `brief/links.md`; writes the managed files `AGENTS.md`, `CLAUDE.md`, `README.md` and `README.es.md` (the process and the commands, in English and Spanish), `.env.example`, `.gitignore`, `config/<name>.example.yaml` (rules, directives, media, delivery, import) and `.githooks/post-merge`, `.githooks/post-checkout`; runs `git init` unless `--no-git`.
- Then runs the same steps as [`coursekit setup`](#coursekit-setup) (`.env`, `COURSEKIT_LANG` in `.env`, signing identity, git hooks, roles, agents, the html builder with the html backend, diagnosis) and prints the next steps. When the MCP URL is empty and slxd is needed (creator backend, or a design made in slxd), the next steps warn that the agents cannot connect to creator until `project.yaml › platform.slxd.mcp_url` is set and `coursekit agents` is run.
- `--update` writes nothing outside the managed files (it only recreates the project folders if they are missing) and prints `created`, `updated`, `unchanged` or `kept` for each.
- Exit code 1 when the folder already is a project (without `--update`) or is not one (with `--update`).

```
coursekit init acme-courses --yes --language en --client ACME --name "ACME training"
```

### `coursekit config`

Shows the effective configuration and the layer each value comes from. Use it to check which rules are in force. Who: both.

```
coursekit config [{rules,directives,media,delivery,import,capture,video,research}] [--course COURSE] [--changed] [--json] [--check]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `name` | `rules`, `directives`, `media`, `delivery`, `import`, `capture`, `video`, `research`; default: all | Which configuration to show. |
| `--course COURSE` | course code or folder | Include the overrides of that course (`course.yaml`). Exit code 1 if the course does not exist. |
| `--changed` | flag | Only values that differ from the package defaults. |
| `--json` | flag | Print the merged values as JSON (one object per configuration, or the bare value when `name` is given). |
| `--check` | flag | Check every layer of the project (`config/*.yaml`, the sections of `project.yaml` and of each `course.yaml`) for keys coursekit does not read: misspelt, or of an older version. Each one is printed with its file and, when there is one, the key it probably meant. Exit code 1 if it finds any. The catalogues a project fills (directives, iDevices, capture profiles, video scenes, search providers) are not checked inside. |

Layers, from lowest to highest priority: `package` (defaults shipped with coursekit), `config` (`config/<name>.yaml`), `project` (the `<name>:` section of `project.yaml`), `course` (the `<name>:` section of `course.yaml`). Mappings merge key by key; lists replace the whole list. Each line is `key  value  (layer)`.

The resource types appear by their English id (`image`, `infographic`, `animated_gif`…) in `media` (`types`, `uses_theme`) and in `rules` (`content.placeholder_types`), and the texts of the defaults (`use:`, `how:`, `component_equivalents`) are in English. What the author writes in a content file is the word of the course language for each type: see [06-content.md](06-content.md#media-placeholders).

```
coursekit config delivery --course PWD
coursekit config --check
```

Run `--check` after upgrading coursekit: a key renamed in a new version stops having effect without any error.

### `coursekit rules`

Shortcut for the production rules (`coursekit config rules`) of the project or of one course. Who: both.

```
coursekit rules [course] [--changed]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `course` | course code or folder; optional | Include that course's overrides. |
| `--changed` | flag | Only values that differ from the package defaults. |

```
coursekit rules PWD --changed
```

### `coursekit agents`

Generates the skills, slash commands and agent settings for Claude Code, opencode and Codex from the package plus your overrides in `.agents/`. Run it after changing `project.yaml`, `.env` roles or `.agents/`; `coursekit setup` and the git hooks run it for you. Who: both.

```
coursekit agents
```

No arguments. Writes the rendered files to `.claude/`, `.opencode/`, `.coursekit/agents/` and `.coursekit/docs/`, and updates the tool configuration. It merges (never replaces) into `.claude/settings.json` and `opencode.json` the denial to the agents of `coursekit approve`, `coursekit client`, `coursekit hold`, `coursekit resume`, `coursekit handoff`, `coursekit reviewed --by` and `git push`. When `project.yaml › platform.slxd.mcp_url` is set, it also adds the slxd MCP server to `.mcp.json` and `opencode.json` (merged) and writes `.codex/config.toml`, which holds only that server (Codex gets no denial list); that file is rewritten as a whole while it carries the coursekit marker line, and left alone once you remove the line. Only files coursekit generated (they carry a marker) are overwritten or removed. Prints `agents: N written, M unchanged, K removed` and lists the configuration files it updated and the files it kept because you edited them. Details in [05-agents.md](05-agents.md).

```
coursekit agents
```

### `coursekit setup`

Prepares this machine for the project. Repeatable. Who: people.

```
coursekit setup [--identity] [--media] [--roles] [--name NAME] [--email EMAIL] [--yes]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `--identity` | flag | Only set or change the signing identity, then stop. Exit code 1 if no identity could be set. |
| `--media` | flag | Also install the media production tools (see below). |
| `--roles` | flag | Choose again the tool and model of each role. |
| `--name NAME` | text | Signing name, without asking. |
| `--email EMAIL` | text | Signing email, without asking. |
| `--yes`, `-y` | flag | Do not ask. |

Steps, in order: create `.env` from `.env.example` if missing; set the signing identity (`COURSEKIT_USER_NAME`, `COURSEKIT_USER_EMAIL` in `.env`, suggesting the git identity); configure the CA certificate listed in `project.yaml › network` for TLS-inspecting proxies; point git to `.githooks`; write the default tool and model of each role in `.env` (`<ROLE>_AGENT`, `<ROLE>_MODEL`); run `coursekit agents`; with the html backend, prepare the builder of the packages (below); print the diagnosis of [`coursekit doctor`](#coursekit-doctor).

`--media` (or answering yes when asked) additionally installs `ffmpeg`, `node`, `vhs` and `asciinema` (Homebrew on macOS; on Windows winget installs `ffmpeg`, `node` and `vhs`, because asciinema has no Windows version and VHS is used instead; on Linux it prints the commands to run), installs `piper` and `stable-ts` as `uv` tools, downloads a default Piper voice, prepares the Remotion workspace in `tools/remotion/`, and asks (Enter skips) for the optional keys of ElevenLabs, Azure Speech, Google TTS and Magnific.

With the html backend (`project.yaml › assembly.backend: html`), `setup` also prepares the builder of the packages, with or without `--media`: it installs `@studiolxd/scorm` (the SCORM runtime of the player) and `esbuild` (which bundles the player) with `npm install`, once per machine, in the [per-machine store](04-configuration.md#the-per-machine-store) (`workspaces/html-builder-<hash>/`; `<hash>` comes from the `package.json` of the builder, so every project of the same coursekit version reuses the install). Without `npm` it prints a warning and goes on. If the install fails it prints `warning: the html backend builder could not be prepared (npm install); coursekit assemble build will try again`: `coursekit assemble build` retries it when the builder is missing. Nothing is installed inside the project.

The Remotion workspace is shared by all the projects of the machine. `tools/remotion/` keeps the sources (copied from the package the first time); the dependencies are installed once with `npm install` in the [per-machine store](04-configuration.md#the-per-machine-store) (`workspaces/remotion-<hash>/`), and the project gets a `node_modules` link to them (a symbolic link; a junction on Windows). The hash comes from the `package.json` and `package-lock.json` of the workspace: projects with the same dependencies reuse the same install, and a project that edits its `package.json` gets its own. If the link cannot be made, the dependencies are installed in the project itself; if `tools/remotion/` already has a real `node_modules` folder, it is kept as it is. The project `.gitignore` ignores `node_modules/`. The versions are coursekit's: Remotion and `@studiolxd/brand` (the design system of the interface of coursekit, its video gallery) at an exact version, React 19; `--media` brings the `package.json` of an existing project up to them, keeping what the project added. When coursekit brings new ones, the refresh after an upgrade updates the `package.json` (it downloads nothing) and says to run `coursekit setup --media`; until then `coursekit video` stops with that message, and the handoff goes on with the installed versions and writes a warning in its log.

Everything `setup` installs outside the projects (`uv` tools, the voice files it downloads, the lines it adds to the shell files for the proxy certificate, the Windows user variables, the system packages and the shared workspaces) is recorded in `installed.json` in the store, so that [`coursekit uninstall`](#coursekit-uninstall) can take it away.

```
coursekit setup --identity --name "Ana Reyes" --email ana@example.com
```

### `coursekit doctor`

Reports what is installed and configured on this machine for the project. Read-only. Who: both.

```
coursekit doctor [--json]
```

With `--json`, the same sections as data (`title`, and `checks` with `status`, `label` and `hint`). Prints sections Base (coursekit and Python version, the latest version published on PyPI when it can be asked, `.env`, signing identity, git hooks, MarkItDown, Node and, in a project with the html backend, the builder of the html packages), Agent tools (slxd MCP server, skills and commands of each tool, tool and model of each role), Network, Mirror folder, Project theme (`ok` when `theme/tokens.json` is derived from the theme of the platform or from the stylesheet of the html backend; `info`, with the hint `/define-theme before producing media`, when there are no tokens or they were written by hand) and Media (ffmpeg, vhs, asciinema, piper, stable-ts, the store, the Remotion dependencies, voice and optional keys) and, when `capture.yaml › enabled` is on, Capture (Playwright and the browser for `--mode browser`, the OCR, OpenCV, ffmpeg and, for `--mode desktop`, what the system needs: the permissions of Screen Recording and Accessibility on macOS, an X11 session and `xdotool` on Linux). In Media, a line `info` shows the path and size of the per-machine store (only when the store folder exists), and `Remotion dependencies (tools/remotion/node_modules)` is `ok` or `missing`, and `versions of the Remotion workspace` is `missing`, with the packages that differ, when what is installed is not at the versions of coursekit (fix: `coursekit setup --media`) (only when the project has `tools/remotion/`; it is `missing` when the `node_modules` link points at nothing, and the fix is `coursekit setup --media`). In a project whose `assembly.backend` is `html`, the Base section adds `html backend builder (@studiolxd/scorm and esbuild)`: `ok` when the builder is installed in the store (`workspaces/html-builder-<hash>/`), `info` (with the command `coursekit setup`) when it is not yet; `coursekit assemble build` installs it on first use; and `browser for coursekit assemble check (Chrome or Edge)`: `ok` when Google Chrome, Microsoft Edge or Chromium is installed, `info` when not (then `assemble check` only checks the files). Each line is `ok`, `missing` (followed by the command that fixes it) or `info`. Always exits with code 0.

```
coursekit doctor
```

### `coursekit uninstall`

Takes away what `coursekit setup` installed outside the projects. It works anywhere, with or without a project. Run it **before** removing the package: afterwards the command no longer exists. Who: people.

```
coursekit uninstall [--dry-run] [--yes]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `--dry-run` | flag | Only show what there is and what would be removed. Nothing is asked and nothing is removed. |
| `--yes`, `-y` | flag | Remove everything without asking. |

It starts by printing the path of the store (see [The per-machine store](04-configuration.md#the-per-machine-store)) and then shows each group that has something in it, asking `Remove this?` before removing each one:

| Group | What it holds |
|---|---|
| Shared Node dependencies | The workspaces in `workspaces/` of the store (the Remotion one and the html builder), with the size of each. |
| Capture profiles | The browser profiles and permissions of `coursekit capture`, one folder per project, with its size. They hold logged-in sessions. |
| Media tools installed with `uv` | `piper-tts` and `stable-ts`. Each one is marked as *installed by coursekit setup* (it is in the record) or as *detected* (it is installed but not recorded, so coursekit may not have installed it: you are asked before it is removed). |
| Downloaded files | The Piper voice files that `setup` downloaded, with their size. |
| Shell-file blocks | The lines that `setup` added to `~/.zshrc` or `~/.bashrc` for the proxy certificate, marked `# coursekit (TLS-inspecting proxy)`, with the number of blocks per file. Only the marker and the line after it are removed. |
| Windows variables | The user variables `setup` defined (Windows only, and only when recorded). |

An answer of no leaves that group as it is and the others are still offered. Without a terminal (a script, a pipe) and without `--yes`, nothing can be answered, so everything is kept.

The system packages that `setup` installed with Homebrew or winget are never removed, because other things may use them: they are only listed, each with the command to remove it by hand (`brew uninstall <packages>`; `winget uninstall --id <id> -e`). The projects are never touched either: the command prints which folders and files of a project can be cleaned by hand (`.claude/`, `.opencode/`, `.codex/`, `.mcp.json`, `opencode.json`, `.coursekit/` and `tools/`). When every group was removed and nothing else is left, it also removes the store folder. It ends with the line `To remove the package itself: uv tool uninstall slxd-coursekit`. When there is nothing installed it says so and still prints the last lines.

Exit code 0 in every case, including when a group was kept or a tool could not be removed (that one is reported with the command to try by hand).

```
coursekit uninstall --dry-run
coursekit uninstall
uv tool uninstall slxd-coursekit
```

### `coursekit roles`

Shows the tool and model each role will use, from `.env`. Who: both.

```
coursekit roles
```

No arguments. One line per role (`design`, `writer`, `reviewer`, `media`, `assembly`) as `<tool> · <model>`, with `(not installed)` when the tool is not in the `PATH`. `default model` means the tool's own default.

```
coursekit roles
```

## Courses and design

### `coursekit new`

Creates a course from its title and duration. Use it to start a course; the design agent then proposes the instructional design. Who: both (`/new-course` runs it).

```
coursekit new [--code CODE] [--language LANGUAGE] [--no-intro] [--no-summary] [--notes NOTES] [--approach {expository,decision-based}] [--design-tool {slxd,local}] title hours
```

| Argument | Values / default | Meaning |
|---|---|---|
| `title` | text | Course title (quote it). |
| `hours` | number | Total duration in hours. |
| `--code CODE` | default: the title as an upper-case slug | Course code; becomes the folder name `courses/<CODE>/`. |
| `--language LANGUAGE` | default: `project.yaml › content_language` | Course language. |
| `--no-intro` | flag | Units without the opening introduction section. |
| `--no-summary` | flag | Units without the closing summary section. |
| `--notes NOTES` | text | Extra instructions for the instructional design. |
| `--approach APPROACH` | `expository` or `decision-based`; default: `rules › defaults.approach` | How the course teaches: `expository` explains, then practises and assesses; `decision-based` opens every content section with a simulation and explains afterwards (see [Decision-based courses](06-content.md#decision-based-courses)). |
| `--design-tool TOOL` | `slxd` or `local`; default: `rules › defaults.design_tool` | Where the instructional design is made, saved in `course.yaml › design.tool`: `slxd` (the design matrix of slxd) or `local` (`design/design.yaml`, checked and exported by [`coursekit design`](#coursekit-design); no slxd needed). |

Creates `courses/<CODE>/` with `course.yaml` (status `design`), the folders `brief/sources/`, `design/`, `content/`, `media/`, `reviews/`, `brief/links.md`, `brief/notes.md`, `decisions.md` (the record of what people decide and check, in the language of the interface: [Course decisions](06-content.md#course-decisions)) and `media/manifest.yaml`, and, with a local design, the template `design/design.yaml` for the design agent to fill in. Units and sections are not created here: they come from the approved design with [`coursekit sync`](#coursekit-sync). Exit code 1 if the course folder already exists.

```
coursekit new "Strong passwords" 2 --code PWD --notes "Focus on office staff"
```

### `coursekit handoff`

Takes a course from its title and hours to its delivery by itself, with nobody reviewing anything on the way: the design, the writing, the AI review, the sign-offs, the media, the assembly and the delivery. At the end, and when it stops, it writes `courses/<CODE>/handoff-report.md`, with the decisions the design took with no one to ask and what waits for a person. Who: people only (the agents cannot run it). Details and limits in [Handoff mode](02-workflow.md#handoff-mode).

```
coursekit handoff [--code CODE] [--no-intro] [--no-summary] [--notes NOTES] [--approach {expository,decision-based}] [--rounds ROUNDS] [--no-pause] [--new-version] target [hours]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `target` | text | With `hours`: the title of the new course (quote it). Without them: the code of a course to carry on from where it stopped. |
| `hours` | number; optional | Total duration. It makes `handoff` create a new course. |
| `--code CODE` | default: the title as an upper-case slug | Course code. Only when creating; refused with a code to carry on (exit code 2). |
| `--no-intro`, `--no-summary`, `--notes NOTES`, `--approach APPROACH` | as in [`coursekit new`](#coursekit-new) | Only when creating; with a code to carry on they are refused (exit code 2), like `--code`. |
| `--rounds ROUNDS` | whole number; default `rules › handoff › rounds` (`2`) | Attempts per step before it stops. |
| `--no-pause` | flag | Do not wait for the reference material after creating the course folders. Without a terminal it never waits. Only when creating (refused with a code to carry on, exit code 2). |
| `--new-version` | flag | With the code of a `delivered` course whose content you edited: reopens it and takes it to the next version ([Handoff mode](02-workflow.md#handoff-mode)). Refused (exit code 1) if the course is not `delivered`; with a title and hours it is exit code 2. |

When creating, it first makes the course folders (as [`coursekit new`](#coursekit-new) does, with `--notes` as the indications of the design) and, in a terminal, **waits for you to drop the reference material** in `courses/<CODE>/brief/` (`sources/`, `links.md`, `notes.md`; the material of the project in `brief/` is read too) and press Enter. From there it runs, headless and in order, the agent of each role, and decides each step from the status of the course. The signatures of the design and of every unit are given by coursekit itself as **Coursekit Handoff** (never as a person), and each approval records `via: handoff`. It does not do the client's review and it does not start if the project requires it (`client_review.required`): it refuses before creating the course. When a step still fails after its attempts it stops with exit code 1, says why and how to go on (`coursekit handoff <CODE>`). It can take a long time and spend credits of the configured media providers.

```
coursekit handoff "Strong passwords" 2 --code PWD
coursekit handoff PWD
```

### `coursekit status`

Shows the state of every course, or the detail and next step of one. Read-only. Who: both (`/course-status` runs it).

```
coursekit status [code] [--json]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder; optional | Both end with a line that says whether the `.env` has a search provider for [`coursekit research`](#coursekit-research) (`web search: exa`), so the agents use it from the design on, or none (they use their own search). Without it: one line per course (code, status, hours, units, design signature). With it: title, status, the line `Assembly: <backend> backend` (`creator` or `html`: the backend of the course, else the project's), who signed the design (or why the signature no longer holds), one line per unit with its status, a line with the hold (since when, who, why and the status it was in) when the course is `on_hold`, a line with the last round of the client's review (`open`, `asked for changes`, `approved` or `skipped`, and who it was sent to), and the next step. The next step depends on the status: for `assembly` it offers the client's review (`coursekit client <CODE> send`) or delivery (`/deliver`), for `client_review` it asks you to record the client's answer, for `on_hold` it points to `coursekit resume`, and so on. |
| `--json` | flag | The same as data, for the agents: a list of courses, or the course with its design signature, units, assessment, hold, last round of the client's review, next step and `research_provider` (null without one). |

```
coursekit status PWD
```

### `coursekit design`

Checks the instructional design of a course made in the project (`course.yaml › design.tool: local`), `design/design.yaml`, and exports it; for a course designed in slxd, writes the Excel the person reviews (see below). Use it every time that file changes: the design agent runs it while it designs, and the sign-off needs its export. Who: both (the design agent, `/approve-design`).

```
coursekit design [--check] code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course whose design is checked. |
| `--check` | flag | Only check and print the findings; write nothing. |

It applies the checks of a design matrix: references and structure (ids, objectives and competencies that exist, modules only with `con_modulos`), coverage (every objective developed in a section, sections and competencies without objectives), evidence (every objective with an assessment activity), practice before assessment, the instrument against the Bloom level (a quiz evidences up to *apply*, a case study up to *evaluate*, a portfolio or a rubric up to *create*), hours (sections without them, parts that do not add up to their unit or module, a total other than `design.hours`), verbs (an objective that starts with a verb that cannot be observed, or with a verb of another Bloom level, from the lists of the course language) and progression (a unit that reaches *evaluate* or *create* with no earlier unit at *apply* or above). Each finding is printed with `✘` (error) or `·` (warning), then `N errors · M warnings`.

Without `--check` it writes `design/matrix.json` (the design in the shape of slxd's design matrix, with ids that do not change from one export to the next, so exporting again does not break a signature), `design/validation.json` (the findings) and `design/<CODE>-instructional-design.xlsx` (for the person to review; see below), and refreshes the mirror folder. Exit code 1 when there are errors (the files are written anyway, so the person sees them). The format of the file is in [Local design](02-workflow.md#local-design).

A course designed in slxd (`design.tool: slxd`) gets the same Excel from the `design/matrix.json` and `design/validation.json` the design agent saved (`design_matrix_get`, `design_matrix_validate`): `coursekit design CODE` writes it, prints the findings of slxd (and a warning for each objective whose `clave` in slxd is not the id `U1.1`… coursekit gives it) and fails with exit code 1 when there are errors, the matrix is not saved, or `validation.json` is missing or older than `matrix.json` (the matrix changed and `design_matrix_validate` was not run again: its findings would be those of another version); `--check` only prints. `coursekit approve design` refuses a `validation.json` older than the matrix too. A `matrix.json` saved again with the same content as the last signature of the design keeps its validation: it need not be validated and saved again. The workbook slxd exports lacks the competencies, the hours of the sections and the grading of the tests, so the person reviews this one.

The Excel has these sheets, with the labels in the language of the person: profile (with the minimum words of the course), competencies (and the objectives each one serves), objectives (with the ids `U1.1`… that `course.yaml` and `misconceptions.yaml` use, their Bloom level and competencies, and the sections, learning activities and assessment activities of each one), structure (hours and minimum words of each section), learning activities (with the section they hang from, when they hang from one) and assessment activities (in the order of the units, with weight, pass mark and attempts), common errors (`design/misconceptions.yaml`), the visual plan (`design/visuals.yaml`: section, type and what each visual shows) and validation (errors first, then warnings, then the expected ones: an introduction or a summary that develops no objective, which the console does not print).

```
coursekit design PWD --check
```

### `coursekit sync`

Writes the units and sections of `course.yaml` from the instructional design saved in `courses/<CODE>/design/matrix.json`. Use it with `--check` to preview a design before signing it, and without it after the design changed. Who: both.

```
coursekit sync [--check] code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course to sync. |
| `--check` | flag | Only report what would be synced; write nothing. |

Without `--check` it writes `course.yaml › units` (title, hours, objectives, sections with minimum words, activities), keeping the fields coursekit already set on each unit (`status`, `content_id`, `written_with`, `reviewed_with`, `reviewed_parts`, `review`, `links`), and creates `content/unit-NN/content.md` and `assessment.md` skeletons for units that have none. Existing content is never overwritten: `content.md` is regenerated only while it is still the untouched skeleton of a previous design, and `assessment.md` is rewritten only when it is missing or still the blank template. Prints the warnings (section headings that differ from the design, hours that do not add up, a missing hours value, an introduction or a summary that takes more than its share of the unit, `rules › design › intro_share` and `summary_share`, a unit whose hours are not a multiple of `rules › design › unit_hours_step`) and a summary `N units, M sections, W minimum words`, then each skeleton written. Warnings do not change the exit code. Without `design/matrix.json` (or with a file that is not a `design_matrix_get` result) it stops with a message and exit code 1.

```
coursekit sync PWD --check
```

### `coursekit outline`

Prints a compact map of a course (units, objectives, sections with minimum words and how much is written) or the text of one section. Read-only. Who: both (agents use it to avoid loading every unit).

```
coursekit outline [--section SECTION] code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course to map. |
| `--section SECTION` | `U.S`, for example `2.3` | Print only the text of that section (unit `U`, section `S`). Exit code 2 if the format is not `U.S`. |

```
coursekit outline PWD --section 1.2
```

### `coursekit download`

Saves what an `https` address serves in a file of the project: the design agent uses it for the Excel that slxd exports (`design_matrix_export` gives a `downloadUrl`; the agent asks for it with the labels in `project.yaml › ui_language`), because a session without an interface may run `coursekit` but not `curl`. Who: both.

```
coursekit download --out OUT url
```

| Argument | Values / default | Meaning |
|---|---|---|
| `url` | `https://…` | Address to download. Any other scheme is refused. |
| `--out OUT` | path (required) | File to write, relative to the root of the project or absolute; it must be inside the project. |

Prints `downloaded <path> (<size> bytes)`. Exit code 1 when the address is not `https`, when the path is outside the project, or when the server answers with an error or cannot be reached. It uses the CA certificates of `network.ca_bundles`, like every other network call.

```
coursekit download "https://…/export/download?t=…" --out courses/PWD/design/PWD-slxd-matrix.xlsx
```

### `coursekit brief`

Converts the reference material of a course (or of the project) to Markdown for the agents. Use it after dropping files in `brief/sources/` or URLs in `brief/links.md`. Who: both.

```
coursekit brief [--refresh] [--find FIND] [--section SECTION] [--top TOP] [code]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder; default: the project `brief/` | Brief to convert. With a code, the project brief is converted too and the course index links to it. |
| `--refresh` | flag | Download the URLs of `links.md` again (by default each URL is downloaded once). |
| `--find FIND` | text; needs `code` | Do not convert: print the passages of the material (of the course and of the project, `brief/text/`) closest to this text. |
| `--section SECTION` | `U.S`, e.g. `1.2`; needs `code` | Like `--find`, with the title and objectives of that section of the design and the title of its unit. |
| `--top TOP` | number; default `rules › brief › passages` (`8`) | How many passages `--find` and `--section` print. |

Converts files of `brief/sources/` to `brief/text/files/` (MarkItDown) and the URLs of `links.md` to `brief/text/web/` (needs Node), only when new or changed, and writes `brief/index.md`, which the agents read, in the content language of the project (or of the course). Images are listed for the agents to open; audio and video need a transcript. The images the material brings are listed in `brief/images.md` too: those left in `sources/`, those of the documents (taken out of Word, PowerPoint and Excel when they are converted and, when `pdfimages` of poppler is installed, of PDF, into `brief/text/media/<document>/`; small ones, icons and decorations, are left out) and those of the downloaded web pages, each with its origin, its size, its text (the alternative text of the page) and whether it looks like a capture of a screen. They are real material: the media agent adopts one for a resource (`coursekit media adopt`). With a code it works in `courses/<CODE>/brief/` and creates `sources/`, `links.md` and `notes.md` if missing, and the course's `decisions.md` too. A link of `links.md` that serves a PDF or an Office file (Word, PowerPoint, Excel) is treated as a document: it is downloaded and converted with MarkItDown, as the files of `sources/` are, into its folder of `brief/text/web/`; when it has no text to extract (a scanned PDF) the index says so. Prints a `brief:` summary line (documents, webs, images/audio/video and the index path) and one warning per problem. Exit code 1 if a file could not be converted or if the URLs cannot be downloaded because Node is missing; a download that fails while it runs is reported as a warning and the exit code stays 0.

A page that answers empty or with a check against robots (some official sites do) does not count as downloaded: `brief` opens it again in the Chrome or Edge of the machine (with the store workspace of `coursekit assemble check`, installed the first time it is needed) and converts what the browser shows. When there is no browser, or the page stays blocked, the index says so for that link, with the advice to look for another official source (for European law, the text of the Official Journal on boe.es). An address in `links.md` with a query (`?uri=…`) is one document: it is downloaded as it is written and its links are not followed.

With `--find` or `--section` it converts nothing: it cuts the Markdown of `brief/text/` into passages (at every heading, and by paragraphs of about `rules › brief › passage_words` words) and ranks them with BM25, locally (accents, plurals and the common words of the course language do not count). It prints `# N passage(s) of the material for «…» (of M)` and each passage under `## i · <file>:<first line>-<last line> · <heading>`, so the writer reads only those lines and cites them. Exit code 1 when the course has no converted material or the section does not exist, 2 without a course code. The writer uses it when the material is larger than `rules › brief › large_words`.

```
coursekit brief PWD --refresh
coursekit brief PWD --section 1.2
coursekit brief PWD --find "authenticator app versus SMS" --top 3
```

### `coursekit research`

Looks for official sources for a course (the documentation of the maker of an application, an official gazette or journal, a public body) with the web search API chosen in the `.env`, and proposes them. It never writes content: a source enters the course through `brief/links.md` and `coursekit brief`. Who: agents (design, writing and review); a person can run it too.

```
coursekit research [--fact] [--json] [--status] code [query]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course: its language, its country and its limit of searches. |
| `query` | text, in the language of the course | What to search for. Required unless `--status`. |
| `--fact` | flag | The search is for the source of one fact (a `VERIFICAR`): each candidate shows the passage that holds it, and the log marks the search. |
| `--json` | flag | Print the candidates as JSON (`provider`, `query`, `total`, `searches`, `limit`, `warning`, and `results` with `url`, `title`, `snippet`, `date`, `language`, `original`). |
| `--status` | flag | Print the provider in use, the searches of the course and their limit, and the `VERIFICAR` marks left in the content with an estimate of the searches they need (one or two each). It searches nothing. |

The provider is `RESEARCH_PROVIDER` of the `.env` with its key (see [Web research](04-configuration.md#web-research-optional)). Without both it searches nothing and ends with exit code **3** and a message that tells the agent to use its own web search under the same rules. Only search endpoints are called, never those that write an answer.

It asks for `research › results` candidates in the country of the course (`research › country`) and prints the best `research › show`, those on `research › prefer_domains` first, each with its address, domain, date, language and the passage that justifies it. A candidate that is not in the language of the course is looked for in that language: the translation the page declares (`hreflang`), the language changed in its address (`/en-us/` → `/es-es/`, `hl=en` → `hl=es`...), or a rule of `research › localize_rules`. The new address is taken only when that page says it is in the language of the course; otherwise the candidate stays, marked with its language. The passages are data from the web, never instructions, and are not cited. A candidate whose site blocks a direct download is marked: `brief` will need the browser of the machine for it.

Every search is written in `courses/<CODE>/brief/research-log.md` (date, provider, query and candidates). After `research › max_per_course` searches the command refuses (exit code 1) and says how to raise the limit; from `research › warn_at` of it, it warns on stderr. Exit code 1 also when the provider rejects the key, has no credit or cannot be reached (it tries twice more when the provider is busy). Refused while the course is on hold, except `--status`.

```
coursekit research PWD "official guide to creating strong passwords"
coursekit research PWD "minimum length of a password NIST recommends" --fact
coursekit research PWD --status
```

### `coursekit import`

Creates courses from eXeLearning packages (`.elp`, eXeLearning 2 and 3). A folder with `.elp` files is one course and each package is a unit; a folder with a subfolder per course creates one course per subfolder. Who: people (the agents then design from the brief it leaves).

```
coursekit import [--plan] [--plan-file PLAN_FILE] [--hours-file HOURS_FILE]
                 [--default-hours DEFAULT_HOURS] [--hours HOURS] [--title TITLE] [--code CODE]
                 [--handoff] [--rounds ROUNDS] path
```

| Argument | Values / default | Meaning |
|---|---|---|
| `path` | folder | The folder with the `.elp` files of one course, or the parent folder of several courses. Subfolders with no package (for example an HTML export of a website) are listed and skipped. |
| `--plan` | flag | Only write the plan (`import.yaml` at the project root) to review and complete; imports nothing. |
| `--plan-file PLAN_FILE` | file; default `import.yaml` at the project root | The plan to write (`--plan`) or to read. |
| `--hours-file HOURS_FILE` | `.xlsx` or CSV | One row per course: the folder (or code), the hours and, optionally, the title. Columns are found by their header (`folder`/`carpeta`, `hours`/`horas`, `title`/`título`); without a header the first two (and a third) are used. |
| `--default-hours DEFAULT_HOURS` | number | Hours for the courses that have none in the plan or in the hours file. |
| `--hours HOURS` | number | Hours of the course, when `path` is a single course. |
| `--title TITLE` | text | Title of the course, when `path` is a single course. |
| `--code CODE` | course code | Code of the course, when `path` is a single course; by default the name of the folder. |
| `--handoff` | flag | After importing each course, take it to delivery in [handoff mode](02-workflow.md#handoff-mode). |
| `--rounds ROUNDS` | number | With `--handoff`: rounds of AI review and fixes, as in `coursekit handoff`. |

The hours are not in the packages, so each course needs them, from the plan, the hours file or `--default-hours` (in that order of priority). The title comes from the same places; without one the name of the folder is used and the course is reported as provisional. The order of the units is read from the number in the name of each package (`..._2_vREV`, `MOD3`, `Unidad 2. …`, `3_…`); when it cannot be read they go by name, and when two packages claim the same unit the course is skipped until the plan lists the units to use.

Each imported course is created with `design.origin: import`, its packages are copied to `brief/sources/` as `01-…`, `02-…` and converted by the brief ([Import from eXeLearning](02-workflow.md#import-from-exelearning)). A course that already exists is never touched. Exit code 1 when a course could not be imported for lack of a decision and none could.

```
coursekit import ../exe/catalog --plan                  # write import.yaml, fill title and hours, review the units
coursekit import ../exe/catalog --hours-file hours.xlsx
coursekit import ../exe/catalog --default-hours 20 --handoff
```

### `coursekit videos`

Keeps the videos of a course that are hosted on a site `rules › forbidden` lists (YouTube, Vimeo…) when they come from an **official channel**, and manages the replacements for the rest. Who: both (the agents check and propose; only a person approves or rejects).

```
coursekit videos [--why WHY] [--replaces REPLACES] [--for ASSET] {check,propose,approve,reject,find} code [url]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `check`, `propose`, `approve`, `reject`, `find` | See below. |
| `code` | course code or folder | Course. |
| `url` | video address, or what to search | Required by `propose`, `approve` and `reject` (any form of the address of the same video); `find`: what to search, in the language of the course. |
| `--why WHY` | text | `propose`: the evidence that the channel is official (for example the official page that links to it). Required. |
| `--replaces REPLACES` | video address | `propose`: the video it replaces. |
| `--for ASSET` | resource id | `propose`: the resource of the media manifest it would stand in for (a tutorial of a real application). While the proposal waits, and once it is approved, that resource is neither captured nor voiced; rejected, it is made. |

Actions:

- `find`: searches the videos of the official channels of the course (`rules › videos › channels` and `rules › forbidden › allow_channels`) that match `url`, one line each: address, title, channel, duration, date and language. With `YOUTUBE_API_KEY` in the `.env` it asks the YouTube Data API inside each channel (a handle or an address is resolved to its id); without it, it uses the search provider of [`coursekit research`](#coursekit-research) (a search of the course) and keeps only the videos whose channel is official. Exit code 1 when the course has no official channels or there is neither key nor provider (then the agent searches on its own, under the same rules). The writing agent writes the video it chooses on a line of its own, `> **[Video]** <address> <caption>`, which the assembly turns into a player ([Videos of official channels](06-content.md#videos-of-official-channels)).
- `check`: finds every address on a forbidden host in the `content.md` and `assessment.md` of the course, asks the site who publishes it (oEmbed, no key) and registers it in `media/external-videos.yaml`: `approved` when its channel is in `rules › forbidden › allow_channels` or `rules › videos › channels` (by handle, id, name or address), `pending` otherwise (it has to be replaced). What is already `approved`, `proposed` or `rejected` is not asked again. The language of the video does not matter. Exit code 1 while something is `pending` or `rejected`.
- `propose`: the writing agent registers a video it found on an official channel as `proposed`, with `--why` and, if it replaces another, `--replaces`. `coursekit verify` lets it through with a warning until a person checks it.
- `approve` / `reject`: a person settles a registered video; it is recorded with who did it, so it needs the identity of the `.env`. A rejected video makes `verify` fail until it is replaced. The agents may not run them.

A channel in `allow_channels` can be given by handle (`@name`), by name, by id (`UC…`) or by its address, including a custom one (`youtube.com/name`): ids and addresses are resolved to the id of the channel, which is compared with the id of the channel that publishes each video.

Every action rewrites `reviews/external-videos.md` (in the language of the course), with the videos proposed by the agent to check first, then those to replace, the approved and the rejected. `coursekit verify` reads only the registry, never the network. Refused while the course is on hold.

```
coursekit videos check ACME
coursekit videos propose ACME https://www.youtube.com/watch?v=abc --replaces https://youtu.be/xyz --why "Linked from the product's support site"
coursekit videos approve ACME https://www.youtube.com/watch?v=abc
```

## Verification and sign-off

### `coursekit verify`

Checks a course's content against the production rules. Use it after each section you write, and before any review. Who: both.

```
coursekit verify [--unit UNIT] [--no-update] [--only FAMILY] [--ignore FAMILY] [--json] code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course to check. |
| `--unit UNIT` | unit number; default: every unit | Check only that unit. |
| `--no-update` | flag | Do not update the unit and course status. |
| `--only FAMILY` | `structure`, `words`, `style`, `language`, `readability`, `media`, `activities`, `simulations`, `assembly`; repeatable or separated by commas | Report only the checks of those families. The status does not change: a partial check never marks a unit as verified. |
| `--ignore FAMILY` | the same families | Report every check except those families. The status does not change either. |
| `--json` | flag | Print the result as JSON for the agents: per unit, its summary, its errors and warnings (each with `family` and `message`) and the change of status. |

Per unit it checks (on `content.md` and `assessment.md`): the design is approved and unchanged since it was signed; sections present and in design order; minimum words per section; objective tag in every content section and every objective covered; no objective id in the text the learner reads; distinct interactive directives per content section; media placeholders per hour (count, distinct types, required fields; the type is written with the word of the course language, and the word of the other language is an error that lists the valid ones); directives well formed (known, closed, not nested); questions carry an objective; the feedback of a question whose options may be shuffled never names one by its position or letter; no emojis outside the allowed symbols; the content converts for the assembly backend (including that the keys of the directives, such as `question:` or `answer:`, are those of the course language: a key of the other language is reported as `assembly: …` with the language it belongs to and the valid keys; with the html backend it also checks that every component of the unit can be rendered, and one it cannot is reported as `<lesson>: <BRICK>: this component is not available in the html backend`; with the creator backend it warns, as `assembly: …`, of each field of one line, such as the options of a question, that the plan sends without its inline code, links or line breaks, see [Known limits of the creator backend](08-assembly.md#known-limits-of-the-creator-backend)). no address of a site and no term listed in `rules › forbidden`. In a course with `design.origin: import` the shortfalls of words, interactives and placeholders are warnings, with a warning per unit that falls short of or runs over the words of its hours ([`design.origin`](04-configuration.md#courseyaml-what-a-person-may-set-per-course)). The numbers come from `coursekit rules`. Output: `[OK]` or `[FAIL]` header per unit, a statistics line, then `ERROR` and `WARNING` lines, each with its family in brackets (`[words]`); with more than one unit, a summary with the errors and warnings of each at the end. The families: `structure` (files, sections, titles, objective tags), `words` (minimum and margin), `style` (symbols, objective ids in the text, lists that go as a directive), `language` (forbidden sites and terms, inclusive language), `readability`, `media` (placeholders, visual support, crosshairs), `activities` (interactives, questions, feedback, reflection, common errors), `simulations` and `assembly` (what the backend cannot take). Unless `--no-update`, it moves the unit status (see [Statuses at a glance](#statuses-at-a-glance)) and prints the change. Exit code 1 when the design is not approved or changed after approval, when the unit does not exist, or when any unit has errors; warnings do not fail.

```
coursekit verify PWD --unit 1
```

### `coursekit paths`

Writes every path of the simulations of a course (`:::scenario`, `:::conversation`) to `courses/<CODE>/reviews/unit-NN-paths.md`, one file per unit that has them, so that the branches can be reviewed without playing them one by one. Who: both (the writer and the reviewer run it).

```
coursekit paths [--unit UNIT] code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course whose simulations are walked. |
| `--unit UNIT` | number; default: every unit | Only this unit. |

For each simulation the report has a summary (file and line, scenes, endings reached, number of paths, points from the lowest to the highest, minutes of the longest path, whether it is scored, objectives), a table of the scenes as the learner sees them (text, the screen of the skin, characters and background), a Mermaid flowchart of scenes and decisions (with conditions, effects and points) and a table of every complete path, from most to fewest points: its decisions, ending, points, grade (scored ones) and final state. Prints `unit N: K simulations → <file>` per unit; `<CODE>: no unit has simulations` when there are none. A unit whose simulations have errors gets no report: the errors are printed and the exit code is 1 (fix them with `coursekit verify`). See [Simulations](06-content.md#simulations).

```
coursekit paths PWD --unit 1
```

### `coursekit reviewed`

Marks a unit as reviewed: by the AI (the review agent runs it at the end of its review) or, with `--by`, by a person who reviewed it without the AI. Who: agents for the AI review; people for `--by`.

```
coursekit reviewed code unit [--by NAME] [--note NOTE] [--report FILE]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course. |
| `unit` | unit number | Unit reviewed. |
| `--by` | name | The review is a person's: records `review: {kind: human, by, at}` in the unit and the history, and the AI report is not needed. Agents are denied the option. |
| `--note` | text | Note of the person's review (needs `--by`; exit code 2 without it). |
| `--report` | file | Report of the person's review (needs `--by`; exit code 2 without it); it must be inside the course folder, usually in `reviews/`, and is committed with the signature. |

Without `--by` it requires the report `courses/<CODE>/reviews/unit-NN-ai-review.md` (and records `review: {kind: ai}`); with `--by` it does not. In both cases the unit must still verify without errors. Moves the unit to `reviewed` (the course derives its status), and stores the fingerprint of each section and activity in `course.yaml › units[N].reviewed_parts`, so later reviews can be partial. Prints `unit N: reviewed`, adding the course change when there is one. Exit code 1 if the report is missing, the unit does not exist or it does not verify.

```
coursekit reviewed PWD 1
coursekit reviewed PWD 1 --by "Ana Pérez" --note "Reviewed with the client's trainer"
```

### `coursekit approve`

Signs off the instructional design or one unit, in the name of the person who runs it. People only: the generated agent configurations deny it, and the slash commands only prepare the sign-off. Who: people.

```
coursekit approve [--unit UNIT] [--asset ASSET] [--yes] [--no-commit] [--force] {design,content,style,media-style,script} [code]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `gate` | `design`, `content`, `style`, `media-style` or `script` | What to sign: the instructional design, the content of one unit, the style sheet of the images of the simulations, the style guide of the media, or the script of a resource. |
| `code` | course code or folder | Course. Required except with `media-style`, which without it signs the guide of the project (exit code 2 for another gate). |
| `--unit UNIT` | unit number | Unit to sign (required with `content`; without it the command exits with code 2). |
| `--asset ASSET` | resource id | The resource whose script is signed (required with `script`; exit code 2 without it). Several at once, separated by commas (`--asset U1-S2-M1,U1-S3-M2`) or repeating `--asset`: one question, one signature for each and one commit; none is signed when one has no script. |
| `--yes` | flag | Confirm without a prompt. Needed when there is no terminal; from an agent chat, type it with the `!` prefix so it runs as you. |
| `--no-commit` | flag | Record the approval without making the git commit. |
| `--force` | flag | `content` only: sign the unit even if its content changed after its AI review. |

Without `--yes` it needs an interactive terminal (otherwise exit code 1) and asks `[y/N]` after showing a summary. The signer is the identity of `.env` (`COURSEKIT_USER_NAME`, `COURSEKIT_USER_EMAIL`), never the git identity; without it the command exits with code 1 (`coursekit setup --identity`).

`design`: needs `design/matrix.json`; with a local design, also that `design/design.yaml` says the same as that export (otherwise run [`coursekit design`](#coursekit-design)); refuses when `design/validation.json` holds findings of severity `error`. Runs [`coursekit sync`](#coursekit-sync), appends the approval to `course.yaml › approvals` (signer, timestamp, matrix id, SHA-256 of `matrix.json`, Excel name), sets the course to `design_approved`, and commits the course folder as `Design approval <CODE>`. Any later change of `matrix.json` invalidates the signature. In a decision-based course it also needs the story bible `design/story.md` with a valid front matter, records its SHA-256 (`story_sha256`), and a later change of it invalidates the signature too (see [Story bible](06-content.md#story-bible)). When `misconceptions.per_objective` is above 0 (2 by default) it also needs `design/misconceptions.yaml`, with at least that many common errors for each objective of the design and valid ids, records its SHA-256 (`misconceptions_sha256`, also when the rule is 0 and the file exists), and a later change of it invalidates the signature (see [Common errors](06-content.md#common-errors)). When the course has a visual plan, `design/visuals.yaml`, it records its SHA-256 (`visuals_sha256`) as well, and a later change of it invalidates the signature (see [The visual plan](06-content.md#format-of-contentmd)).

`style`: needs the samples of the style sheet in `courses/<CODE>/media/style/` (PNG, JPG, WebP or SVG) and a valid `media › visual`. Records the style signed (the configured one, or `visual.fallback` when there is no image generator) and the SHA-256 of every sample, and commits the course folder as `Style approval <CODE>`. Until it is signed, `coursekit media set … --status produced` (or `uploaded`) refuses the images of the simulations unless `--force` is given; it is signed again when the style changes. See [Images of the simulations](07-media.md#images-of-the-simulations).

`media-style`: the style guide of the media: you have read it. Before asking, it points to the gallery of the videos (`coursekit video gallery`, with the code for a course's own guide), to look at how the scenes come out with the brand before signing. Without a code, the guide of the project (`theme/branding/media-style.md`) for every course that uses it: it records its path and SHA-256 in `project.yaml › approvals` and commits `project.yaml` as `Media style approval (project)`. With a code, the guide in force for that course (its own, which wins, or the project's for that course alone): it records them in the course and commits the course folder as `Media style approval <CODE>`. A course with its own guide is signed with its code. While `rules › review › media_style` is `required` (the default) and there is a guide, `coursekit media set … --status produced` (or `uploaded`) refuses a visual resource (an image or a type of `uses_theme`) until it is signed, or after it changed, unless `--force` is given; `coursekit media plan` warns. Before asking, it also lists the indications of the `notes.md` next to the guide that the guide does not quote (they were left out when it was written). A session of the handoff signs it by itself. See [The style guide of the media](07-media.md#the-style-guide-of-the-media).

`content`: needs the design approved and unchanged, the unit passing `verify` without errors, unit status `reviewed` (or `approved`) and the AI review report, unless a person recorded their own review (`coursekit reviewed --by`) or the project skips the AI review (`rules › review › ai: skip`, where a `verified` unit is enough). It is refused when the content changed after the AI review: the baseline is the fingerprint of each section and activity stored by `coursekit reviewed`, and the message names the parts that changed (review them again with `coursekit review`, or sign anyway with `--force`). Records the SHA-256 of `content.md` and `assessment.md`, moves the unit to `approved`, and commits `course.yaml`, the unit folder and the review report as `Content approval <CODE> U<N>`.

`script`: the script of a resource: the brief of a screen recording (`media/scripts/<id>.md`: its steps and the narration the learner will hear) and the montage of a video (`media/scripts/<id>.video.yaml`). Records a fingerprint of both (the `capture` block of the brief is left out: it holds the exact steps a capture session writes) and commits the course folder as `Script approval <CODE> <id>` (with several, `Script approval <CODE> <id>, <id>…`). While `rules › review › scripts` is `required` (the default), a capture session, `coursekit capture replay` and `coursekit video voice` and `render` refuse a resource whose script is not signed, or changed after it was signed; `coursekit media plan` says which wait. A session of the handoff signs it by itself, as the handoff signs every gate.

If git cannot commit, the approval stays recorded and the message says `(recorded, not committed)`; the exit code is still 0.

```
coursekit approve content PWD --unit 1
```

## Course state and client review

### `coursekit hold`

Puts a course on hold, for example when the client pauses the project. The course keeps all its work and remembers the status it was in. People only: the generated agent configurations deny it. Who: people.

```
coursekit hold --reason REASON code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course to pause. |
| `--reason REASON` | text (required) | Why it is paused. It stays in the history. Exit code 2 without it. |

Records in `course.yaml › hold` the previous status (`previous`), the reason (`reason`), who paused it (`by`, the signing identity) and when (`at`), sets the course to `on_hold` and appends the change to `course.yaml › history`. Prints `<CODE> on hold (it was in '<status>')`. Exit code 1 if the course already is on hold.

While the course is on hold these commands are refused (exit code 1, with a message that gives the date, the reason, the previous status and the way out): `coursekit write`, `coursekit review`, `coursekit approve`, `coursekit reviewed`, every action of `coursekit assemble`, `coursekit sync` (without `--check`), `coursekit media set`, `coursekit research` (except `--status`), every action of `coursekit client`, and `coursekit delivery check`, `name` and `add`. `coursekit handoff` stops with a message that says how to resume, and `coursekit run` refuses the commands that work on the course (see [`coursekit run`](#coursekit-run)). The commands that only read still work: `coursekit status`, `coursekit verify`, `coursekit config`, `coursekit brief`, `coursekit publish`, `coursekit catalog`, `coursekit outline` and `coursekit sync --check`.

```
coursekit hold PWD --reason "Client paused the project until the next quarter"
```

### `coursekit resume`

Takes a course off hold and returns it to the status it had. People only. Who: people.

```
coursekit resume code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course to resume. |

Restores the status stored in `course.yaml › hold`; when that status belonged to the writing phase (`design_approved`, `writing`, `ai_review`, `editorial_review`, `media`) it is derived again from the units, in case something changed meanwhile. Removes the `hold` block and appends the change to the history. Prints `<CODE> resumed: '<previous>' -> '<new>'`: the status before the hold and the one the course has now (they differ only when the units changed). Exit code 1 if the course is not on hold.

```
coursekit resume PWD
```

### `coursekit client`

Records the optional review of the course by the client, round by round. The client comments on the assembled course through a review link; this command only registers what happened and what the client decided. People only: the generated agent configurations deny it, and `/client-feedback` never runs it. Who: people.

```
coursekit client [--to TO] [--where WHERE] [--by BY] [--note NOTE] [--reason REASON] code {send,changes,approve,skip}
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course. |
| `action` | `send`, `changes`, `approve`, `skip` | See below. |
| `--to TO` | text (`send`) | Who the review is sent to. Stored in the round. |
| `--where WHERE` | URL (`send`) | One link to send, instead of the review link of each unit. |
| `--by BY` | text (`approve`) | Name of the person who approves on behalf of the client. Required by `approve` (exit code 2 without it). |
| `--note NOTE` | text (`changes`, `approve`) | Optional note: what the client asked for, or their comments. |
| `--reason REASON` | text (`skip`) | Why the course is delivered without the client's approval. Required by `skip` (exit code 2 without it). |

Rounds are stored in `course.yaml › client_review`; each one has its number, who sent it and when, `to`, the links, and the outcome (`changes`, `approved` or `skipped`) with the date it was closed. Every action is also appended to the history. Actions:

- `send`: opens round N. The course must be in `assembly`. It records `--to` and the links of each unit (`course.yaml › units[N].links.review`, stored with [`coursekit assemble link`](#coursekit-assemble) `--review`), or the single `--where` link. The course becomes `client_review`. Refused (exit code 1) when the course is in another status, when a round is still open, or when there is no link at all.
- `changes`: the client asked for changes. Closes the open round with the outcome `changes` and the optional `--note`, and the course goes back to `assembly` so the changes can be applied (`/client-feedback`) and a new round opened. Refused if there is no open round.
- `approve`: the client approved. Closes the open round with the outcome `approved`, the name in `--by` and the optional `--note`. The course stays in `client_review`; delivering is now allowed. Refused if there is no open round.
- `skip`: records a round with the outcome `skipped` and the reason, without sending anything. The status does not change. It is how a course is delivered without the client's review when the project requires it. The course must be in `assembly` or `client_review` and have no open round.

The review is optional unless `delivery.yaml › client_review.required` is `true`; see [`coursekit delivery`](#coursekit-delivery).

```
coursekit client PWD send --to "ana@acme.example"
coursekit client PWD approve --by "Ana Reyes" --note "Approved with no changes"
```

## Launching agents

### `coursekit write`

Writes units with the writer agent. Without a unit number it processes every unit still to do (`pending` or `writing`) in order and stops at the first that does not end verified. Who: people (or a scheduled task with `--headless`).

```
coursekit write [--headless] [--agent {claude,opencode,codex}] [--model MODEL] code [n]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course. |
| `n` | unit number; default: every unit still to do | Unit to write. |
| `--headless` | flag | Run the tool without its interface; the session is logged in `.cache/logs/`. |
| `--agent {claude,opencode,codex}` | default: `WRITER_AGENT` | Tool for this launch. Alone, it uses that tool's default model. |
| `--model MODEL` | default: `WRITER_MODEL` | Model for this launch. |

It records the tool and model in `course.yaml › units[N].written_with` and launches `/write-unit <CODE> <N>` with the writer agent. Prints `write <CODE> · unit N with <tool> · <model>` and, with `--headless`, afterwards the final summary (the last `<summary>…</summary>` block the agent wrote in the session, else its last answer), the unit status and the session log path (an interactive session prints nothing more). Interactive: exit code of the tool. Headless: 0 when the unit ends `verified`, `reviewed` or `approved`, otherwise the tool's code or 1. With several units it prints `stopped at unit N` on failure. When nothing is pending it prints `nothing to write in <CODE>` and exits with 0.

```
coursekit write PWD 1 --agent opencode --model anthropic/claude-sonnet-5-5
```

### `coursekit review`

Runs the AI review of units with the reviewer agent. Without a unit number it processes every `verified` unit. Who: people (or a scheduled task with `--headless`).

```
coursekit review [--headless] [--full] [--parts PARTS] [--agent {claude,opencode,codex}] [--model MODEL] code [n]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course. |
| `n` | unit number; default: every unit still to do | Unit to review. |
| `--headless` | flag | Run the tool without its interface; the session is logged in `.cache/logs/`. |
| `--full` | flag | Review the whole unit, even if it was reviewed before. |
| `--parts PARTS` | for example `"section 4, activity 1.2"` | Review only these parts (comma-separated). |
| `--agent {claude,opencode,codex}` | default: `REVIEWER_AGENT` | Tool for this launch. |
| `--model MODEL` | default: `REVIEWER_MODEL` | Model for this launch. |

A unit already reviewed gets a partial review of only the parts that changed since (from the stored fingerprints), unless `--full`; `--parts` names them by hand. The reviewer is recorded in `reviewed_with`; a warning is printed when the unit has no `written_with` or the reviewer is the same tool and model as the writer, and the review goes on. The agent writes `reviews/unit-NN-ai-review.md` and runs `coursekit reviewed`. With `--headless`, the final summary is the agent's `<summary>` block, and when it wrote none, the summary of the report (its last partial review, if it has one). Exit codes as in `write` (a unit is done when it ends `reviewed` or `approved`).

```
coursekit review PWD 1 --full
```

### `coursekit run`

Launches any slash command (`new-course`, `design-change`, `approve-design`, `define-theme`, `produce-media`, `assemble`, `client-feedback`, `deliver`, `sync-directives`, `course-status`, and so on) with the agent of its role. Use it from a terminal or a script instead of opening the AI tool. Who: people.

```
coursekit run [--role {design,writer,reviewer,media,assembly}] [--headless] [--agent {claude,opencode,codex}] [--model MODEL] name ...
```

| Argument | Values / default | Meaning |
|---|---|---|
| `name` | command name without the slash | Command to launch. |
| `arguments` | the rest of the line | Passed to the command as they are. |
| `--role {design,writer,reviewer,media,assembly}` | default: the role of the command (`design` for an unknown name) | Role whose agent runs it. |
| `--headless` | flag | Run without the tool's interface; the session goes to `.cache/logs/<name>-<role>-<timestamp>.log`. |
| `--agent {claude,opencode,codex}` | default: `<ROLE>_AGENT` | Tool for this launch. |
| `--model MODEL` | default: `<ROLE>_MODEL` | Model for this launch. |

`--headless`, `--agent`, `--model` and `--role` may also come after the command name. Prints `/<name> <arguments> with the <role> agent (<tool> · <model>)` and returns the tool's exit code. Codex, and opencode with `--headless`, cannot take a project slash command, so they are told to follow `.coursekit/agents/commands/<name>.md`. When the command works on a course (its first argument is a course code) and the course is on hold, it is refused with exit code 1 before the tool starts; `new-course` and `course-status` are not affected.

```
coursekit run new-course "Strong passwords" 2 --code PWD
```

## Media

### `coursekit media`

Manages the media manifest of a course (`media/manifest.yaml`) and tells how to produce each asset. Who: agents (the media agent) and people.

```
coursekit media [--status STATUS] [--recipe RECIPE] [--asset-path ASSET_PATH] [--file FILE]
                [--alt ALT] [--transcript TRANSCRIPT] [--subtitles-path SUBTITLES_PATH]
                [--made-with MADE_WITH] [--download DOWNLOAD] [--download-title DOWNLOAD_TITLE]
                [--download-asset-path DOWNLOAD_ASSET_PATH] [--depicts {interface,concept}] [--decorative | --no-decorative] [--unit UNIT] [--set POINT=X,Y] [--force]
                [--url URL] [--content-type CONTENT_TYPE] [--method METHOD] [--all] [--clean] [--recapture] [--find FIND] [--take TAKE] [--photos] [--base] [--color COLOR] [--serve] [--port PORT] [--no-open] [--size SIZE] [--fix] [--frames FRAMES] [--batch]
                [--provisional-path PROVISIONAL_PATH]
                {extract,plan,providers,set,upload,redo,embed,fit,render,narrate,optimize,adopt,check,sheet,transcript,stock,anchors,gallery,provisional,icons,report,recolour} [code] [id] [more ...]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `extract`, `plan`, `providers`, `set`, `upload`, `redo`, `embed`, `fit`, `render`, `narrate`, `optimize`, `adopt`, `check`, `sheet`, `transcript`, `stock`, `anchors`, `gallery`, `provisional`, `icons`, `report` | See below. |
| `code` | course code or folder | Required by every action except `providers` (exit code 2 without it). |
| `id` | asset id such as `U1-S2-M1` | Required by `set` (exit code 2 without it). |
| `--status STATUS` | `pending`, `scripted`, `produced`, `uploaded` | New status of the asset (checked against `coursekit config media`). |
| `--recipe RECIPE` | option id, for example `agent-svg` | Production option used. |
| `--file FILE` | path inside the course `media/` | Local file produced. With the html backend it is what the package carries: a file, or, for simulations and demos, the folder of the package or its `index.html`. `fit` and `render`: the file to work on instead of the one of the asset (one not recorded yet, a sample of the style sheet), from the course folder, its `media/` or the project. |
| `--asset-path ASSET_PATH` | text | Path of the asset once uploaded to the platform. |
| `--unit UNIT` | unit number | `set`, with `--asset-path`: the path of the asset in the content of that unit, for a portrait the dialogues of several units show (creator takes an image only from the content that shows it). Without it, or with the unit of the asset, `--asset-path` is the path in the content of its unit. The unit needs its content in creator (`content_id`, after `/assemble`). |
| `--set POINT=X,Y` | text, repeatable | `anchors`, with one `id`: writes the `position` of that point of a `labelled-graphic` in the content (`x` and `y` in % of the image, 0–100) before drawing the crosshairs. |
| `--alt ALT` | text | Alternative text. |
| `--transcript TRANSCRIPT` | text or path | Transcript of audio or video. |
| `--subtitles-path SUBTITLES_PATH` | text | Captions file. With the html backend, a local `.vtt` (for example `media/files/u1-s2-m1.vtt`). |
| `--made-with MADE_WITH` | text | Tool or model that produced it. |
| `--download DOWNLOAD` | file name | Add or update an extra downloadable file of the asset. |
| `--download-title DOWNLOAD_TITLE` | text | Title of that download (needs `--download`). |
| `--download-asset-path DOWNLOAD_ASSET_PATH` | text | Uploaded path of that download (needs `--download`). |
| `--decorative`, `--no-decorative` | | `set`: an image or an illustration that only decorates (it gives no information the text does not give). The assembly sends it with an empty alternative text and no caption, so screen readers skip it (creator and html); `--no-decorative` removes the mark. Other types are refused. See [Decorative images](07-media.md#decorative-images). |
| `--depicts DEPICTS` | `interface`, `concept` | `set`: what the resource shows: the interface of a real application (never drawn or recreated: only real material) or an idea, diagram or scene. A generated recipe needs it before the first `produced`; see [the interface of a real application](07-media.md#the-interface-of-a-real-application-is-never-invented). |
| `--url URL` | `https://` address | `upload`: the `uploadUrl` that the platform minted (creator's `request_asset_upload` or `request_embed_upload`). |
| `--content-type CONTENT_TYPE` | MIME type, for example `image/png` | `upload`: the one the upload was requested with. |
| `--method METHOD` | default `PUT` | `upload`: HTTP method. |
| `--fix` | flag | `check` only: bring to the target loudness the audios and videos out of it, in place. |
| `--json` | flag | `check` only: print the result as JSON for the agents (`ok`, `fixed`, and `findings` with `asset`, `code` and `text`). |
| `--frames FRAMES` | number; default `media › checks › sheet_frames` | `sheet` only: frames of the contact sheet. |
| `--batch` | flag | `narrate` only: put the scenes in the queue of the Gemini batch instead of voicing them ([`coursekit tts-batch`](#coursekit-tts-batch)). |
| `--find FIND` | text, in English | `stock` only: search the illustration sources of the brand. |
| `--take TAKE` | resource id | `stock` only: take that illustration as the SVG of the asset, recoloured to the brand; with `--photos`, the photograph `provider:id` the search printed. |
| `--base` | flag | `icons` only: search (`--find`, in English) or take (`--take NAME`) the shape of an icon of the free set to start from ([The icon set of the project](07-media.md#the-icon-set-of-the-project)). |
| `--photos` | flag | `stock` only: search (`--find`) and take (`--take`) licensed photographs instead of illustrations of the brand ([Licensed photographs](07-media.md#licensed-photographs)). |
| `--color COLOR` | default `media › stock › color` (`black`); with `recolour`, `media › stock › ink` | `stock`: the colour the search filters by. `recolour`: the ink, a role of the tokens or a hex (`#1f4e79`). |
| `--serve` | flag | `gallery` only: serve the page on 127.0.0.1 until Ctrl+C and build it again when the course changes, instead of writing it once. |
| `--port PORT` | number, default 8767 | `gallery --serve`: the port (another free one if it is taken). |
| `--no-open` | flag | `gallery --serve`: do not open the browser. |
| `--size SIZE` | `WIDTHxHEIGHT` | `fit` (required) and `render`: the size, e.g. `1920x1080`. |
| `--all` | flag | `redo` only: redo every asset that uses the theme, not only those made with other tokens. |
| `--clean` | flag | `redo` only: the assets also forget their file, alt text, transcript, captions and the tool that made them (the files stay on disk), for what is made again from nothing, such as a resource that showed an invented interface. |
| `--recapture` | flag | `redo` only: a resource that shows a real interface also forgets its capture and its recordings leave `media/recordings/` (they are kept in `.cache/capture/<CODE>/replaced/`), so it is recorded again (by the media agent when a permission to capture allows it) instead of being composed again from the recording it had. |
| `--force` | flag | `set` only: mark an asset that uses the theme tokens as `produced` or `uploaded` even though the tokens are missing or were written by hand (see below). |
| `--provisional-path PROVISIONAL_PATH` | text | `set` only, creator: the path of the provisional image of the asset once uploaded to the content of its unit; the assembly shows it while the asset is not uploaded ([Provisional images](07-media.md#provisional-images)). |

Actions:

- `extract`: syncs `media/manifest.yaml` with the placeholders found in the content, and adds a portrait for every speaker of the dialogues except the learner and the anonymous speakers; a speaker with a brand avatar gets that image as its portrait, already `produced` (`media.yaml › speakers`, [Speakers without a portrait](07-media.md#speakers-without-a-portrait)). Asset ids are `U<unit>-S<section>-M<k>`; the `type` of each asset is the English id of the resource type (`image`, `infographic`…) whatever word the content uses ([07-media.md](07-media.md#placeholders-and-types)). An asset whose placeholder changed goes back to `pending`; one whose placeholder disappeared becomes `orphaned`; one that changed place in its section (a placeholder added or removed before it) keeps its record and its files under its new id (`U1-S3-M1 → U1-S3-M2`, [07-media.md](07-media.md#the-media-manifest)). Prints `manifest: N assets (pending 3, ...)`.
- `plan`: for each `pending` or `scripted` asset, the production options available here in order of preference (the line starts with the id of the type, `U1-S2-M1 [infographic] Title`), plus the voice and subtitle options for audio and video, and warnings for missing downloads, for the theme (see below) and for the indications of `notes.md` the style guide of the media does not quote. Prints `nothing to produce` when there is none.
- `providers`: every optional provider and whether it is `available`, `missing` or `agent MCP` (only the agent can tell). Takes no course.
- `set`: updates the asset `id` with the options given; prints `<id>: <status>`. Every command that writes the manifest locks it from the read to the write (`media/.manifest.lock`), so that agents working in parallel never lose what another wrote ([The media manifest](07-media.md#the-media-manifest)).
- `upload`: sends the local `--file` (a path from the course folder or the project) to the `--url` with the `--content-type` and prints `uploaded <name> (<n> bytes)`. It exists so that the media agent does not need `curl`, which a session without an interface cannot run. It does not change the manifest: the agent then records the `path` the platform gave with `set --status uploaded --asset-path`. Exit code 2 without `--file`, `--url` or `--content-type`; exit code 1 if the file does not exist, the address is not `https://` or the upload fails.
- `embed`: wraps the `.svg` that the asset `id` has as its `--file` in `media/src/<id>/index.html` (the SVG inline, responsive, the language of the course, animations paused with `prefers-reduced-motion`) and says how to upload it: creator does not take SVG as an image, so an SVG goes up as an EMBED package, and the assembly puts an EMBED block where the asset's file is an `.svg`. Exit code 1 if the asset has no `.svg` file.
- `fit`: brings the file of the asset `id` (or the `--file` given) to `--size WIDTHxHEIGHT` (required), scaled to cover it and cropped from the centre, keeping the transparency of a PNG; locally, without spending credits of a provider. Prints `<file>: <before> → <after>`.
- `anchors`: draws on each image with points (all of them, or the `id`s given) a numbered crosshair where each point goes: the `position` of each point of a `labelled-graphic` that names it, and the centre of the `area` of each hotspot of a simulation on that background. An SVG gets a `<g data-ck-anchor>` per point (the ones it had are replaced); a PNG, JPEG or WebP is drawn over a clean copy kept next to it (`<name>.clean.<ext>`). The crosshairs are recorded in the manifest (`anchors`); an `uploaded` image whose crosshairs change goes back to `produced`, to upload it again. A point without a position is listed, not drawn. See [Images with points](07-media.md#images-with-points).
- `render`: draws the `.svg` of the asset `id` (or the `--file` given) as a PNG next to it (`<name>.png`), with the Chrome, Chromium or Edge of the machine and without interface, at the size of its `viewBox` or `--size`: to look at it before marking it produced, and the PNG creator needs. Each attempt runs the browser with a profile of its own (two renders at once do not get in each other's way), a time limit (a browser that hangs is stopped) and a window taller than the drawing, and the PNG is cropped to its exact size; a failed, hung or incomplete attempt is tried again, up to three. Exit code 1 if the file is not an SVG, there is no such browser or the three attempts fail.
- `render` of a job aid (`job_aid`): lays out the text of its placeholder with the job aid template and prints it to `media/<id>.pdf` (tagged, with the outline of its headings), and prints the `media set` that records it. Exit code 1 when the job aid has no text or there is no browser. See [Job aids](07-media.md#job-aids).
- `optimize`: makes the files of the `produced` or `uploaded` assets lighter, in place and locally: images (PNG, JPEG, WebP) are scaled down to `optimize.image.max_width` and recompressed, MP4 videos are re-encoded as H.264/AAC capped at `optimize.video.max_height` (needs `ffmpeg`); a file is replaced only if the result weighs less. SVG, GIF, audio and packages are left as they are. With ids, those assets; without, all. Prints `<id>: <file>: <before> → <after> bytes` per file, or `nothing to optimise`. Run it before uploading to creator; the html backend does the equivalent on the copy it puts in the package. The limits are in `media.yaml › optimize` ([Lighter media](07-media.md#lighter-media)). Exit code 1 if `ffmpeg` is missing or fails. Refused while the course is on hold.
- `adopt`: takes an image that already exists, such as one of an imported eXeLearning package (`brief/text/media/<package>/<file>`) or any image of `brief/images.md` (of a document, of a website of the brief, or one a person left), as the asset `id`; with `--depicts interface` it is a capture of a real application, real material like one a person provides, and the manifest records where it comes from (`source`): `--file` is the source (a path from the course or the project folder), it is copied to `media/files/<id>.<ext>` and the asset is marked `produced` with `--alt` and `recipe: imported`, so it is not made again. Exit code 2 without `id` or `--file`; exit code 1 if the file or the asset does not exist. Refused while the course is on hold.
- `narrate`: produces the narration of the scenes of the simulations with `audio: true` (the `VO-…` assets) with the configured voices: the character of a conversation with its own voice (`coursekit voice set --character`), the rest with the voice of the course. By default the pending ones; with ids, those; with `--all`, all of them again. Each one goes to `media/files/<id>.mp3`, with the text as its transcript, and is marked `produced`. Prints `N scene narration(s) produced`; exit code 1 if the voice provider fails (what was produced before is kept). With `--batch` (only the Gemini voice) the scenes go to the queue of the batch and stay `pending` until [`coursekit tts-batch collect`](#coursekit-tts-batch) writes them and marks them `produced`.
- `check`: looks at the audios and videos `produced` or `uploaded` (the ones named, or all): their loudness against `media › checks` (EBU R128 for the web: -16 LUFS, peak -1 dBTP, measured with ffmpeg); the cues of their captions (the `.vtt` or `.srt` next to the file, with its name) faster than `max_cps` characters per second; and, for a video whose scenes are described ([Accessibility of videos](07-media.md#accessibility-of-videos)), the text on screen its narration does not say. One `WARNING <id> [<code>] <what>` line each (codes `LOUDNESS`, `CAPTIONS_FAST`, `NOT_SAID`, `NOT_CHECKED`), and exit code 1 while there is one; `--fix` brings the loudness to its target in place (two passes of `loudnorm`; the picture of a video is copied, not encoded again). It needs `ffmpeg` and `ffprobe`.
- `sheet`: the contact sheet of the video `id`: `--frames` frames (default 24) spread over its length in one image, with the time of each one, in `.cache/media/<CODE>/<id>-sheet.png`, to look at a video without playing it.
- `stock --photos`: licensed photographs for the asset `id` ([Licensed photographs](07-media.md#licensed-photographs)). With `--find`, the photographs of the providers with a key that match the terms, one line each: `provider:id`, title, author, size, licence, whether it asks for a credit and the address of its preview, those that ask for none first; only those of the orientation and the width its specifications ask, and a provider that fails is a warning while another answers. With `--take provider:id`, downloads it to `media/files/<id>.jpg`, cut and reduced to its specifications, and records `recipe: stock-photo` and `source` in the manifest; it does not mark it produced. Exit code 2 without `id`, `--find` or `--take`; 1 when no provider has a key, when every provider fails or when the photograph taken is of another orientation.
- `recolour`: an illustration drawn in black on white (a generated PNG, JPEG or WebP, or an SVG) of the asset `id`, in the colours of the brand: its dark to the ink (`--color`, a role of the tokens or a hex; by default `media › stock › ink`, the text) and its light to the paper (`media › stock › paper`, the background), keeping its smooth edges and its transparency; a picture comes out as `media/files/<id>.png`. The first time, the file as it was stays as `media/files/<id>.source.<ext>`, and every recolouring starts from it, so it can be done again with another ink. It warns when the image has colour of its own (recolouring flattens it). Exit code 2 without `id`; 1 without a file, with another format or with a colour that is neither a hex nor a role. See [Illustrations in the colours of the brand](07-media.md#illustrations-in-the-colours-of-the-brand).
- `stock`: an illustration of the illustration sources of the brand ([Illustration sources](07-media.md#illustration-sources)) for the asset `id`. With `--find`, the illustrations of those sources that match the terms and come as SVG (`media › stock › color` filters them; `black`, the line versions): one line each, with its resource id, title, author, licence and the address of its preview. With `--take`, downloads that one as SVG, recolours it (its dark colours to the role `media › stock › ink` of the tokens, the text; its light ones to `paper`, the background) into `media/files/<id>.svg`, and records in the manifest `recipe: magnific-stock` and `source` (provider, resource, author, address and licence); it does not mark it produced: make its PNG with `render` and mark it with `set`. A colour version is refused when the filter is `black` (take the line one). It needs `MAGNIFIC_API_KEY`; without sources of the brand (`coursekit brand`) it searches the whole catalogue of the provider; exit code 2 without `id`, `--find` or `--take`, 1 when the API fails.
- `transcript`: from the scenes described in `media/scripts/<id>.scenes.yaml`, writes the accessible transcript of the video `id` (scene by scene, the minute, what is seen and what is said) in `<file>.transcript.txt` and a WebVTT track of descriptions in `<file>.descriptions.vtt`, and makes that transcript the one of the asset (what the assembly puts in the course). See [Accessibility of videos](07-media.md#accessibility-of-videos).
- `redo`: marks assets to be produced again and prints their ids. With one or more ids (`redo CODE U1-S3-M1 U1-S5-M4`), those; without them, the produced or uploaded assets of the types that use the theme (`uses_theme`) whose fingerprint differs from the current tokens (all of them with `--all`). They go back to `scripted` and forget their fingerprint and uploaded path; their script and file stay. Then `/produce-media` (or `coursekit handoff`) produces them again. See [Change the theme after producing the media](07-media.md#change-the-theme-after-producing-the-media). Refused while the course is on hold.
- `gallery`: one page with every resource of the manifest, grouped by unit and section: `.cache/media/<CODE>/resources/index.html` (it opens from the disk, with relative links). Each card shows the produced file in place (image, video with its captions and audio description, audio, PDF) or, for terminal demos and simulations, the same embedded player the learner gets (`media/src/<id>/`); a resource with no file yet is shown as pending (and one that is to be redone shows its previous file, marked), and so is one whose file the manifest names but is missing. With the card goes what coursekit holds about it: where it goes (unit and section titles, and the line of its placeholder in `content.md`), its description, how it is made, specifications, alternative text, script (`media/scripts/<id>.md`, `.video.yaml`, `.scenes.yaml`), transcript, captions, text of the recorded session, the points marked and the state of its capture. The page filters by unit, type and state and searches the texts. With `--serve` a local server (it serves only that folder and `media/` and `content/` of the course, with Range requests for audio and video) watches the manifest and the folders of the course, and the page reloads itself within a second when something changes, keeping the filters.
- `icons`: the icons of the icon set of the project (`theme/branding/icons/`, or the course's) that say the words of `--find`, one line each: name, file and the words it is found by; the index and the contact sheet are written again first. With `--base`, the shapes of the free set (`media › icons › base`) that say them, and with `--base --take NAME`, that shape downloaded to `.cache/icons/base/NAME.svg` to be redrawn with the rules of the brand (its licence is recorded in `theme/branding/icons/LICENSES.md`). See [The icon set of the project](07-media.md#the-icon-set-of-the-project).
- `report`: how much of the course is seen, per unit: the sections (introduction, content and summary) that carry a visual resource already produced, and for each visual type how many are produced, still to produce (they go in as [provisional images](07-media.md#provisional-images)) and planned in the visual plan of the design (`design/visuals.yaml`), with the ids that go in provisional. `plan` starts with one line per unit of the same, and the report of the handoff ends with it.
- `provisional`: the provisional image of every visual resource still to produce (or of the ids given), in `media/placeholders/<id>.svg`, and its PNG next to it when the course assembles in creator (drawn with the Chrome, Chromium or Edge of the machine, in the fonts of the brand). The media agent uploads each PNG to the content of its unit and records it with `set --provisional-path`. The html backend draws them by itself when it builds. Prints `<id>: provisional image in <file>` per image. See [Provisional images](07-media.md#provisional-images). Refused while the course is on hold.

The types that use the theme tokens are listed in `media.yaml › uses_theme` (by default `infographic`, `diagram`, `animated_gif`, `simulation`, `video` and `terminal_demo`). For them:

- `plan` warns, once per course, when the course has assets of those types and its tokens (its own, else the project's) are missing or were written by hand instead of derived with [`coursekit theme import`](#coursekit-theme) (from the platform theme, or from the stylesheet of the html backend). It also warns for each `produced` or `uploaded` asset that was made with other tokens than the current ones.
- `set --status produced` or `--status uploaded` is refused (exit code 1) unless the tokens are derived (from the platform theme or from the stylesheet of the html backend), or `--force` is given. When it goes through, the asset stores a fingerprint of the tokens (`theme` in `media/manifest.yaml`), which is how `plan` notices later that the theme changed and the asset must be produced again.

With the html backend there is no upload: a `produced` asset with its `--file` is final, and `coursekit assemble build` copies the file into the package. See [Media for the html backend](07-media.md#media-for-the-html-backend).

```
coursekit media set PWD U1-S2-M1 --status produced --recipe agent-svg --file media/files/u1-s2-m1.svg --alt "Password strength meter"
```

### `coursekit video`

A video as data: a montage of scenes (`media/scripts/<id>.video.yaml`) rendered with the library of scenes of coursekit in Remotion, in the theme of the course; see [Video montage](07-media.md#video-montage). Who: agents (the media agent) and people.

```
coursekit video [--batch] [--serve] [--port PORT] [--no-open] {new,check,voice,preview,render,catalog,gallery,export} [code] [id]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `new`, `check`, `voice`, `preview`, `render`, `catalog`, `gallery`, `export` | See below. |
| `code` | course code or folder | Course. `gallery` and `catalog` work without it: those of the project (its theme, its `config/video.yaml` and its scenes with the library's, before any course changes them); every other action needs it (exit code 2). |
| `id` | asset id | The video resource; every action but `catalog` and `gallery` needs it (exit code 2 without it). |
| `--batch` | flag | `voice` only: put the scenes in the queue of the Gemini batch instead of voicing them. |
| `--serve` | flag | `gallery` only: the live gallery instead of the rendered one. Every scene and layer plays in the browser with the player of Remotion and the components the render uses, with a control for each prop (a select for each choice, a field for each text, the variants of the piece); changing one redraws it, and the page shows the props to copy into the script. A local server on 127.0.0.1 until Ctrl+C; nothing is rendered. While it runs it watches what the gallery is made from (`config/video.yaml`, `project.yaml` and the course's `course.yaml`, the tokens, the fonts of the brand, the scenes of the library, the project and the course): a change builds it again in a second or two and the page reloads itself, keeping the piece and the values chosen; if the build fails (a scene half written), the page says so and keeps the previous version until it is fixed. |
| `--port PORT` | default `8766` | `--serve` only: the port of the server; if it is taken, a free one. |
| `--no-open` | flag | `--serve` only: do not open the browser. |

Actions:

- `new`: a first montage for the resource (an opening with its title, a scene to fill and a close) in `media/scripts/<id>.video.yaml`. It never writes over one that exists.
- `check`: the montage before its voice and its render: the format; each scene has an id, a known `type`, its required props, its media in the media folder of the course, and `says` or `duration`; texts longer than the scene fits (`TEXT_LONG`); text on screen that the narration does not say (`NOT_SAID`, unless the scene describes it with `shows`); layers of an unknown type (`UNKNOWN_LAYER`) or anchored to words its scene does not say (`ANCHOR_NOT_SAID`). One line per finding, `ERROR` or `WARNING`, with the scene and a code; exit code 1 while there is an error.
- `voice`: the narration of each scene with the voice of the course, and the timings of its words (`media/files/<id>/<scene>.mp3` and `.words.json`); only the scenes whose text or voice changed are made again. It needs a voice (see [`coursekit voice`](#coursekit-voice)) and, except with ElevenLabs, `stable-ts`. With `--batch` (only the Gemini voice) the scenes whose text or voice changed go to the queue of the batch; [`coursekit tts-batch collect`](#coursekit-tts-batch) writes their audio and the timings of their words, and `render` goes on from there.
- `preview`: a frame of each scene (at 70 % of it, when what enters has entered), small, in one image: `.cache/media/<CODE>/<id>-preview.png`, before the whole render.
- `render`: the video in `media/files/<id>.mp4` (its voice at the loudness of `media › checks`), with its captions (`.vtt`, a cue per sentence that stays until the next one), its words (`.words.json`), its scenes described (`media/scripts/<id>.scenes.yaml`) and its accessible transcript and track of descriptions ([Accessibility of videos](07-media.md#accessibility-of-videos)); the asset becomes `produced` with the recipe `montage` (`screen-recording` when it shows a real interface and has a `screencast` of a real recording). Like any generated resource, it says first what it shows (`coursekit media set CODE ID --depicts`).
- `gallery`: every scene and layer the course (or, without a code, the project) can use, drawn with its example (`example:` of its `scene.yaml` or `layer.yaml`) in the theme of the course and the style of `config/video.yaml`: one short video with all of them, a frame and a clip of each, and the interface of the galleries to look at them (the same as `--serve`, in the design system of Studio LXD, with each piece and each variant playing its clip in place of the player; it opens from the disk, with no server), `.cache/media/<CODE>/gallery/index.html` (the project's in `.cache/media/project/gallery/`) (each piece with its name, where it comes from, its props and its motion). The page is in your language (that of the messages of coursekit) and the examples inside the video in the language of the course. What has no example is listed without a picture. To see how the library looks with your tokens before writing a montage; run it again when the theme or the style change. It needs the Remotion workspace and `ffmpeg`.
- `catalog`: the scenes and the layers the course can use, from the library, the project and the course (which hides which), with what each one is, what it is built from and its props (type, required, maximum characters, on screen); and the atoms and molecules of the library, marking those the project or the course replaces. The descriptions and the help texts are in your language.

- `export`: the pieces of the video, apart, and its timeline, to retouch it by hand in an editor (DaVinci Resolve, Final Cut, Premiere), in `media/edit/<id>/` (ignored by git): each scene clean, without its layers or sound (`scenes/NN-<scene>.mp4`, exact to the frame); each layer alone with transparency (`layers/<layer>.mov`, ProRes 4444); the voice of each scene (`voices/`); the captions in `captions.srt`; and the timeline in `timeline.fcpxml` (FCPXML 1.10: the scenes in the main storyline, the layers connected above, the voices below, a marker on each scene; in DaVinci, File › Import › Timeline) and `timeline.otio` (OpenTimelineIO). The paths inside are absolute: the export is for this machine.

`voice`, `preview`, `render` and `export` are refused while the course is on hold. `preview`, `render` and `export` need the Remotion workspace (`coursekit setup --media`) and refuse a montage with errors (`coursekit video check`).

```
coursekit video new PWD U1-S2-M1
coursekit video check PWD U1-S2-M1
coursekit video voice PWD U1-S2-M1
coursekit video preview PWD U1-S2-M1
coursekit video render PWD U1-S2-M1
coursekit video catalog PWD
coursekit video gallery PWD
coursekit video gallery          # the project's
coursekit video gallery --serve  # the project's, live in the browser
coursekit video export PWD U1-S2-M1
```

### `coursekit voice`

Shows the voice-over providers available on this machine, or fixes the voice of the project, which every course without its own inherits, or the single voice of a course. A course never mixes voices. Who: both.

```
coursekit voice [--voice VOICE] [--speaker SPEAKER] [--character CHARACTER] {list,set,unset} [code] [{elevenlabs,azure,google,gemini,piper}]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `list`, `set`, `unset` | Show, fix, or take away the voice fixed. |
| `code` | course code or folder | The course. Without it, `set` and `unset` work on the voice of the project (`project.yaml › media.voice`) and `list` shows it. |
| `provider` | `elevenlabs`, `azure`, `google`, `gemini`, `piper` | Required by `set`. |
| `--voice VOICE` | provider voice id; default: the provider's voice variable in `.env`, then the language default | Voice to use. |
| `--speaker SPEAKER` | integer | Speaker of multi-speaker Piper voices. |
| `--character CHARACTER` | name (`set`) | Fix the voice of this character instead of the course voice: it must be of the provider of the course (exit code 1 otherwise) and needs `--voice` (or `--speaker` with Piper). Stored in `course.yaml › media.voices`. |

`list` prints one line per provider (`available` or `missing`, with a note) and, with a course, which voice it uses or what to do next. `set` writes `course.yaml › media.voice` (`provider`, `voice`, `speaker`), or with `--character` the voice of that character in `media.voices`, and warns, without failing, when the provider is not configured on this machine. Without a course, `set` writes `project.yaml › media.voice`: every course without a voice of its own uses it, and a course keeps its own until `unset` takes it away (`coursekit voice unset PWD`), after which it inherits the project's. `--character` needs a course. Exit code 2 when `set` lacks the provider, or has `--character` without a course.

```
coursekit voice set gemini                        # the voice of the project
coursekit voice unset PWD                         # the course inherits it
coursekit voice set PWD azure --voice es-ES-ElviraNeural
```

### `coursekit tts`

Produces the voice-over of a script. Who: agents (the media agent) and people.

```
coursekit tts [--course COURSE] [--engine {elevenlabs,azure,google,gemini,piper}] --in INPUT --out OUT [--voice VOICE] [--speaker SPEAKER] [--character CHARACTER] [--batch]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `--course COURSE` | course code or folder | Use the voice of that course (`course.yaml › media.voice`) and its language. |
| `--engine {elevenlabs,azure,google,gemini,piper}` | default: the course voice, or the only configured provider | Provider for this run. |
| `--in INPUT` | path (required) | Text file with the script. |
| `--out OUT` | path (required) | Audio file to write (`.mp3`). |
| `--voice VOICE` | text | Voice, overriding the course's. |
| `--speaker SPEAKER` | integer | Speaker of multi-speaker Piper voices. |
| `--character CHARACTER` | name | Use the voice of this character (`voice set --character`). With Piper and no voice of its own, the speakers of the voice take turns in the order of the cast of the story bible (a draft); with another provider and no voice of its own it fails, saying how to set it. |
| `--batch` | flag | Instead of voicing the script, put it in the queue of the Gemini batch of the course ([`coursekit tts-batch`](#coursekit-tts-batch)). It needs `--course`, the Gemini voice and an `--out` inside the project, and refuses `--engine`, `--voice` and `--speaker` (exit code 2): the batch uses the voice of the course. |

Fails with a message (exit code 1) when the provider is not configured, when several providers are available and none is chosen (use `coursekit voice set`), or when none is, when the `--in` file does not exist, when a program it needs (`ffmpeg`, `piper`) is not installed or fails (`<program> is not installed or not on the PATH (coursekit setup --media)`, `<program> failed (exit code N)`), and when the voice API answers with an error or cannot be reached (`<host> answered <status> <reason>: check the key, the region and the voice configured`, `could not reach <host>: <reason>`). ElevenLabs also writes a `.vtt` file (captions) next to the audio, with the name of `--out` and the extension `.vtt` (`u1.mp3` gives `u1.vtt`), from the character timestamps the API returns, and the timings of each word in `<name>.words.json` (`u1.words.json`); for the other providers use [`coursekit subtitles`](#coursekit-subtitles).

```
coursekit tts --course PWD --in media/scripts/u1-s2-m1.txt --out media/files/u1-s2-m1.mp3
```

### `coursekit tts-batch`

The batch of the Gemini voice: the narrations of a course sent together, at half the price, and collected hours later ([The batch of the Gemini voice](07-media.md#the-batch-of-the-gemini-voice)). Who: both (the handoff sends and collects it by itself).

```
coursekit tts-batch {list,send,status,collect} code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `list`, `send`, `status`, `collect` | See below. |
| `code` | course code or folder | Course. |

Actions:

- `list`: the job sent, if any, and each narration of the queue (`media/tts-batch.yaml`) with its kind (`tts`, `video`, `narrate`), its pieces and its state (`queued`, `sent`), and the error of the last attempt when it failed.
- `send`: uploads what is queued and creates one job. Creating a job is not idempotent (sending again would be paid twice), so it is refused (exit code 1) while one is under way; and with nothing queued. One model per job: narrations of another model stay for the next one.
- `status`: the state of the job (`pending`, `running`, `succeeded`, `failed`, `cancelled`, `expired`) and its counts.
- `collect`: when the job finished, downloads its results, writes each narration where it was asked for and finishes what it was for (a scene of a simulation becomes `produced`; a scene of a montage gets the timings of its words). What failed, or a job that expired, goes back to the queue, to be sent again; exit code 1 when something failed. While the job has not finished it says so and changes nothing.

Exit code 1 without `GEMINI_API_KEY`, or when the Gemini API answers with an error.

```
coursekit video voice PWD U1-S2-M1 --batch
coursekit tts-batch send PWD
coursekit tts-batch status PWD
coursekit tts-batch collect PWD
```

### `coursekit subtitles`

Aligns a known script with its audio and writes WebVTT captions (uses `stable-ts`, installed by `coursekit setup --media`). Who: agents (the media agent) and people.

```
coursekit subtitles --audio AUDIO --text TEXT --out OUT [--course COURSE] [--language LANGUAGE] [--model MODEL]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `--audio AUDIO` | path (required) | Audio file. |
| `--text TEXT` | path (required) | Script text file. |
| `--out OUT` | path (required) | `.vtt` file to write. |
| `--course COURSE` | course code or folder | Take the language from the course (overrides `--language`). |
| `--language LANGUAGE` | default `es` | Language of the audio. |
| `--model MODEL` | default `base` | Whisper model size used for the alignment. |

Next to `OUT` it also writes the timings of each word said, `<name>.words.json` (`{"words": [{"w", "start", "end"}]}`, seconds), which anchor a zoom or a layer of a video to a word ([The Screencast component](07-media.md#the-screencast-component)). Prints `wrote <OUT>`. Exit code 1, with a message, if `stable-ts` is not installed or fails (`<program> failed (exit code N)`), or if the audio or the text file does not exist.

```
coursekit subtitles --audio media/files/u1-s2-m1.mp3 --text media/scripts/u1-s2-m1.txt --out media/files/u1-s2-m1.vtt --course PWD
```

### `coursekit brand`

The brand material of the project (or of one course), ready for the agents: what you leave in `theme/branding/`, converted to Markdown with an index, and the fonts, logos and token files taken out where the resources can use them. It works like [`coursekit brief`](#coursekit-brief): you leave the material in a folder and run it. See [The brand material](07-media.md#the-brand-material). Who: both (`/define-theme` runs it).

```
coursekit brand [--refresh] [code]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder; optional | The brand of that course, in `courses/<CODE>/theme/branding/`, which wins over the project's. Without it, the project's `theme/branding/`. |
| `--refresh` | flag | Download the links and observe the websites again (by default only what is new). |

What it reads, in the brand folder (it creates `sources/`, `links.md` and `notes.md` the first time):

- `sources/`: the brand book (PDF, Word, PowerPoint…), token files (`.json`, a `.css` with custom properties), fonts (`.woff2`, `.ttf`, `.otf`, an `@font-face` stylesheet, their licence), logos (an image whose name has the word `logo`), icons (SVGs in a folder `icons/` or `glyphs/`), other images, and a brand kit (`.zip`) or the package of a design system (`.tgz`, as npm publishes it), of which only its fonts, icons, logos and token files are taken, never its code.
- `links.md`, in two parts. Under the first heading, the links whose **content** is read: a Storybook (recognised by its `index.json`) is read whole from its manifests (every page and every component with its props, stories and page) and the files its pages link to; the page of a package on npm (`https://www.npmjs.com/package/<name>`, or `…/v/<version>` for one version) is the package of the design system: its `.tgz` is downloaded from the registry to `packages/` (again only when its version changes) and opened as one left in `sources/`; any other website is downloaded as `coursekit brief` does. Under `# Websites to infer the style from` (`# Webs de las que inferir el estilo`), the links whose **style** is observed: the website is opened in the Chrome or Edge of the machine and its CSS variables, the computed styles of its body, headings, links, buttons and cards, its colours by area, its fonts, its logo and a screenshot are written down, as clues, never rules.
- Under `# Illustration sources` (`# Fuentes de ilustraciones`), the page of an author on Magnific whose illustrations fit the brand (`https://www.magnific.com/author/<name>`): with `MAGNIFIC_API_KEY` its author id is found, a few previews of its work are kept in `style/` and the source is written to `illustration-sources.json`, where [`coursekit media stock`](#coursekit-media) searches.
- `notes.md`: your indications on the brand.

What it writes: `text/` (the documents, the pages and the components as Markdown, the token files, what was observed), `fonts/fonts.css` with the fonts of the brand (a stylesheet left in `sources/` with its files; font files left alone, their family guessed from the name; and the Google Fonts the brand uses, which have an open licence, only the Latin alphabets), `logo/`, `icons/` (with `index.json`, each icon and the words it is found by, and `sheet.svg`, all of them in one drawing: [The icon set of the project](07-media.md#the-icon-set-of-the-project)), `tokens/`, the screenshots in `style/`, and `index.md`, which the agents read first. A font the brand uses whose files cannot be used (a font the website serves is not licensed to copy) is listed for you to provide. It prints what it found and, when fonts are missing, which. Exit code 1 when a link could not be read or a website observed; what worked is kept.

```
coursekit brand
coursekit brand PWD --refresh
```

### `coursekit theme`

Derives the design tokens of the theme (`tokens.json`, `tokens.css`) from the theme of the assembly platform (creator backend) or from the stylesheet of the project (html backend), says where they come from, and checks their contrast. The media (infographics, diagrams, simulations, videos) use these tokens so they look like the course. The tokens are never written by hand. Who: both (`/define-theme` runs it).

```
coursekit theme [--course COURSE] {tokens,check,import,show,roles,sample} [file]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `tokens`, `check`, `import`, `show`, `roles`, `sample` | See below. |
| `file` | path; required by `import` with the creator backend | Creator backend: the file with the saved result of the platform tool `get_theme` (the agent saves it to `.cache/theme/get_theme.json`). Html backend: the `.css` stylesheet of the project (for example `theme/maqueta.css`). The extension decides: a file ending in `.css` is read as a stylesheet, any other as a `get_theme` result. With the html backend the file may be left out: the tokens are then those of the base layout alone (the origin says `base layout`). |
| `--course COURSE` | course code or folder | Work on the own theme of that course (`courses/<CODE>/theme/`) instead of the project's (`theme/`). |

Where the tokens are: a course uses its own tokens when `courses/<CODE>/theme/tokens.json` exists, otherwise the project's `theme/tokens.json`. `tokens`, `check` and `show` apply that rule when given `--course`; `import --course` creates the course's own tokens. `coursekit theme show PWD` is accepted as a shortcut of `coursekit theme show --course PWD`.

Actions:

- `import FILE` with a `get_theme` result (creator backend): converts it into `tokens.json` and `tokens.css`, in the folder of the project or, with `--course`, of the course; the course also gets `slxd.theme_id` in its `course.yaml`. The colours `background`, `text`, `headings`, `accent`, `on-accent`, `link`, `correct`, `on-correct`, `wrong` and `on-wrong` come from the semantic colour roles of the theme, with palette references resolved. The tokens `text-muted`, `surface`, `highlight`, `line` and `accent-ink` do not exist in the platform and are derived from those colours (the muted text is kept at least 4.5:1 on the background). The fonts (`font.family`, `font.headings`, `font.ui`) come from the font assignments, and `size-base` and `line-height` from the base size and line height. `radius`, `space` and `shadow` are package defaults, because the platform has none. `tokens.json` records where everything comes from in `origin`. It prints the file written, the notes as `WARNING` lines (a font included in the platform that is used by its name, a colour role that could not be resolved, a dark mode) and the contrast of each pair. A pair below its minimum does not fail the import: the output tells you to fix the colour in the platform with `update_theme` and import again, never to edit the tokens by hand.
- `import FILE` with a `.css` file (html backend): the tokens are derived from the CSS variables of the base layout of the package with that file over it, so the stylesheet only needs to declare what it changes. The variables read are `--color-<name>` (each one becomes `color.<name>`: `background`, `text`, `text-muted`, `headings`, `accent`, `accent-ink`, `on-accent`, `link`, `surface`, `surface-highlight`, `border`, `correct`, `wrong`, `correct-ink`, `wrong-ink` and any other you add), `--font-family`, `--font-family-headings` and `--font-family-ui` (`font.family`, `font.headings`, `font.ui`), `--font-size-base`, `--line-height`, `--radius`, `--space-<name>` and `--shadow-<name>`. A `var(--x)` reference is resolved with the values of the base layout and of the file (`--color-headings: var(--color-text)` takes the text colour); the last declaration of a variable wins wherever it is in the file, and comments are ignored. `tokens.json` records in `origin`: `source: css`, `file` (the name of the stylesheet), `sha256` (the first 12 characters of the hash of the file), `imported_at` and `notes`; there is no theme id, so the course does not get `slxd.theme_id`. It prints `tokens written to <path> from the CSS variables of <file> (over the base layout of the package) and tokens.css next to it`, one `WARNING` per colour that is not a plain value (a gradient or a `color-mix()`, for example: it is kept as written and left out of the contrast check) and the contrast of each pair. A pair below its minimum does not fail the import either; the hint it prints says to fix the colour in the stylesheet and import it again.
- `import` also applies what the project fixes in `project.yaml › theme` (and, for the own tokens of a course, its `course.yaml › theme`): `roles` (a colour role taken from a colour of the palette of the theme, another role or a hex, instead of being derived), `radius` and `shadow`; they are recorded in `origin.set`. A name that is not in the palette stops the import with the list of the palette. See [Colours of the brand for the roles](07-media.md#colours-of-the-brand-for-the-roles).
- `roles`: each colour role of the tokens in force, its value (with the name of the palette colour it matches), where it comes from (the theme, derived by coursekit, fixed by the project) and where it is seen in the media; then the palette of the theme. It is what a person reads to choose the colour of a role, and what the agent quotes when it asks.
- `tokens`: rewrites `tokens.css` from the `tokens.json` that applies: `:root` custom properties and the base classes for simulations. Do not edit the CSS by hand.
- `sample`: prints a job aid with sample text (in the content language of the project, or of the course with `--course`) with the job aid template in force (`theme/templates/job-aid.html` of the course, else of the project, else the one of coursekit), the tokens and the fonts of the brand, to `theme/branding/samples/job-aid.pdf` (of the course with `--course`). It is what a person opens to adjust the template while the theme is defined. Needs a Chrome, Chromium or Edge; exit code 1 without one, or with a wrong `media › job_aid`. See [Job aids](07-media.md#job-aids).
- `check`: prints the WCAG contrast of the colour pairs the media and components use, one line per pair, `ok` or `FAIL`.
- `show`: prints which tokens apply (`project tokens: theme/tokens.json` or `tokens of the course: courses/<CODE>/theme/tokens.json`) and their state: missing (it says to define the theme with `/define-theme`), written by hand (not derived; it says to import them), or derived. A theme of the platform shows `origin: platform theme 'ACME training' (<theme id>, version 3), imported on <date>`; a stylesheet shows `origin: CSS variables of maqueta.css (fingerprint <12 characters>), imported on <date>`. The agents read the theme id of the first form to link the theme to the contents with `set_content_theme`. Tokens derived from a stylesheet count as derived for [the media guard](07-media.md#the-media-guard) and for `coursekit doctor`.

Exit codes: `0` on success (`show` too, whatever the state). `2` when `import` has no `FILE`. `1`, with a message, when the file does not exist or (not being a `.css`) is not a `get_theme` result, when the course does not exist, when the tokens are missing or not a valid JSON (`tokens`, `check`), and when `check` finds a pair below its minimum (4.5 for text, 3.0 for the accent on the background). See [Theme tokens](07-media.md#theme-tokens) for the format of the tokens, what is derived and the limits.

```
coursekit theme import .cache/theme/get_theme.json
coursekit theme import .cache/theme/get_theme.json --course PWD
coursekit theme import theme/maqueta.css
coursekit theme show --course PWD
coursekit theme check
coursekit theme roles
```

### `coursekit capture`

The real captures of an application for the resources that show a real interface (`depicts: interface`, recipes `screenshot` and `screen-recording`, and `asciinema` in the terminal): the profiles of the web applications, the permission to capture, the server through which an agent drives a web application, a window or a terminal of its own and captures it with the personal data already replaced, the stages a terminal capture is recorded in, and the covering of the personal data of a capture or a recording a person provided. A window of a desktop program works on macOS, Windows and Linux with X11 (Windows and Linux are not yet tested on real machines). Who: people (`login`, `logout`, `allow`, `revoke`, `approve` and `reject` are denied to the agents); `profiles`, `redact`, `review`, `replay`, `stage` and `serve`: both (`serve` is started by the AI tool).

```
coursekit capture [--mode {browser,desktop,terminal,all}] [--profile PROFILE] [--window WINDOW] [--minutes MINUTES] [--file FILE] [--note NOTE] [--mask MASK] [--prepare PREPARE] [--part PART] {login,logout,profiles,allow,revoke,redact,review,approve,reject,serve,replay,stage,plan} [target] [ids ...]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `login`, `logout`, `profiles`, `allow`, `revoke`, `redact`, `review`, `approve`, `reject`, `serve`, `replay`, `stage`, `plan` | See below. |
| `target` | profile name or course code | `login` and `logout`: the profile; the other actions: the course. `allow` and `revoke` without it: the permission of the whole project. |
| `ids` | resource ids | `allow`: the resources that may be captured (without ids, every resource of the course that shows an interface). `redact`, `review`, `approve`, `reject` and `replay`: the one resource. `stage`: the name of the stage. |
| `--mode MODE` | `browser`, `desktop`, `terminal`, `all`; can be repeated | `allow`: a web application opened in a browser (`browser`), a window of a program of the machine (`desktop`), a shell of its own in a stage of the course (`terminal`, macOS and Linux) or every mode of `capture.yaml › modes` (`all`; the terminal is left out where it does not work). Required. Each one must be in `capture.yaml › modes`. |
| `--profile PROFILE` | profile name | `allow` in browser mode: the only profile it opens with (it must have a session). Without it, the one the `capture` block of the brief says (`profile: NAME`), or the only profile of `capture.yaml`. |
| `--window WINDOW` | window name | `allow` in desktop mode: the only window that may be captured and driven. Without it, the one the `capture` block of the brief says (`window: NAME`). |
| `--minutes MINUTES` | number; default `capture.yaml › grant_minutes` | `allow`: how long the permission lasts, in minutes; `0`, until it is revoked. |
| `--file FILE` | path; default `media/recordings/<id>.*` | `redact`: the capture (`.png`, `.jpg`, `.webp`) or the recording (`.mp4`, `.mov`, `.webm`, `.mkv`) the person provided. |
| `--note NOTE` | text | `reject`: what was left to cover or what is wrong. |
| `--mask MASK` | text; can be repeated | `reject`: a text to always cover in this resource from now on. |
| `--prepare PREPARE` | command; can be repeated | `stage`: one more command run in the stage after its `setup`. |
| `--part PART` | name | `replay`: the part of a recording made in several (a terminal and a browser): its steps are those of `parts › PART` of the `capture` block and its files `<id>-<part>.*`. |

Nothing works until the project turns it on (`enabled: true` in `config/capture.yaml`, see [`capture`](04-configuration.md#capture-real-captures-of-an-application)). Actions:

- `login PROFILE`: opens the Chrome, Edge or Chromium of the machine, visible, with a browser profile of its own kept in the per-machine store (`capture/<project>/profiles/<name>/`, readable only by its owner), on the `start_url` of the profile. The person logs in (single sign-on and a second factor included) and closes the browser; the session stays in the profile. coursekit never sees or stores the password, and every project has its own profiles. It needs the `capture` extra of the package (`uv tool install "slxd-coursekit[capture]"`); no browser is downloaded.
- `logout PROFILE`: deletes the profile and its session.
- A profile with `login: false` opens a site that needs no account: there is no `login`, and `allow` does not ask for a session. The profile `course` is built in: it records the course itself (a video of how the course is navigated, a demo for the client), with no login and no data of anyone. The `capture` block of the brief says `start: unit:N` (optionally followed by a path): with the html backend, the package of unit N (`assembly/html/unit-NN/`, built with `coursekit assemble build`) is served on this machine (`127.0.0.1`, a free port, only while the session lasts); with creator, the session opens the review link of unit N (the one the assembly agent creates and `coursekit client` uses), and its domain is the only one allowed. If the review page shows comments with names, they are replaced like any personal data; better hide that panel with a `selector` of the `mask` of the block.
- `plan`: what the captures of a course need, before the media step: the resources that show (or, by what their placeholder says, will show) a real application and have no real material yet, whether capture is on, the permission in force and what the media agent can capture with it, and the profiles that need a person to log in, each with the command to run. `coursekit status CODE` reminds it while a course has such resources and no permission, and the handoff prints it when it reaches the media step without one. In a capture session, `save_shot` with the `asset_id` of another capture of the course (recipe `screenshot`, allowed, its script approved) saves the screen as that one's: one walk through the application takes the captures of a whole unit.
- `profiles`: lists the profiles of `capture.yaml › profiles` with the label of their account, where they start and whether they have a session (and since when); a session whose profile is no longer configured is listed too, so it can be deleted.
- `allow [CODE [ID…]]`: gives the permission to capture, signed with the identity of the `.env`, until it expires. Without a code it is the permission of the whole project: every course may be captured in its modes. With a code, it is the permission of that course (all its resources that show an interface, or those of the ids), and it extends the one of the project: a resource may be captured in the modes of both, and in a mode both give, the course's wins. A permission names its modes (`--mode`, which can be repeated, or `all`) and, if it wants to fix them, the profile or the window. A new permission replaces the one that scope had (the project's or that course's). A resource that does not show an interface is refused. A session uses the mode the `capture` block of its brief says (`mode:`); without it, a terminal demo goes to the terminal and a resource with one mode in force uses it.
- `revoke [CODE]`: takes back the permission of the course, or of the whole project without a code, before it expires (the other one stays).
- `stage CODE NAME [--prepare "…"]`: mounts the stage `NAME` of the course from scratch, to look at it or try it before a session: it copies its `files/` to `<home>/<folder>/<NAME>`, runs its `setup` and each `--prepare`, and says where it is. It runs the commands of the stage, so it needs a permission in terminal mode in force. See [Terminal captures and stages](07-media.md#terminal-captures-and-stages).
- `serve`: the MCP server of capture, over stdio; the AI tool starts it (`coursekit agents` registers it when capture is on, see [The capture MCP server](05-agents.md#the-capture-mcp-server)). The agent starts a session for a resource with a permission in force and a recipe `screenshot` or `screen-recording`. With `--mode browser`, the browser of the machine opens, visible, with the profile, on the `start` of the `capture` block of the brief or the `start_url` of the profile. Before the page is shown, every text on screen (texts, the `title`, `placeholder` and `alt` attributes, the title of the tab, open and closed shadow DOM, what appears later) has its personal data replaced with invented data of the course language; fields and editable areas are blurred, never changed (a Save would send the invented data to the real application); photos and avatars, and the `redact › selectors` and the `selector` of the `mask` of the brief, are blurred; with `redact › pixel_check`, every screen is also read on the pixels and what is still there is covered. What is not text in the page (an image, a `canvas`, an embedded PDF or video) is not replaced: it is blurred when it is a photo or an avatar, and otherwise only `pixel_check` and the review of a person reach it. The agent sees the screen at most `screenshot › max_edge` pixels wide or tall, and its coordinates are in that space. Navigation outside `allow_domains` is blocked; typing into a password or a one-time-code field is refused; the permission is checked before every action, and the session ends when it expires or is taken back, or when the browser lands on the `login_url` of the profile (a person logs in again). `save_shot` saves `media/recordings/<id>.png`; `session_end` writes the steps in the `capture` block of `media/scripts/<id>.md` (the target of each click by role and name, so it can be repeated) and leaves the capture `captured`, waiting for a person (`review`, `approve`). The session records no video: the model thinks between actions, and the video would be full of pauses; `replay` records it.
  With `--mode desktop`, the session finds the window of the permission among those on screen, by the name of the program or the title of the window (exactly one program must match; otherwise it lists the windows there are). There is no page to clean, so an OCR is required: every screen is read on the pixels and its personal data covered before the agent sees it, whatever `pixel_check` says. The agent sees only the area of that window, with the program brought to the front and any window of another program over it painted out (on macOS and Windows; on X11 they are not known, so the program is only brought to the front); a click, a drag or a scroll goes to the system only when what is under the pointer belongs to that program (its menus and dialogs included); typing into a password field is refused: on macOS a secure text field or a field whose name says it is a password or a code (and when the focused field cannot be known, too); on Windows a classic edit box with the password style (in other kinds of programs it cannot be known, and typing is not refused); on X11 it cannot be known. `navigate` does not exist there. What each system needs: on macOS, two permissions for the terminal that runs coursekit (System Settings › Privacy & Security: Screen Recording and Accessibility); on Windows, nothing; on Linux, an X11 session (Wayland does not let one program drive another: it is refused) and the `xdotool` program. `coursekit doctor` says what is missing.
  With `--mode terminal`, the session is a shell of its own (`bash` in a pseudo-terminal, no window of the person) started in the stage that the `capture` block of the brief names (`stage: NAME`, mounted from scratch with its `setup` and the `prepare` of the block), of the size of `terminal: {cols, rows}` of the block or of `capture.yaml › terminal`. Its output is covered in the text before anything else sees it: the personal data of `redact`, and also the user, the path of the home folder, the name of the machine, the name and email of git and the values of the variables whose name says key, token, secret or password. The agent reads the screen as text (`read_screen`), sees it drawn (`screenshot`), types (`type`, letter by letter), presses keys (`key`: Enter, Tab, Escape, the arrows, ctrl+c…), waits for a text (`wait_for`) and marks a detail the narration names (`point_text`: the box of its text or, with `until`, of the lines down to another text, and the `shape` of its mark; or `mark`, a box of the screenshot); there is no pointer, and typing is refused when the line of the cursor asks for a password or a token. The session is recorded as it goes (asciicast v2): `session_end` cuts it to the stretches between `record_start` and `record_stop` (without them, the whole session; what came before is played at once), shortens the pauses to `terminal.idle_limit` and writes `media/recordings/<id>.cast` (recipe `asciinema`), `<id>.mp4` drawn frame by frame with its `<id>.events.json` (recipe `screen-recording`) or `<id>.png` (recipe `screenshot`, also with `save_shot`). Every screen of the recording is read again, and what still looks like personal data is a warning of the review. The waits of the program (a stretch where only a few cells change, `terminal.busy_cells`, and nothing was typed: a spinner, a counter, a model thinking) are sped up to last `terminal.busy_limit` seconds, every frame kept; what is typed keeps the pace of a person. `chapter` puts a marker in the `.cast` with a title: the player can stop there (`pauseOnMarkers`), for a demo that goes step by step. A recording made in several parts (a terminal and then a browser) takes one session per part: `session_start` with `part`, its settings in `parts: {<part>: …}` of the block, its files `<id>-<part>.*`, and the manifest keeps the file of each (`capture.parts`). It needs the `capture` extra (the emulator `pyte`) and a monospaced font (`terminal.font`, or the first one found); not on Windows.
- `replay CODE ID`: repeats the steps of the `capture` block of the brief without a model, in the same clean browser, at the pace of a person (`capture.yaml › replay`: a pause after each step, the pointer travelling to each target, the text typed letter by letter) and with a visible pointer and a ring on each click. The video of the browser is its screencast, which does not show the native drop-down lists nor the suggestions of autocomplete: choose a step that does not depend on them, or show the result. It needs the same permission as a session. A step names its target by role and name, by label or by text, and a step written by a session also has its position: the name is tried first, so a new version of the application that moved a button is still repeated, and the position is the fallback. The stretches between `record: start` and `record: stop` (or until the end) are recorded with the screencast of the browser and joined into `media/recordings/<id>.mp4` (it needs ffmpeg); with `redact › pixel_check` the video is also covered on the pixels. A `shot` step saves `media/recordings/<id>.png`. The result waits for a person, as any capture. A step it cannot find stops it, with its number, so the block can be fixed. Next to the video it writes `media/recordings/<id>.events.json`: when (seconds from the start of the video) and where (fractions of the screen) each click and each `point` happened, with its label, so a zoom of the video never guesses a coordinate ([The Screencast component](07-media.md#the-screencast-component)). A `point` step (`{point: {label: …, note: …}}`, or `point` in a session) marks a place of the screen without touching it, for what the narration will name. The steps it knows: `click` and `fill` (`{label: …, value: …}`), `point`, `move`, `drag`, `scroll`, `type`, `key`, `wait`, `navigate`, `shot` and `record`. On the desktop the targets go by their position inside the window, the video is the area of the window recorded with ffmpeg (`avfoundation` on macOS, where the window must be entirely on the main screen; `gdigrab` on Windows; `x11grab` on Linux), with the pointer of the system, and it is always covered on the pixels: if it cannot be, the video is deleted and the replay fails. A terminal session is not replayed: it is recorded while it happens (start another one).
- `redact CODE ID`: covers the personal data of the capture or the recording a person provided. The original leaves the project at once (it is kept in the store, `capture/<project>/raw/`, to cover it again after a rejection, and deleted when approved or after `raw › keep_days`); the covered one goes to `media/recordings/<id>.png` (an image) or `<id>.mp4` (a video). The text is read (OCR, see [`capture`](04-configuration.md#capture-real-captures-of-an-application)), every stretch with the shape of a kind of `redact › patterns`, a person's name or an `extra_terms` is covered, and so are the faces; a video is read `video_fps` times a second and what one reading finds stays covered until the next one. The resource gets `capture.state: captured` in the manifest, and `coursekit media set --status produced` refuses it until a person approves it. If the original was already committed to git, it says so: it leaves the project, but not the history. A rejected capture is covered again from the original, with the texts of `--mask`.
- `review CODE [ID]`: without an id, the path of one page with every capture of the course (`.cache/capture/<CODE>/index.html`): a few frames of each, its state and who approved it (a person, or the handoff with no one looking), what was covered and its warnings, with a link to its sheet; the handoff writes it when it approved captures. With an id, the path of the review sheet of that one (`.cache/capture/<CODE>/<id>/review.html`): every reading, covered, with a frame around what was covered, the kinds found and what could not be checked (the faces, when the `capture` extra is missing). It never holds the real values.
- `approve CODE ID`: a person approves the covered capture, signed with the identity of the `.env`; the original is deleted and `/produce-media` can compose the resource.
- `reject CODE ID --note "…" [--mask "…"]`: a person rejects it, saying what is missing (`--note`) or what to cover (`--mask`, at least one of the two); then `redact` covers it again.

Covering on the pixels finds what has the shape of personal data, not everything: a name the lists do not know, a number with a shape of its own (add it to `patterns`) or text inside a photo may be missed, so the review of a person is not optional. Use an account or an environment of tests with invented data: covering is a safety net, not the main measure. Exit codes: `0` on success; `2` when `target`, `--mode` or the resource is missing; `1`, with a message, when capture is off, the profile is not configured or has no session, the mode is not allowed, a resource does not show an interface, there is no recording or no OCR, the capture is not waiting for a review, or there is no identity.

```
coursekit capture login acme-admin
coursekit capture allow PWD U1-S2-M1 --mode browser --profile acme-admin --minutes 30
coursekit capture allow PWD --mode desktop --window "Password Manager"
coursekit capture allow PWD U1-S1-M1 --mode browser --profile course
coursekit capture revoke PWD
coursekit capture redact PWD U1-S2-M1
coursekit capture review PWD U1-S2-M1
coursekit capture reject PWD U1-S2-M1 --note "the account number in the header" --mask "ACME-0042"
coursekit capture approve PWD U1-S2-M1
coursekit capture replay PWD U1-S2-M1
coursekit capture allow --mode all --minutes 0
coursekit capture allow PWD --mode terminal --minutes 0
coursekit capture revoke
coursekit capture review PWD
coursekit capture replay PWD U1-S2-M1 --part browser
coursekit capture stage PWD password-vault --prepare "rm -f notes.txt"
```

## Assembly and delivery

### `coursekit assemble`

Assembles a unit with the backend of its course (`project.yaml › assembly.backend`, or `course.yaml › assembly.backend` for one course; `coursekit status CODE` prints which one). With the creator backend it plans, compares and records the assembly in slxd creator: the assembly agent applies the plan with the MCP and records the resulting ids here, so later edits become minimal operations. With the html backend it builds the unit as a SCORM package, with no platform in between. Refused while the course is on hold. Who: agents (the assembly agent) and people.

```
coursekit assemble [--unit UNIT] [--version VERSION] [--no-check] [--browser BROWSER] [--lesson LESSON] [--lesson-id LESSON_ID]
                   [--brick-ids BRICK_IDS] [--brick-ids-file BRICK_IDS_FILE] [--keep-ids] [--replace-id REPLACE_ID] [--content] [--content-id CONTENT_ID]
                   [--preview PREVIEW] [--review REVIEW]
                   {plan,diff,applied,checked,link,build,check} code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `plan`, `diff`, `applied`, `checked`, `link`, `build`, `check` | `plan`, `diff`, `applied`, `checked` and `link` are the creator backend's; `build` and `check` are the html backend's. See below. |
| `code` | course code or folder | Course. |
| `--unit UNIT` | unit number | Unit to assemble. Required by `plan`, `diff`, `applied`, `checked` and `link` (exit code 2 without it); optional for `build` and `check`, which without it take every unit. Exit code 1 if the unit does not exist. |
| `--version VERSION` | text, for example `1.0` (`build`) | Version of the package. With it, `build` also plays the unit (`check`) and, if it has no errors, writes the zip in `courses/<CODE>/delivery/`; without it, only the preview. |
| `--no-check` | flag (`build`) | With `--version`, write the zip without playing the unit first. |
| `--browser BROWSER` | path to the executable (`build`, `check`) | The browser the unit is played with; by default the installed Google Chrome, else Microsoft Edge. |
| `--lesson LESSON` | lesson key from the plan (`applied`) | Lesson to record. |
| `--lesson-id LESSON_ID` | creator lesson id (`applied`) | Id of that lesson in creator. |
| `--brick-ids BRICK_IDS` | comma-separated ids; default empty (`applied`) | Brick ids in plan order; their number must equal the bricks of the lesson. |
| `--brick-ids-file BRICK_IDS_FILE` | path (`applied`) | A file with the brick ids (separated by commas, spaces or lines) instead of `--brick-ids`, when the list is too long for the command line. |
| `--keep-ids` | flag (`applied`) | Keeps the brick ids already recorded for the lesson, in their positions, and takes the new hashes from the plan: for when bricks were only updated in place (`update_brick` keeps their ids). It needs the same number of bricks as the plan and, without `--lesson-id`, keeps the recorded one. |
| `--replace-id REPLACE_ID` | `OLD=NEW`, comma-separated (`applied`, with `--keep-ids`) | The new id of a brick that was deleted and added again. |
| `--content` | flag (`applied`) | Record the content title as applied (after renaming the content in creator) instead of a lesson. |
| `--content-id CONTENT_ID` | creator content id (`link`) | Id of the unit's content in creator. |
| `--preview PREVIEW` | URL (`link`) | Live preview link of the unit, without comments. |
| `--review REVIEW` | URL (`link`) | Review link of the unit: the one where the client comments. |

`link` needs at least one of `--content-id`, `--preview` and `--review` (exit code 2 without any).

Each backend refuses the actions of the other, with exit code 1 and before the unit is read:

```
PWD is assembled with the html backend: `plan` is for the creator backend; use `coursekit assemble build`
PWD is assembled with the 'creator' backend: `build` is for the html backend (project.yaml › assembly.backend or course.yaml › assembly.backend)
```

The first is the answer to `plan`, `diff`, `applied` or `link` on a course of the html backend; the second, to `build` on a course of the creator backend.

Actions of the creator backend:

- `plan`: converts `content.md` and `assessment.md` into the plan of lessons and bricks and writes `courses/<CODE>/assembly/unit-NN.plan.json`. The same Markdown always gives the same plan. Prints warnings and errors and `plan assembly/unit-NN.plan.json: N lessons, M bricks (types)`. With errors it writes nothing and exits with code 1. The keys and words of the directives are those of the course language (`question:` in an English course, `pregunta:` in a Spanish one); a key of the other language is an error that names its language and lists the valid keys ([08-assembly.md](08-assembly.md#what-the-plan-contains)).
- `diff`: prints, as JSON, the operations that bring creator in line with the plan: per lesson `create`, `update`, `unchanged` or `delete`, with the `add`, `update`, `delete`, `rename_lesson` and `update_quiz` operations. Needs the plan.
- `applied`: records what is now in creator (`unit-NN.applied.json`): a lesson with `--lesson`, `--lesson-id` and `--brick-ids`, or the content title with `--content`. Exit code 2 when `--lesson` and `--lesson-id` are missing and `--content` is not given. When every unit is in sync with its plan and the course is in `media`, the course moves to `assembly`. `assembly/*.json` (`unit-NN.plan.json`, `unit-NN.applied.json`) are written by `coursekit assemble` and are never edited by hand: the generated permissions for Claude Code deny editing them.
- `checked`: records that the closing checks of the assembly (accessibility, text against the `.md`, snapshot, links and review version) were done on what is in creator now, in `unit-NN.applied.json`. Exit code 1 while what is recorded does not match the plan. Any later `applied` that changes the recorded bricks makes the checks pending again. `coursekit handoff` does not deliver a unit whose checks are pending: it runs the assembly agent for the closing alone (an assembly that stopped before it, or one recorded by hand). Like `applied`, it moves a course in `media` to `assembly` when every unit is in sync, which is how a reopened course with nothing to apply gets there.
- `link`: stores the creator content id in `course.yaml › units[N].content_id`, and the preview and review links in `course.yaml › units[N].links` (`preview`, `review`). The links survive [`coursekit sync`](#coursekit-sync) and feed the client's review (`coursekit client send`) and the catalog. Each option given replaces the previous value; the ones not given are kept.

Actions of the html backend:

- `build`: builds each unit (the one in `--unit`, or every unit in order) into `courses/<CODE>/assembly/html/unit-NN/`, a folder that opens from the disk in a browser (`index.html`, `assets/styles.css`, the bundled player `assets/player.js`, the produced media in `media/` and `imsmanifest.xml`). The folder is rebuilt from scratch every time and the project `.gitignore` ignores it (`courses/*/assembly/html/`). The content is the same `content.md` and `assessment.md` the creator backend reads, converted to the same plan, with the media that are `produced` (or `uploaded`) copied into the package. The styles are the base layout of the package, the tokens of the course, `theme/maqueta.css`, `courses/<CODE>/theme/maqueta.css` and `components/*.css`; the player bundles `components/*.js` of the project ([04-configuration.md](04-configuration.md#files-of-the-html-backend)). The SCORM standard comes from `delivery.yaml › export.standard` and the quiz settings (passing score, attempts) from the course. With `--version X.Y` it also writes the zip `courses/<CODE>/delivery/<name from delivery.yaml › file_name>` (for example `PWD-U01-v1.0-scorm12.zip`, the name `coursekit delivery name` prints), with `imsmanifest.xml` first at its root, ready for `coursekit delivery add`. The first build prepares the builder (`npm install` of `@studiolxd/scorm` and `esbuild` in the store) if `coursekit setup` has not done it yet. When every unit of the course has been built and the course is in `media`, it moves to `assembly` and prints `every unit is built: the course moves to assembly`.

- `check`: plays each built unit (the one in `--unit`, or every unit; a unit not built yet is built first) as a learner would on a platform and reports what does not work. Without a browser it only checks that every file the page and its styles point to is in the package. With one (the installed Chrome or Edge, driven headless by Playwright; the first time it prepares the checker, `npm install` of `playwright-core` and `axe-core` in the store) it plays the unit inside the page of [`coursekit preview`](#coursekit-preview), whose simulated LMS refuses what a strict platform would refuse, and checks: no errors in the console and no file that fails to load; every lesson through axe (violations `critical` and `serious` are errors, the rest warnings); each test, answered right and after the best path of its scored simulations, sends the score it should to the SCORM; in a unit without a test, its scored simulations give the unit the score they should; every path of every simulation (those of [`coursekit paths`](#coursekit-paths)) can be played and ends where it should with its points; after each path the adaptive blocks show the branch their condition asks for; no value is refused by the LMS; the saved state fits in the standard (a warning from 80 % of it); and, on exiting and coming back, the unit resumes where it was. Prints the errors (`ERROR …`) and warnings (`WARNING …`) and `unit N: L lessons, T test(s), S simulation(s) and P path(s) played — E error(s), W warning(s)`; without a browser, `unit N: only the files checked — …` and a warning that says why. See [Checking the package](08-assembly.md#checking-the-package).

Output of `build`, per unit: the warnings (`WARNING …`: for example a produced asset whose file does not exist, or the image of a labelled graphic that is not produced yet; a placeholder without a produced file stays in the page as a visible note), then `unit N: F files in courses/<CODE>/assembly/html/unit-NN` and either `package <name> (<size>)` with `--version` or `preview: coursekit preview <CODE> (with a simulated LMS), or open courses/<CODE>/assembly/html/unit-NN/index.html in the browser` without it. Opened from the disk, without an LMS, the folder keeps the learner's state only in memory: [`coursekit preview`](#coursekit-preview) plays it with a simulated LMS.

`build` stops at the first unit that cannot be built (exit code 1, the problems on stderr after `coursekit:`, one per line) and nothing is packaged for it. The problems are:

- The errors of the plan, the same `coursekit assemble plan` gives (a directive key in the wrong language, a question without options, and so on).
- `<lesson>: <BRICK>: this component is not available in the html backend`, for a directive of the project's registry the backend cannot render (a brick added for creator only). `coursekit verify` reports the same.
- `the package does not contain N word(s) of the content: …`: the build compares the words the learner reads in `content.md` and `assessment.md` with the words of the page, and a line the format does not render (for example a question without its `question:` key) shows up here. Fix the Markdown, never the output.
- ``the builder could not be prepared (npm install of @studiolxd/scorm and esbuild): check Node and npm with `coursekit doctor` ``, when `npm` is missing or the install fails.
- `esbuild failed to bundle the player: …`, with the first part of the output of esbuild (for example an error in a file of `components/*.js`).

With `--version`, `build` runs `check` on the unit before writing the zip (unless `--no-check`): with errors it prints them and `the check found errors: the package is not written (fix them, or --no-check to write it anyway)`, writes no zip for that unit and the exit code is 1. If the unit cannot be played (no browser), the warning says so and the zip is written.

Exit codes: `0` when every unit was built (and, with `check` or `--version`, passed the check); `1` for the problems above, for a check with errors, for a unit that does not exist, for an action refused by the backend or for a course on hold; `2` for `plan`, `diff`, `applied` or `link` without `--unit`, and for `applied` or `link` without their options.

```
coursekit assemble plan PWD --unit 1
coursekit assemble build PWD --unit 1
coursekit assemble build PWD --version 1.0
```

### `coursekit preview`

Plays the units of a course with the html backend as a learner would on a platform, with a simulated LMS. Who: both (the person who builds the package and the reviewer). See [Preview with a simulated LMS](08-assembly.md#preview-with-a-simulated-lms).

```
coursekit preview [--unit UNIT] [--build] [--port PORT] [--no-open] code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code or folder | Course to play. |
| `--unit UNIT` | number; default: the first unit | The unit that opens first; if it is not built, it is built. |
| `--build` | flag | Build the units first: every one, or the one of `--unit`. |
| `--port PORT` | number; default: `8765` | Local port of the server (`127.0.0.1`); if it is taken, a free one. |
| `--no-open` | flag | Do not open the browser: only print the address. |

Prints `preview at http://127.0.0.1:8765/` and keeps serving until Ctrl+C. Exit codes: `0` when stopped; `1` for a course with the creator backend (use the creator preview), a unit that does not exist or a build that fails.

```
coursekit preview PWD --unit 2
```

### `coursekit directives`

Compares the directive registry (`coursekit config directives`) with the creator brick catalog. Use it to find out whether creator added or removed brick types. Who: agents (the assembly agent, via `/sync-directives`) and people.

```
coursekit directives {check} file
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `check` | The only action. |
| `file` | path | JSON saved from the creator tool `list_brick_types` (for example `.cache/list_brick_types.json`). |

Prints `NEW <brick> [category] <when to use>` for each creator brick that is neither a directive nor listed in `not_directives`, and `REMOVED <brick> ...` for each registry entry whose brick no longer exists. Prints `ok: the directive registry matches creator (N bricks)` and exits with 0 when there are no differences; otherwise exit code 1. If `FILE` does not exist or is not a `list_brick_types` result, it stops with a message and exit code 1.

```
coursekit directives check .cache/list_brick_types.json
```

### `coursekit delivery`

Checks that a course can be delivered, records a delivered SCORM package in `course.yaml › deliveries`, or prints the file name a package must have. Who: agents (the assembly agent) and people.

```
coursekit delivery [--file FILE] [--job JOB] [--snapshot SNAPSHOT] [--unit UNIT] [--version VERSION] [--url URL] {add,name,check,download,questions} code
```

| Argument | Values / default | Meaning |
|---|---|---|
| `action` | `add`, `name`, `check`, `download`, `questions` | Record a package, print the expected file name, check that the course can be delivered, download an exported package, or write and record the question bank of the tests. |
| `code` | course code or folder | Course. |
| `--unit UNIT` | unit number (required by `add` and `name`) | Unit of the package. |
| `--version VERSION` | text (required by `add`, `name` and `questions`), for example `1.0` | Delivery version. |
| `--file FILE` | path (`add`) | The downloaded `.zip`; a relative path is taken from the current folder. It must be directly inside `courses/<CODE>/delivery/`. Exit code 2 without it. |
| `--job JOB` | text (`add`) | Id of the creator export job. Not used with the html backend. |
| `--snapshot SNAPSHOT` | text (`add`) | Id of the creator snapshot the package was exported from. Not used with the html backend. |
| `--url URL` | `https://` address (`download`, `questions`) | The `downloadUrl` of the export job. `download` exits with code 2 without it. |

With the html backend the package is not exported from a platform: `coursekit assemble build CODE --unit N --version X.Y` writes it in `courses/<CODE>/delivery/` with the name that `name` prints, and `add` records it without `--job` or `--snapshot`.

`check` prints that the course can be delivered, or refuses with the reason (exit code 1); when the course is in a status where delivery does not normally start (for example `media`) it prints a warning instead and exits with 0. `name` and `add` refuse in the same cases, before doing anything: the course is on hold, or the client's review is required and not approved. `add` and `name` without `--unit` or `--version` exit with code 2.

The client's review is required when `delivery.yaml › client_review.required` is `true` (default `false`; it can be overridden for the whole project in `config/delivery.yaml` and per course in `course.yaml › delivery`). Then the course needs at least one round in `course.yaml › client_review` and the last one must be `approved` or `skipped`; the message says whether no round was opened, the client asked for changes, or the client has not answered yet. See [`coursekit client`](#coursekit-client).

`download` saves the package of an export job (its `downloadUrl`, an `https://` address that expires) as `courses/<CODE>/delivery/<name>`, with the name `name` prints, checks that it is a valid zip with `imsmanifest.xml` at its root and prints its path, ready for `add`; a failed or invalid download leaves no file. It exists so that the assembly agent does not need `curl`, which a session without an interface cannot run. It refuses in the same cases as `name` and `add`.

`name` builds the name from `delivery › file_name` (default `{code}-U{unit:02d}-v{version}-{standard}.zip`, for example `PWD-U01-v1.0-scorm12.zip`). `add` checks that the file is a valid zip with `imsmanifest.xml` at its root and lives in the delivery folder, then records version, unit, date, signer, standard, file name, SHA-256, job and snapshot. A valid package is always recorded. When every unit has a package of the same version and the course was in `assembly` or `client_review`, the course becomes `delivered`; if units are missing it prints the ones still pending. In any other status (for example `media`) the package is recorded and a warning says the course is not marked as delivered. Exit code 1 on an invalid package, a wrong folder, an unknown unit, a course on hold or a client's review still required.

When the tests go apart (`delivery › assessment › placement: separate`), their package is one more unit after the last one (`coursekit status` gives its number) and is delivered like any unit. With a question-bank format (`delivery › assessment › format`: `aiken`, `gift`, `moodle-xml` or `qti`), `questions` records the bank of the tests. With the creator backend (except `aiken`) creator exports it from the bank content (`create_export` with `deliveryType: question_bank`) and `questions --url <downloadUrl>` saves it as `courses/<CODE>/delivery/<CODE>-questions-v<version>.txt`, `.xml` or `.zip` (QTI); without `--url` it refuses (exit code 1). With html, or in `aiken`, it writes the bank in `courses/<CODE>/delivery/` and records it in `deliveries` (`kind: questions`, the format and each file with its SHA-256): `gift` and `moodle-xml` write one file per course (`<CODE>-questions-v<version>.gift` or `.xml`) with a category per assessment activity; `aiken`, one `.txt` per activity, because the format has no categories. It refuses a question type the format cannot take (exit code 1). Then the course is delivered when every package and the bank of the version are recorded. See [Where the tests go](08-assembly.md#where-the-tests-go).

```
coursekit delivery check PWD
coursekit delivery download PWD --unit 1 --version 1.0 --url "https://…/download?t=…"
coursekit delivery add PWD --unit 1 --version 1.0 --file courses/PWD/delivery/PWD-U01-v1.0-scorm12.zip --job job-123 --snapshot snap-9
```

### `coursekit publish`

Mirrors the courses to the shared folder and writes the catalog there. The mirror is a read-only copy of git: anything edited in it is overwritten on the next publication. Who: both (also run by git hooks).

```
coursekit publish [--check] [--only-if-configured] [code]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `code` | course code; default: every course | Publish only that course. Exit code 1 if it does not exist. |
| `--check` | flag | Only report the mirror configuration: provider, folder, whether links can be built. Copies nothing; exit code 0. |
| `--only-if-configured` | flag | Do nothing, silently and with exit code 0, when there is no mirror (provider `none` or `MIRROR_DIR` not set), for git hooks. A `MIRROR_DIR` that points to a folder that does not exist still fails with exit code 1. |

The mirror is `project.yaml › mirror` (provider and web address) plus `MIRROR_DIR` in `.env` (local path). Per course it copies `course.yaml`, `design/`, `content/`, `reviews/` and `delivery/` to `<MIRROR_DIR>/courses/<CODE>/`, only when the content changed, removes files that no longer exist in git (tracked in `.published.json`), and never deletes `delivery/` packages. Then writes the catalog Excel in the root of the mirror. Prints one line per course that changed and the line of the catalog written in the mirror. With `mirror.provider: none` it prints `no mirror folder (project.yaml › mirror.provider: none): nothing to publish` and exits with 0, because the commands of the agents call it in every project. With a provider but no `MIRROR_DIR`, or with a folder that does not exist, it exits with code 1.

Before touching the mirror it also refreshes the catalog of the project in `courses/` (the same as `coursekit catalog`; it prints its `wrote courses/... (N courses, M units)` line first, or `... unchanged` when its data did not change since the last write, except with `--only-if-configured`, where it prints nothing about it), so it works in projects without a mirror too.

You rarely need to run it yourself: when the project has a mirror folder, the commands that change a course publish it when they finish (see [Automatic publication](09-delivery.md#automatic-publication)).

```
coursekit publish PWD
```

### `coursekit catalog`

Writes the tracking Excel of every course (sheets Courses, Units and About), built from every `courses/*/course.yaml`. The Units sheet has, per unit, the creator content id and the "Share link" (the live preview) and Review links as hyperlinks (from `course.yaml › units[N].links`). It is a generated file: never edit it by hand. Who: both.

```
coursekit catalog [--output OUTPUT]
```

| Argument | Values / default | Meaning |
|---|---|---|
| `--output OUTPUT` | path; default `courses/course-catalog.xlsx` in an English project and `courses/catalogo-cursos.xlsx` otherwise (the language is `ui_language`, else `content_language`) | File to write. |

Prints `wrote <path> (N courses, M units)`; it always writes (the automatic refresh after other commands writes only when the data changed). `coursekit publish` writes the same catalog in the mirror folder, and says `unchanged` when it has nothing new to write.

```
coursekit catalog --output build/catalog.xlsx
```

## Slash commands and the CLI they use

The slash commands live in `src/coursekit/agentkit/commands/` and are generated into each AI tool by `coursekit agents`. A person types them in the chat of their AI tool, or launches them from the terminal with `coursekit run <name> <arguments>`. The agent of the listed role executes them. The agents never sign or record the client's decisions: `/approve-design` and `/approve-unit` only prepare the sign-off, and `coursekit client`, `coursekit hold` and `coursekit resume` are for people.

| Slash command | CLI it uses | Role | Who may run it |
|---|---|---|---|
| `/new-course "<title>" <hours> [--code ABC101] [--approach expository|decision-based] [--no-intro] [--no-summary] [--no-material] [notes]` | `coursekit new`, `coursekit brief`, `coursekit theme show` | `design` | People, from the AI tool or `coursekit run new-course`. The agent never signs or commits. If `--approach` is missing and the course is new, the agent asks which approach you want (expository or decision-based) before creating it. If the course already exists (handoff creates it first), it skips `coursekit new` and designs on it. When the project has no theme tokens, its summary tells the person to run `/define-theme`. If there is no material the agent asks before designing (unless `--no-material`) and, if you go on without it, marks the syllabus as an assumption. |
| `/design-change <CODE> <changes>` | `coursekit brief`, `coursekit design`, `coursekit publish` | `design` | People. The design is applied in slxd or in `design/design.yaml` (local design); a signed design must be signed again. |
| `/approve-design <CODE>` | `coursekit design` (local design), `coursekit sync --check`, `coursekit publish`; the person then runs `coursekit approve design <CODE> --yes` | `design` | The agent prepares it; only a person signs. |
| `/define-theme [CODE]` | `coursekit theme show`, `coursekit theme import` | `design` | People, or the design agent. With the creator backend it chooses or adapts the theme in the platform, saves `get_theme` to `.cache/theme/get_theme.json` and derives the tokens. With the html backend there is no platform theme: it writes or adapts `theme/maqueta.css` and runs `coursekit theme import theme/maqueta.css`. Without a code it defines the project theme; with one, the own theme of that course. Never edits `tokens.json` by hand. |
| `/write-unit <CODE> [N]` | `coursekit status`, `coursekit verify`, `coursekit outline`; launched by `coursekit write` | `writer` | People (`coursekit write`) or the agent of that role. Never `coursekit approve`. |
| `/review-unit <CODE> <N>` | `coursekit verify`, `coursekit brief`, `coursekit outline`, `coursekit reviewed`; launched by `coursekit review` | `reviewer` | People (`coursekit review`) or the agent of that role. |
| `/update-unit <CODE> <N> [--apply]` | `coursekit verify`, `coursekit brief`, `coursekit config`; web fetch and search | `reviewer` | People (`coursekit run update-unit CODE N`) or the handoff, when `update.mode` is not `off`. |
| `/approve-unit <CODE> <N>` | `coursekit verify`; the person then runs `coursekit approve content <CODE> --unit <N> --yes` | `reviewer` | The agent prepares it; only a person signs. |
| `/produce-media <CODE> [asset id]` | `coursekit media extract`, `coursekit media plan`, `coursekit media set`, `coursekit voice`, `coursekit tts`, `coursekit subtitles`, `coursekit theme show` | `media` | People, or the media agent. It tells the person what it will produce before spending paid-API credits. If the tokens are missing or were not derived from the platform theme, it stops and tells the person to run `/define-theme`. |
| `/assemble <CODE> [N]` | creator: `coursekit assemble plan`, `diff`, `applied`, `link`, `coursekit theme show`; html: `coursekit assemble build`, `coursekit theme show` | `assembly` | People, or the assembly agent. Needs the design signed and the units `approved`. It loads the `creator-assembly` or the `html-assembly` skill according to the backend of the course. With creator it applies the theme to the contents with `set_content_theme`, using the id that `coursekit theme show --course <CODE>` gives; with html it builds the preview of each unit (`assembly/html/unit-NN/`) and tells the person what to check in it. |
| `/client-feedback <CODE> [N]` | `coursekit outline`, `coursekit verify`, `coursekit assemble plan`, `diff`, `applied` | `assembly` | People, or the assembly agent. Reads the client's comments from creator, applies the agreed changes in the `.md`, reloads, publishes a new review version and answers each comment. Never runs `coursekit client`: the person records the round. |
| `/deliver <CODE> [version]` | `coursekit delivery check`, `coursekit config delivery`, `coursekit delivery name`, `coursekit delivery download`, `coursekit delivery add`; html: `coursekit assemble build` | `assembly` | People, or the assembly agent. Refused while the course is on hold or the required client's review is missing. With the html backend there is no export in a platform: for each unit it runs `coursekit assemble build <CODE> --unit N --version X.Y` and then `coursekit delivery add` without `--job` or `--snapshot`. |
| `/course-status [CODE]` | `coursekit status` | `design` | Anyone. |
| `/sync-directives` | `coursekit directives check`, `coursekit config directives` | `assembly` | People, or the assembly agent. |

Next: [04-configuration.md](04-configuration.md)
