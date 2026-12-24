# AGENTS.md

Full reference for AI coding assistants working in this repository. CLAUDE.md (and any other assistant-specific entry-point file) defers to this document; keep this file as the single source of truth and update it when the codebase changes.

## What is KB4IT

KB4IT is a static website generator for technical documentation. It reads Markdown source files with YAML frontmatter, computes per-document and per-key/value hashes, and incrementally compiles only what changed into HTML via `python-markdown` + Mako templates. Four themes ship with it: `techdoc`, `blog`, `bookshelf`, and `apphelp`. `manual`, `basico` and `kb4miaz` exist only in some local working trees and are not committed.

## Commands

**Install / build**

```bash
scripts/install/local/install_kb4it_from_source.sh   # Build, check and install this checkout's wheel (--method auto|uv|pipx|venv, --python, --allow-dirty, --extras, --wheel); verifies with kb4it --version and kb4it doctor, exits 2 when another kb4it comes first on PATH
./scripts/devel/test.sh                              # Run the tests
./scripts/devel/check_themes.sh                      # Check every tracked theme is releasable
scripts/devel/editor/build.sh                        # Rebuild the CodeMirror bundle (needs node and npm; only to upgrade CodeMirror)
uv run --no-project --with playwright playwright install chromium   # Once, for the browser tests
KB4IT_BROWSER_TESTS=required uv run --no-project --with-requirements requirements.txt --with pytest --with playwright python -m pytest -m browser tests/browser  # Editor tests in Chromium (add the other --with packages of scripts/devel/test.sh if an import fails)
uv run --no-project --with-requirements requirements.txt --with html5validator python scripts/devel/validate_html.py  # Nu HTML Checker on every sample site (needs Java): 0 errors and 0 warnings
uv run -q --no-project --with-requirements requirements.txt python scripts/devel/theme_snapshot.py --content DIR  # Normalised pages of every sample site; diff -r two runs
python3 scripts/devel/escape_audit.py <theme> --raw  # List the template expressions printed raw (| n)
./scripts/devel/typecheck.sh                         # mypy --strict on the annotated modules (CI package job)
scripts/release.sh --dry-run                         # See what a release would do
```

**Versions and releases.** `kb4it/VERSION` names the release being built and only changes through `scripts/release.sh` (`pyproject.toml` is kept equal to it; a test fails when they differ). Every build has a build version (`ENV['APP']['build_version']`, `kb4it/core/version.py`): `X.Y.Z` for a clean commit at tag `vX.Y.Z`, `X.Y.Z-dev+<n>.g<sha7>[.dirty]` for any other commit, `X.Y.Z+unknown` without git facts. A source checkout reads it from git at start-up; a package reads `kb4it/BUILD.json`, written by `scripts/devel/stamp_build.py` (git-ignored, listed in the `pyproject.toml` `include` table) from `build_python.sh`, the CI wheel job and `publish.yml` (`--require-release`). `ENV['APP']['version']` stays `X.Y.Z` and is what theme requirements are checked against. `kb4it --version` prints the build version, then the commit and build date; the log, `kb4it info`, the TUI title, the About page and the `generator` meta tag show the build version. Releases follow `RELEASING.md`: `scripts/release.sh` dates `CHANGELOG.md`, drafts `releases/X.Y.Z.md` and commits after the checks pass; the `vX.Y.Z` tag on the merged commit triggers `.github/workflows/publish.yml`, which checks the tag, publishes to PyPI, pushes the container image `ghcr.io/t00m/kb4it` (amd64, arm64), builds the `.deb` and `.rpm`, and creates the GitHub release with them. The other channels are built by `scripts/distribution/` (shared settings in `lib/common.sh`, offline package tests in `test/test_packages.sh`, see its `README.md`), checked by the CI job `packages`. The repository root is also a GitHub Action (`action.yml`, steps in `scripts/action/run.sh`), tested by `.github/workflows/action.yml` and used by `help.yml` to build the help. Every theme's `theme.json` declares the KB4IT it needs in `kb4it` (for example `">=0.7.9"`); KB4IT refuses a theme whose requirement it does not meet, and `check_themes.sh` must pass before a release.

**Run**

```bash
kb4it create <theme> [<app>] <repo_path>  # Initialize a new repository (app defaults to "default"; --index yes|no writes seo.index; --id sets the project id)
kb4it build <config>                      # Build the site from repo.json (-f/--force recompiles everything, --trace writes var/log/trace.json); exits 1 when any page fails
kb4it serve <config>                      # Build, serve on 127.0.0.1:8642 with live reload, rebuild on change (kb4it/core/serve.py); --host, --port, --open, --no-watch, --no-reload, --interval, -f/--force, --trace
kb4it info <config>                       # Show repository info
kb4it themes                              # List installed themes; each copy says active=yes|no (shadowed_by=user for a bundled theme hidden by a local one)
kb4it install-theme SOURCE                # Install a theme zip (path or https:// URL) into ~/.kb4it/opt/resources/themes (kb4it/core/themeinstall.py, themecli.py)
kb4it uninstall-theme ID [--yes]          # Remove a local theme; bundled themes stay
kb4it apps <theme>                        # List apps available for a theme
kb4it projects                            # List the projects with their ids (tab-separated when piped); registry in kb4it/core/projects.py
kb4it import <config> [--id ID] [--name N] # Add a knowledge base to the list, or set its id and name (kb4it/core/projectcli.py)
kb4it delete <project> [--files [--yes]]  # Remove a project from the list; --files also deletes its folder after confirmation
kb4it keys <project> [KEY [VALUE]]        # Properties, values or documents, read from the sources without a build (kb4it/core/explore.py)
kb4it search PATTERN [-p P]... [--where K=V]... [-r] [-s] [-l]  # path:line: text over the sources; exit 0/1/2 as grep (kb4it/core/grep.py)
kb4it verify <config>                     # Verify sources are KB4IT conformant; exits 1 on any non-conformant file or theme problem
kb4it doctor                              # Build version, commit, Python, paths, offline help and every theme; exits 1 when a bundled file or theme is missing
kb4it help [--url | --dismiss]            # Open the offline help (kb4it/core/notice.py); --url prints the online address, --dismiss hides the first-run notice
```

**Global flags (before subcommand):**

```bash
kb4it -L DEBUG <command>                  # Set log level (DEBUG/INFO/WARNING/ERROR, default INFO)
kb4it -v                                  # Print version and exit
```

Every `<config>` and `<project>` argument takes a project id or a config path: an existing file wins, then a listed id (`projects.resolve()`, called in `main()`).

CI (`.github/workflows/kb4it.yml`) runs a matrix of Linux, macOS and Windows with Python 3.11, 3.13, 3.14 and 3.15: `kb4it --version`, the tests and `scripts/devel/smoke_build.py` (create and build every bundled theme's default app). Tests: `./scripts/devel/test.sh [--python X.Y]` (pytest via uv; add paths or pytest flags after it; Git Bash on Windows). CI also builds the wheel and runs `scripts/devel/check_wheel_themes.py`, which fails when a git-tracked theme, the offline help or the editor bundle is missing from `dist/*.whl` (or the wheel named on the command line) and prints a WARNING for themes that are in the wheel but not tracked in git; `--stamp X.Y.Z` also wants a `BUILD.json` of that version (`release.sh --commit`), `--release X.Y.Z` the stamp of the clean release commit (`publish.yml`, `publish_pypi.sh`). `scripts/devel/smoke_build.py --doctor --all-apps` checks an installation: `kb4it doctor`, then every sample app of every theme created and built with the `kb4it` on PATH (`--from-source` for this checkout).

## Architecture

Service-based: a central `KB4IT` controller in `kb4it/core/main.py` registers the long-lived services (`DB`, `Backend`, `Frontend`, `Builder`, `Workflow`, and `Theme` once loaded) and routes `get_service(name)` lookups. The services of one build, Processor, Compiler and Deployer, are not registered: `Backend.start_pipeline()` makes them together as `backend.pipeline` (`kb4it/services/pipeline.py`) at the end of stage 1, once the theme is loaded, and passes each its collaborators (backend, database, theme, processor, callbacks, log file) in its constructor. `KB4IT.get_service("Processor"|"Compiler"|"Deployer")` raises `KB4ITError`; use `backend.pipeline`. Services share state through the `runtime` dict (held on `Backend`) and through explicitly-passed dataclasses; the global `ENV` (frozen after init) holds paths and immutable environment metadata. Nothing a build decides is written into `params` or `repo`: see `runtime["force_all"]` below.

A per-repository lock (`<repo>/var/kb4it.lock`, `kb4it/core/lock.py`, `flock` on POSIX and `msvcrt.locking` on Windows) stops two builds of the same repository; `create` locks under `~/.kb4it/var/`, and `projects.json` writes take `~/.kb4it/var/projects.lock`. Other actions and the TUI itself take no lock. When `kb4it` is run with no arguments in an interactive terminal, the Textual-based TUI launches instead of showing help.

### Execution flow

```
CLI args (or TUI)
  -> KB4IT.__init__()           # setup ENV, acquire lock, log file, register services
  -> KB4IT.run()                # dispatch by action
       -> Workflow.<action>()   # build_website / create_repository / info / list_* / verify_sources
            -> Backend.stage_01_check_environment       # paths, theme load, template validation, backend.pipeline
            -> theme.generate_sources()                 # generate system pages (about, help); nothing is written into source/
            -> Backend.stage_02_get_source_documents    # collect .md sources
            -> Backend.stage_03_process_sources         # pipeline.processor steps 00, 01, 02
            -> Backend.stage_04_process_theme           # theme.build()
            -> Backend.stage_05_compilation             # pipeline.compiler.execute() in parallel
            -> Theme.post_activities()                  # post-processing (stage 6)
            -> Backend.stage_06_deploy                  # pipeline.deployer.execute() (stage 7)
            -> Theme.post_deploy_activities()           # runs on the deployed target (stage 8)
```

With `kb4it build --trace` (or `serve --trace`), `Workflow.build_website()` times each stage, the processor and deployer steps (`@timeit`) and each document compile (`compile` span, one per worker thread) with `kb4it/core/trace.py`, writes `var/log/trace.json` (Chrome Trace Event format) and prints a table; the log never gets timings. Workflow emits a final `[WORKFLOW] SUMMARY` line with `docs_total`, `compiled`, `skipped`, `invalid` (documents whose frontmatter could not be read, see `BuildPlan.invalid_docs`), `keys_compiled`, `kv_pages_compiled`, `failed`, `kb4it` (build version), `theme` (`<id>/<version>+<fingerprint>`), and `[WORKFLOW] TOTAL_TIME elapsed=...`.

**Build outcome.** A page that cannot be compiled or rendered is recorded in `Compiler.failed` (its partial page removed); a page missing from the cache at deploy time in `Deployer.missing`. Every other page is still deployed, then the workflow logs `[WORKFLOW] PAGES_FAILED n=... pages=...` and raises `CompilationError`: `kb4it build` exits 1 and `on_build_end` sees `failed` in its summary. `kbdict.json` is written only by `Backend.commit_kbdict()`, after a build without failures, so a failed or interrupted build leaves the previous cache and the next build compiles the same documents again.

### Modules

| Location                          | Role |
|---|---|
| `kb4it/core/main.py`              | Entry point (also `python -m kb4it` through `kb4it/__main__.py`), `KB4IT` controller, argparse, process lock, top-level exception catch, TUI auto-launch |
| `kb4it/core/env.py`               | `FrozenDict`-backed `ENV` (sealed after init), system paths, app metadata |
| `kb4it/core/exceptions.py`        | `KB4ITError`, `ConfigError`, `ThemeError`, `CompilationError` hierarchy |
| `kb4it/core/service.py`           | Base `Service` class all services inherit |
| `kb4it/core/types.py`             | `TypedDict` definitions: `Runtime`, `DirPaths`, `DocsInfo`, `KBDict`, `DocumentMeta`, `DBRecord` |
| `kb4it/core/util.py`              | `@timeit` (a `trace.span` named after the method), page names (`html_id_for`, `source_ext`, `page_name_clashes`), `slugify`, tag cloud sizes, `ellipsize_text`; imports and re-exports (`__all__`) every name of `dates.py`, `documents.py` and `files.py`, so `from kb4it.core.util import ...` keeps working in themes, hooks and templates |
| `kb4it/core/dates.py`             | `DateCache`, `guess_datetime`, the `get_human_*` and timestamp helpers |
| `kb4it/core/documents.py`         | Frontmatter and title: `get_document_attributes`, `load_frontmatter` (a SafeLoader without the bool, int, float and timestamp resolvers: every plain value is text, as written; `kb4it-frontmatter.js` mirrors it), `is_yes` (the Bookmark check), `first_heading` (title rule), `strip_first_heading`, `fences_in_blocks`, `raw_script_lines`, `extract_sections_from_md`, `get_hash_from_body` |
| `kb4it/core/files.py`             | `valid_filename`, `SOURCE_ENCODING`, copy and delete (`sync_file`, `sync_tree`, `prune_tree` for incremental deploys), `json_load`, `json_save` (atomic: temp file, fsync, `os.replace`), `quarantine` (keeps an unreadable file as `<name>.corrupt-<timestamp>`), blake2b hashes. `dates`, `documents` and `files` import nothing from `util` |
| `kb4it/core/doctor.py`            | `report()` for `kb4it doctor` (`Workflow.doctor()`): the lines and the problems; `BUNDLED_THEMES` must equal the tracked themes |
| `kb4it/core/completion.py`        | Shell completion: `installed_themes()`, `apps_of()`, `theme_completer`, `app_completer`, `local_theme_completer` and `enable(parser)` (argcomplete, called in `main()` before `parse_args()`; no-op without it) |
| `kb4it/core/themeinstall.py`      | Theme zips: `inspect_zip()`, `install_zip()`, `download()`, `install(source)`, `uninstall()`, `local_themes()`, `projects_using()`; one `ThemeInstallError(reason, message)` |
| `kb4it/core/themecli.py`          | `kb4it install-theme` and `kb4it uninstall-theme` handlers, run from `main()` without services |
| `kb4it/core/version.py`           | `parse_version`, `requirement_satisfied` (theme `kb4it` field), build identity (`git_info`, `build_info`, `build_version`, `build_cache_key`, `read_build_file` of `BUILD.json`), `theme_fingerprint`, `theme_identity` |
| `kb4it/core/paths.py`             | `resolve_repo_path` and `check_target`: the target may not be, or hold, the repository root, `source`, `config/`, `var/`, home or a filesystem root, nor lie inside `source` (`ConfigError` before anything touches the disk) |
| `kb4it/core/mdlists.py`           | `ListIndentExtension` (python-markdown, always on, preprocessor at 15): a list that nests an item by two or three spaces is moved to four spaces per level before the block parser, with the content of each item (text, indented code, admonitions, fences); content under an item short of four spaces moves too; a list with everything on four spaces is never changed (`normalize_lists`) |
| `kb4it/core/mdblocks.py`          | `BlockBreakExtension` (python-markdown, always on, block processor at 12): ends a paragraph where a list (a bullet, or number 1) or a table starts without a blank line, or where a fence extension stashed a code block; `1)` is a numbered item too |
| `kb4it/core/mdrich.py`            | `RichContentExtension` (python-markdown, always on; its math processors are off, `math=False`, when `pymdownx.arithmatex` or `markdown_katex` is configured): `mermaid` fences become `<pre class="mermaid">`; `$$` blocks, `$$...$$` and `$...$` become `kb4it-math` elements; `\$` is a literal dollar sign; code is never touched |
| `kb4it/core/log.py`               | Logging setup on the `kb4it` logger, file redirection, temporary log cleanup, `q()` |
| `kb4it/core/trace.py`             | Performance traces apart from the log: `start()`, `span(name, **args)` (does nothing when no trace runs), `stop(folder)` writes `trace.json`, `summary(events)` |
| `kb4it/services/workflow.py`      | One method per CLI action: `build_website`, `create_repository`, `info_repository`, `verify_sources` (from `VerifyMixin`), `doctor`, `list_themes`, `list_apps`, `list_projects` |
| `kb4it/services/backend.py`       | Loads `repo.json`, owns `runtime` dict, exposes `get_plan()` proxy |
| `kb4it/services/database.py`      | In-memory document index keyed by docId, metadata caches |
| `kb4it/services/pipeline.py`      | `Pipeline`: the Processor, Compiler and Deployer of one build, made by `Backend.start_pipeline()` |
| `kb4it/services/processor.py`     | Frontmatter extraction, change detection, owns `BuildPlan` + `AnalysisResult` |
| `kb4it/services/compiler.py`      | Markdown -> HTML via `python-markdown` in a `ThreadPoolExecutor` |
| `kb4it/services/builder.py`       | Renders Mako templates (escaped when the theme opts in, see Escaping); defines `REQUIRED_TEMPLATES` + `_template_candidates()`, `template_base_dir()`; re-exports `git_ready()` and `GIT_KEYS` of `pagepipeline.py` |
| `kb4it/services/pagepipeline.py`  | `PagePipelineMixin` of `Builder`: `build_page()` as one pipeline with hooks (see Themes), `add_system_page()` (every generated page: write it unless `html` is `None`, register it with `Title` and `SystemPage`), `edit_url(doc_id='')` (`var['edit_url']`) on `git_url(action, path='')` and `git_repo_url()` (path parts URL-encoded; `git_server` must be a full URL), `page_var()`, `page_title()`, `has_template()` (cache reset in `Builder._initialize()`), `git_ready()`, `git_server_problem()` (a host name as `git_server`: `[BACKEND] GIT_SERVER_NOT_URL` at stage 1 and a `kb4it verify` problem) |
| `kb4it/theme/`                   | The public theme API (`tests/test_public_names.py` guards `__all__`): `BaseTheme` (`base.py`: lifecycle hooks `setup`, `generate_sources`, `prepare`, `build`, `after_build`, `after_deploy`, `checks`, `after_checks`; page hooks `page_var`, `page_context(doc, var)`, `body_transforms`, `page_template`, `render_page`, `finalize_html`; `render(name, **values)`; `self.internals` reaches the services, unstable), `Feature` and the assembly (`feature.py`: `resolve()` expands bundles, puts `requires` first and orders on `requires`/`uses`; `apply_theme_json()` fills theme.json keys such as `search`, `metadata_pages`, `assets` and refuses a contradiction), the built-in features (`features/`, `REGISTRY`, `BUNDLES`, `FEATURES`), `Site`/`Doc`/`Table` (`site.py`, read-only views over Database and Backend; `site.page()`, `site.keep()`, `site.table()` write through the engine) and `html.py` (body transforms). |
| `kb4it/services/themeengine.py`  | `ThemeEngine(Builder)`: the theme service of a `BaseTheme` theme. Frontend registers it instead of the theme class; it owns the theme instance and the feature objects, implements the Builder interface the pipeline calls, and calls the theme hooks with `Site` and `Doc`. Stage order: features' `prepare` then the theme's (stage 3, between analysis and the property pages), features' `pages` then the theme's `build` (stage 4), `after_build` (stage 6), `after_deploy` (stage 8), `checks`, `after_checks`. A legacy theme (`Builder` or `DocumentTheme` subclass) is registered as before and logs `THEME_API_LEGACY`. |
| `kb4it/services/themekit/`        | `DocumentTheme(Builder)`, the base of techdoc, blog and bookshelf, from the mixins `metadata.py`, `keypages.py`, `stats.py` (the stats page: `collect_stats()` fills `var['stats']`, a `StatsData`), `tables.py`, `events.py`, `toc.py`; `notfound.py` writes `404.html`; `page.py` (`DocumentPageMixin`, `page_pipeline = True`) fills the page hooks `page_toc()`, `page_actions()` and gives `menu_contents()`; `host.py` declares for mypy what they use from `Builder`; Layer 1 kits, opt-in mixins a theme adds to its class line, each importing no other kit and not `DocumentTheme` (`tests/core/test_kit_independence.py`): `navigation.py` (`NavigationMixin`: `ordered_pages(doc_id)`, `neighbours(doc_id)`; apphelp, bookshelf), `filters.py` (`FilterMixin`: table filter bar; needs the theme's `DATATABLE_FILTER` template and vendor `tablefilter`), `related.py` (`RelatedMixin.related_docs()`, hook `related_candidates()`), `tocsidebar.py` (`TocSidebarMixin.toc_sidebar()`), `gallery.py` and `diagrams.py` (Gallery and Diagrams pages, `PAGE_GALLERY.tpl` in the uikit base, vendor `gallery`); `media.py` is their plain helper (`media_data`, `render_media_page`, `filter_keys`), `events.py` also holds `event_days`, `calendar_json`; `kb4it/core/thumbs.py` makes the gallery thumbnails |
| `kb4it/services/headmeta.py`      | `HeadMetaMixin` of `Builder`: `page_meta()`, `inject_head_meta()` (robots, description, Open Graph with `og:locale` and the `article:*` tags of document pages, canonical, favicon link, JSON-LD; `has_description`, `has_author`, `has_robots` let a tag the page already has win; and the Mermaid and KaTeX tags only on pages whose HTML holds a diagram or formula); theme hooks `page_lang()` (`var['lang']`, `<html lang>`), `structured_defaults()` (default schema.org type and frontmatter key map; blog, bookshelf and apphelp override it), `search_page()`; people: `person_iri()` (`<site_url>Author_Jane_Doe.html#person`; class attribute `person_pages = False` in apphelp gives `<site_url>#person-Jane_Doe` and puts every profile's person on the home page), `person_data()`, a `ProfilePage` on a person's page and the `people.keys` values of a document as Person `@id` refs with aliases resolved |
| `kb4it/core/structured.py`        | `repo.json` `seo` block (`load_seo` -> `SeoSettings`: `lang`, `structured_data`, `map`, `index` (`True`, `False` or `None` = not decided), `noindex_keys`; `ConfigError` on a bad entry, loaded by `Backend` after the `on_config` hook), `DEFAULT_MAP`, `DOCTYPE_TYPES`, `CORE_KEYS` (`Modified` among them), `og_locale`, `document_node` (`dateModified`), `website_node`, `PERSON_MAP` and `PERSON_PROPERTIES` (`name`, `alternateName`, `description`: not mappable), `check_person_target`, `person_ref`, `person_node`, `profile_page_node`, `render_jsonld` (escapes `<`, `>`, `&` for `<script>`) |
| `kb4it/core/dateclass.py`         | Date class: `RESERVED_DATES` (`DateKey`: group `start`, `end` or `None` for `Modified`, the start an end `closes`, `supersedes`), `repo.json` `timezone` (IANA zone; unset or invalid: the build machine's zone) and `dates` (declared keys: `group`, `closes`, `supersedes`) read by `load_dates()` -> (`DateSettings`, notice lines), never raising; `date_key_names(repo)`; `parse_date()` -> `ParsedDate` (naive moment in the knowledge base zone, `whole_day`, `standard` = `YYYY-MM-DD[ HH:MM[:SS]]` or ISO with offset), `stored()` (`YYYY-MM-DD HH:MM:SS`, the database form), `end_moment()` (end of the day for a whole day). `Backend.dates` holds the settings |
| `kb4it/core/daterules.py`         | `resolve_dates(keys, settings)` -> (keys, `[(level, line)]`): one document's date keys checked and completed, warnings and information only (bad value dropped, `Date` = the start, `ScheduledStart` or a declared `supersedes` start overrides `Start`/`End`, a missing end takes its start, `Downtime` checks). `resolve_and_log()` runs it in `Processor`'s database loop for parsed and cached documents alike and logs `[DATES] <CODE> ... doc=`. `kb4it verify` prints the same notices under "Dates" and never fails on them. Date keys are blocked keys (no value pages) and are refused in `people.keys` and `seo.map` |
| `kb4it/core/profiles.py`          | `repo.json` `profiles` block (spec D6): `load_profiles()` -> (`ProfilesSettings` of `KeyProfile` per key: `type`, `contact_keys`, `missing` = `penalty`/`notice`/`none`, `tip`, `map`; `profiles_private`), notice `PEOPLE_BLOCK_DEPRECATED`; without the block the old `people` block (or the default) becomes `Person` entries. `people_settings()` derives the `PeopleSettings` every author feature takes (Backend sets `self.profiles` and `self.people`). `key_notices()`: `PROFILE_UNUSED` and `VALUE_NO_PROFILE` for keys other than the people keys |
| `kb4it/core/people.py`            | Author profiles: `repo.json` `people` block (`load_people` -> `PeopleSettings`: `keys` (default `Author`), `contact_keys`, `private`, `map` (profile key -> schema.org property, like `seo.map`); `ConfigError` on a bad entry, loaded by `Backend` after `seo`), `is_profile(doc_id)` (the file name starts with `PROFILE-`, any case; the old `PERSON-` prefix is gone and makes a document), `RESERVED_KEYS` (`Alias`, `ProfileOf`), `Profile` (`person` is the title, `keys` the `ProfileOf` keys), `People` (indexed by (group, name) where every people key is one group; `lookup(value, key=None)`, `None` meaning the people keys; `profiles` and `len()` are the person profiles, `all_profiles()` every profile), `build_people(entries, settings, refused)` (`PROFILE_INVALID` for a title with a comma, a profile without `ProfileOf`, or a refused target; `PROFILE_DUPLICATE` and `PROFILE_ALIAS_IS_NAME` per key: the profile is left out), `person_status()` (`ok`, `no_contact`, `missing`), `person_tip()` (`Role` and `Team`, the tooltip of a name on document pages), `first_paragraph()` (the person's `description`), `person_page()` (`Author_Jane_Doe.html`), `named_people()`, `notices()` (the `kb4it verify` warnings and information) |
| `kb4it/core/moddates.py`          | dateModified of a document: `modified_date()` (the `Modified` key, else the last git commit, else the file time; never before `Date`), `git_dates()` (one `git log --relative --name-only` per build, cached for the current HEAD in `var/db/gitdates.json`, `{}` without git), `file_time()`. `Processor.modified_dates()` fills `BuildPlan.modified` and `kbdict.json` `modified`; a changed value recompiles the document |
| `kb4it/services/people.py`        | `PeopleMixin` of `Processor`: `load_people()` (profile sources into `srvdtb.people`, `kbdict.json` `profiles`, `BuildPlan.profile_pages`; `[PEOPLE] LOADED`), `profile_kv_paths()` (a value page for each profile no document names yet, appended to `KV_PATH`), `people_changes()` (a changed profile forces the value pages of all its names in every `people.keys` key; a document is recompiled when a person it names changes status or tooltip (`kbdict.json` `profiles` keeps both), and every document naming anyone when the first profile appears or the last one goes) |
| `kb4it/services/profilecard.py`   | `ProfileCardMixin` of `Builder`: `profile_card(key, value)` renders the common `HTML_PROFILE_CARD.tpl` for a value page of a `people.keys` key (name, `profile_rows()` in `CARD_ORDER` without `people.private` keys, the body through the site's Markdown settings with profile links redirected, an alias line on alias pages, `profile_actions()`: `Create profile` = `add.html#new=person&title=...`, `Edit profile` = `add.html#edit=<file>&text=...`, only while the editor is on). themekit `build_page_key_value` passes it as `var['profile_card']`; techdoc, blog and bookshelf print it in `PAGE_KEY_VALUE.tpl` and style `.kb-profile*` in their own CSS. `person_tip(key, value)` gives the tooltip themes put on an author name (techdoc Details tab, blog post header, bookshelf chapter details). techdoc's quality engine gets `DocInput.people` (`{name: status}`) and `people_links` from `Theme.people_input()`: `people_checks()` costs 2 per person without a profile and 1 per person without contact details, at most `PROFILE_CAP` (4), while `theme.json` `quality.author_profiles` (`"auto"`: once there is a profile, `true`, `false`) allows; a failed check's `Check.href` sends the Quality tab to the Add page |
| `kb4it/services/indexing.py`      | `IndexingMixin` of `Builder`: `page_robots()` (robots meta of a page from `seo.index`, `seo.noindex_keys`, `NOINDEX_PAGES` = `404.html`, `add.html`, `admin/index.html`), `is_listing_page()` (pages built with `distribute_md(..., listing=True)`: the themekit property, value, properties, event, stats, bookmarks and all-documents pages, and the bookshelf value pages), `modified_date()`, `page_dates()`, `write_sitemap()` (`sitemap.xml` without pages whose head says `noindex`, `robots.txt`, `[SEO] INDEX_UNSET`) |
| `kb4it/services/verify.py`        | `VerifyMixin` of `Workflow`: `verify_sources()` (`kb4it verify`) and its checks: documents, `bad_modified_date`, the theme hook, `markdown`, `editor` and `seo` settings, `INDEX_UNSET` notice, links |
| `kb4it/services/frontend.py`      | Theme discovery, theme load, required-template validation |
| `kb4it/services/deployer.py`      | Syncs the compiled output into `repo.target`: copies only new or changed files (`sync_file`: same size and modification time means unchanged; copies keep the time). Mirrors the folders only KB4IT fills (the theme, `default`, `common`, `render`, `editor`) with `sync_tree`, sparing repository files that land in them. Removes only pages listed in `kbdict.json` `deployed` and files from `source/resources` or `overrides/static` listed in `deployed_static` by an earlier build (none on the first build after an upgrade); files the user put in the target stay. The cache is synced to hold exactly the target's HTML pages |
| `kb4it/core/serve.py`             | `kb4it serve`: build, serve, poll for changes, rebuild in-process (holds the repo lock; builds pass `lock_held`) |
| `kb4it/core/webserver.py`         | `SiteServer` (threaded `http.server`), `BuildStatus`, live reload script injection, `/__kb4it/status` |
| `kb4it/core/watch.py`             | `PollingWatcher`: stdlib polling with debounce, ignores editor scratch files |
| `kb4it/core/html/`                | Body rewrites any theme can use: `images.py` (`enhance_images()`, `image_size()`, `is_filename_alt()`, `resolve_src()`, from techdoc), `blocks.py` (`enhance_blocks()`: code bars, folded code, tables, tab labels, from techdoc; `wrap_code()` and `lazy_images()`, from apphelp) |
| `kb4it/core/vendor.py`            | Shared vendor libraries (P6): `VENDOR_DIR`, `vendor_names`, `theme_assets` (validates theme.json `assets`), `vendor_paths`, `sync_vendor` (deployer step 8) |
| `kb4it/core/themeconfig.py`       | Theme settings (P5): `build_config(config_class, theme_json, repo, theme_id)` merges dataclass defaults, `theme.json` keys named like a field and the `repo.json` block named after the theme, checks types (`ThemeError` naming the key; `from_settings()` classes check themselves) and returns the unknown block keys (`SETTINGS_KEYS` or the fields are known); `ThemeSettings` wraps `theme.json` for themes without `config_class` |
| `kb4it/core/checks.py`            | Post-build checks (P7): `Problem(code, page, detail, severity, label)`, `check_anchors(target, pages)` (one read and a text scan per page; links in the target root only; `#key=value` routes skipped), `html_pages`, `target_exists` (used by apphelp's help id and contract checks) |
| `kb4it/core/search.py`            | Search index: section extraction (also used by apphelp), per-document cache in `<repo>/var/search/` written by the compiler, `render_index_js`; browser engine `resources/vendor/search/js/kb4it-search.js` + UI `kb4it-search-ui.js` (vendor library `search`). `Builder.write_search_index()` runs in stage 8 for themes with `"search": true` in `theme.json`; it calls `write_index_file(target)`, which writes `search_record(doc_id)` (a `None` record is skipped) plus `search_sections(doc_id)` for each id of `search_documents()`, under the global `search_index_var` (`KB4IT_INDEX`), warning above `search_index_warn_bytes`. apphelp overrides the hooks (page order, its facets, sections of the built page, `APPHELP_INDEX`, 2 MB) |
| `kb4it/core/publish.py`           | `site_url`, `sitemap.xml`/`robots.txt` (`robots_txt`, `robots_block_txt`, `page_noindex`), Atom feed; `Builder.write_sitemap()` (`indexing.py`)/`write_feed()` run after stage 8; `Deployer.step_05_add_head_meta()` injects `HTML_HEAD_META.tpl` (description, Open Graph, canonical, feed link) into the pages built in this run, between `<!-- kb4it:meta -->` markers |
| `kb4it/core/hooks.py`             | Per-repository hooks named by `repo.json` `hooks`: `on_config` (Backend), `on_document` (Compiler, worker threads), `on_page` (Deployer step 5), `on_build_end` (Workflow); a failing hook raises `CompilationError`; the file hash is part of the core signature |
| `kb4it/core/lock.py`              | `FileLock` (flock / msvcrt), `repo_lock_path`, `registry_lock` |
| `kb4it/tui/`                      | Textual-based Terminal User Interface: `app.py` (`KB4ITTUI`, `run`, and every name it had before the split, re-exported), `projects.py` (registry, themes, apps, paths), `servers.py`, `clipboard.py`, `screens/` (one module per screen or pair of small screens) |

### Themes

Each theme lives under `kb4it/resources/themes/<name>/`:

- `logic/theme.py` -- `class Theme(BaseTheme)` from `kb4it.theme`, the public theme API (help: `howto-create-theme.md` "Write a theme"; internals: `dev-theme-internals.md`; generated reference: `reference-theme-hooks.md`). It lists its features by name (`features = ("documents", "events", "search", ...)`, bundles expand, `requires` come first, stages run in dependency order), sets their options as class attributes and fills hooks with `Doc` and `Site` arguments: lifecycle `setup`, `generate_sources(site)`, `prepare(site)` (per-build data, before any page; never compute lazily), `build(site)` (its own pages via `site.page()`, after the features' pages), `after_build`, `after_deploy`, `checks(site)`, `after_checks`; page hooks `page_var`, `page_context(doc, var)`, `body_transforms`, `page_template`, `render_page`, `finalize_html`, `backlinks_html`. An override that wants a feature's default calls it on the feature (`self.site.features.table.datatable_date_cell(doc)`). Every bundled theme and both starters are on it; techdoc's `quality` and `admin` are theme-local `Feature` subclasses. The old API (`Builder`, `DocumentTheme`, the themekit mixins, `self.srvdtb`) is deprecated: it still works, the mixins are shims that hand their work to the features (`themekit/host.py` `feature_of()`), and a user theme on it logs `THEME_API_LEGACY`. A legacy theme that overrides a shared method still starts its docstring with `Override:` (`tests/core/test_themekit.py`). `scripts/devel/theme_hooks_doc.py` writes `reference-theme-hooks.md` (public API) and `reference-theme-legacy.md` (deprecated API); `tests/help/test_theme_hooks_doc.py` fails when they are stale.
- `logic/` is loaded as a package of its own, `kb4it_theme_<id>_<8 hex of the path>` (`kb4it/core/themeload.py`, used by `Frontend.theme_load` and `kb4it verify`), so helper modules next to `theme.py` import each other relatively (`from .config import ...`) and two themes never share a module. A bare import of a sibling (`from helpers import x`) still works through a meta path finder that aliases it to the package module; it logs `[FRONTEND] THEME_BARE_IMPORT` (a warning for themes outside KB4IT). The bundled themes import their helpers relatively: techdoc's `logic/dashboard.py` (home page), `logic/config.py` (`TechdocConfig`), `logic/qualityfeature.py` and `logic/admin.py` (its own features `quality` and `admin`); apphelp keeps the `apphelp_` prefix in its file names. The Gallery page (`gallery.html`: property buttons and a values dialog choose which document images show, as thumbnails in a masonry grid; WebP thumbnails from `kb4it/core/thumbs.py` into `<repo>/var/thumbs/`, copied to `target/resources/kb4it-thumbs/` in stage 8) and the Diagrams page (`diagrams.html`: the same template `PAGE_GALLERY.tpl` and script `gallery.js` with `kind: diagram`; the Mermaid sources come from converting the documents that have a mermaid fence with the repository's Markdown settings, because theme pages are built before the documents are compiled; the browser draws them on demand) are the gallery and diagrams features (`kb4it/theme/features/`).
- Starter themes live in `kb4it/resources/starters/` (`starter-docs` and `starter-plain`, both on `kb4it.theme.BaseTheme`; starter-docs uses the uikit base), outside the themes folder, so `kb4it themes` never lists them. `kb4it new-theme ID [--plain] [DIR]` (`kb4it/core/newtheme.py`) copies one into `DIR/ID` (default the user themes folder), rewriting `id`, `name` and the sample app's `theme`; it refuses an invalid id (`THEME_ID_RE`), a bundled id and an existing folder, writing nothing. `tests/core/test_starters.py` builds each starter's sample app with no warning; `check_wheel_themes.py` requires them in the wheel.
- `kb4it theme-info [ID|DIR] [--repo CONFIG] [--json]` (`kb4it/core/themeinfo.py`) loads a theme's class without a build and reports its API (legacy bases are marked deprecated), features (kit mixins mapped to feature names by `LEGACY_FEATURES`), overridden hooks with file and line, options, the source of every template and its settings. Commands that need no build services are dispatched through `SIMPLE_ACTIONS` in `kb4it/core/main.py`.
- `help/source/reference-theme-hooks.md` is generated by `scripts/devel/theme_hooks_doc.py` from the docstrings of `PagePipelineMixin`, `Builder`, `DocumentTheme` and every kit in `themekit.KITS`; rerun it after changing a hook, `tests/help/test_theme_hooks_doc.py` fails when it is stale.
- Mako `.tpl` files directly in `templates/` (flat, no subdirectories). Shared fallbacks live in `kb4it/resources/common/templates/`; templates shared by a family of themes live in a template base, `kb4it/resources/bases/<name>/templates/` (see `template_base`). No bundled template is byte-identical in two themes of the same base (`tests/themes/test_templates_used.py`).
- Optional `templates/skeletons/` -- `*-SKELETON.md` files and an optional `skeletons.json`: the skeleton set of the Add page (see the Editor section).
- Optional `logic/verify.py` -- hook `verify(repo, docs) -> list[str]`, run by `kb4it verify` (`Workflow.verify_sources`); `docs` is `{file name: {key: [values]}}`; every returned string is reported as a problem.
- Static assets under `framework/` (the theme's own CSS, JS and images).
- `assets` (default `[]`): names of the shared libraries under `kb4it/resources/vendor/` the theme's pages load: `highlight`, `uikit`, `datatables`, `search`. `kb4it/core/vendor.py` checks the list in `Frontend.theme_load` (`ThemeError` for a non-list, a non-string or an unknown name), adds the declared folders to the theme fingerprint, and deployer step 8 mirrors them into `<target>/resources/vendor/<name>/` (`sync_vendor`; any other folder there is deleted, repository files spared), with or without `deploy_dirs`. Templates link `resources/vendor/<name>/...`. techdoc and blog declare all four, bookshelf and apphelp `["search"]`.
- `apps/<app>/` repository scaffolds used by `kb4it create`, each holding `config/repo.json`, `source/`, and `target/`.

Optional `theme.json` keys:

- `version` (`X.Y.Z`, every bundled theme has one; `check_themes.py` requires it; a theme whose files, `apps/` aside, changed since the previous release tag while its version did not is a warning by default (CI, with `fetch-depth: 0`) and a failure with `--release` (`release.sh --commit`, `publish.yml`), which also fails when no release tag is reachable although `CHANGELOG.md` lists earlier releases; `--changed` lists only those themes, for `release.sh --dry-run`): the theme's own version, never overwritten with KB4IT's (that is `theme['kb4it_version']`). Missing logs `[FRONTEND] THEME_VERSION_MISSING` and shows `unversioned`; another form logs the warning `THEME_VERSION_INVALID` and shows `unversioned` (a warning only, so older themes keep building). `Frontend` adds `fingerprint` (`version.theme_fingerprint()`: 12 hex of every theme file except `apps/` and caches, its template base and the common templates) and `identity` (`<id> <version>+<fingerprint>`); the fingerprint is part of `Processor.signature_parts()`, so any theme change rebuilds every page. `kb4it themes` and the TUI Themes screen show version, fingerprint, scope (`builtin`, `user`, `source`, `theme_path`) and path.

- `metadata_pages` (default `true`): when `false`, the processor skips the per-key and per-key/value pages, and `PAGE_KEY` and `PAGE_KEY_VALUE` are no longer required templates.
- `template_base` (no default): the name of a folder under `kb4it/resources/bases/` whose templates the theme builds on; techdoc and blog use `"uikit"`. An unknown name raises `ThemeError` naming the key. Base templates compile with the theme's `autoescape`. The bases live outside `common/`, which is deployed into sites.
- `deploy_dirs` (default: the whole theme folder, plus `default` and `common`): list of plain folder names under the theme that are copied to the target. Names are validated (no paths, no `..`); an invalid entry raises `ThemeError`. An explicit list does not deploy the `default` theme or the common resources, so the theme must bring everything its pages need. The theme `id` must be a plain name (no path, not `.` or `..`). Themes without it deploy exactly as before.

- `favicon` (no default): path of the theme's icon inside its folder, such as `images/logo.svg`; pages use `repo.json` `logo`, else `resources/themes/<id>/<favicon>`. All bundled themes set it.

Custom themes installable to `~/.kb4it/opt/resources/themes/<name>/`, by hand or with `kb4it install-theme`. **A theme zip holds one top folder whose name equals `theme.json` `id`; otherwise it is refused (`id_mismatch`) and nothing is installed.** The id matches `^[a-z0-9][a-z0-9_-]{0,63}$`. `themeinstall.inspect_zip()` checks everything (one top folder, no `..`, absolute or symlink entries, at most 10,000 entries and 200 MB, `theme.json`, the `kb4it` requirement) before anything is unpacked into `~/.kb4it/var/tmp/`; the swap into the themes folder runs under `var/themes.lock` and puts the old copy back if it fails. Downloads are `https://` only, redirects too, 100 MB, 60 s. The TUI Themes screen lists every copy with an Active column; `kb4it.tui.projects.active_themes()` gives the copy builds use, for the create and Apps screens.

**Custom themes and about pages.** The backend no longer writes `about_kb4it.md` or `about_app.md` into `source/`. A custom theme gets about pages only if its `build()` calls `create_page_about_kb4it()` and `create_page_about_app()`. An untouched generated `source/about_kb4it.md` left by older versions is removed at stage 2.

**Clean tmp.** `var/tmp` is emptied at the start of every build (after stage 1, before `generate_sources()`), so a failed build cannot leak files into the next link check.

Required template names per theme: `HTML_BODY`, `PAGE_INDEX`, `PAGE_KEY`, `PAGE_KEY_VALUE`. Missing any of these raises `ThemeError` at `stage_01_check_environment`.

Template lookup (`_template_candidates`) resolves a name `<NAME>` to the first existing file among `<repo>/overrides/templates/<NAME>.tpl` (folder from `repo.json` `overrides`, default `overrides`; logged `[BUILDER] TEMPLATE_OVERRIDE`), `<theme>/templates/<NAME>.tpl`, the theme's template base (`kb4it/resources/bases/<base>/templates/<NAME>.tpl`) when it has one, then `kb4it/resources/common/templates/<NAME>.tpl`. There is no other cross-theme inheritance. Every bundled template is rendered by some code or is half of a transformation pair; `tests/themes/test_templates_used.py` fails on an unused one. `<repo>/overrides/static/` is copied into the target root; a hash of the overrides folder is part of the core signature.

**Built-in themes:**

| Theme | Description |
|---|---|
| `techdoc` | Full-featured technical documentation site with data tables, metadata navigation, event timeline, built-in web server |
| `blog` | Personal or team blog with post listings, tag/category navigation, and RSS-style layout |
| `bookshelf` | Study companion organised as Book, Part and Chapter for certification prep |
| `apphelp` | Help site for an application: works from `file://`, from a GitHub Pages subpath and embedded; strict metadata, offline full-text search, help ids |

**Theme discovery** (`Frontend.theme_search`), first match wins: `theme_path` from `repo.json` (skips the rest), `<source>/resources/themes/<name>/`, `~/.kb4it/opt/resources/themes/<name>/`, then `kb4it/resources/themes/<name>/`.

**Theme class skeleton** (a theme that extends `Builder`; every hook is optional):

```python
from kb4it.services.builder import Builder

class Theme(Builder):
    page_pipeline = True                     # build_page() runs the shared pipeline below
    def _initialize(self): ...               # call super()._initialize() first
    def generate_sources(self): ...          # before stage 2
    def build(self): ...                     # stage 4: render the theme's own pages
    def page_context(self, doc_id, var): ... # theme data for one document page; return var
    def build_page_key(self, key, values): ...
    def build_page_key_value(self, kvpath): ...
    def post_activities(self): ...           # stage 6, on the build tree
    def post_deploy_activities(self): ...    # stage 8, on the deployed target

    def build_page_overview(self):           # a page rendered from a template
        var = self.get_theme_var()
        var["page"]["title"] = "Overview"
        self.add_system_page("overview", "Overview", self.template("PAGE_OVERVIEW").render(var=var))
```

**Page pipeline** (`kb4it/services/pagepipeline.py`). With `page_pipeline = True` (set by `DocumentTheme` and apphelp), `Builder.build_page(path_md)` reads the compiled HTML (missing: `[<log_area>] HTML_MISSING doc=... path=...`, `log_area` defaults to `THEME`), builds `var` from `page_var()` (default `get_theme_var()`; apphelp returns only `page`) plus `keys`, `basename_md`, `basename_hdoc`, `source_md`, `timestamp`, `toc` (`page_toc()`), `has_toc`, `SystemPage`, `edit_url`, `page['title']` (`page_title()`, cut by `ellipsize_text` unless `ellipsize_titles = False`; `untitled_label` when the document has no Title), `page['title-tooltip']` and `source_html` (the compiled body), then calls `page_context(doc_id, var)`, runs `body_transforms(doc_id, var)` (functions from HTML to HTML, default `[apply_transformations]`) into `var['source_html']`, sets `var['actions']` (`page_actions()`), renders `render_page(doc_id, var)` (default: `HTML_HEADER_COMMON` + `page_body_template()` + `HTML_FOOTER`, the first and last only when the theme has them) and writes `finalize_html(html)`. Without the flag `build_page()` does nothing, as for older themes; a custom `DocumentTheme` subclass inherits the flag and sets `page_pipeline = False` to keep the compiled bodies; a theme that overrides `build_page()` keeps its own pipeline. techdoc overrides `page_context`, `body_transforms` and `finalize_html` (pretty print); blog `page_context`, `page_body_template` (`POST_HTML_SINGLE`) and `render_page` (falls back to `HTML_BODY` and logs `[THEME] POST_TEMPLATE_FALLBACK`); bookshelf `page_context`; apphelp `page_var`, `body_transforms` (its lxml rewrite, TOC into `var['apphelp_toc']`) and `render_page` (one `HTML_BODY` with `var={"ah": ...}`). `tests/core/test_pagepipeline.py` and `tests/core/test_theme_compat.py` cover it.

`distribute_md(name, content)` writes `var/tmp/<name>.md` and registers the page; with the default `as_html=True` the content is ready-made HTML and the compiler skips python-markdown, with `as_html=False` it is compiled like a document; `listing=True` marks a page that only lists documents, which gets `noindex, follow` while `seo.noindex_keys` is on (`Builder.is_listing_page()`). `get_theme_var()` returns the base `var` of every template: `theme`, `repo` (a copy), `env`, `conf` (CLI params), `page` (`{"title": ""}`), `kb["keys"]` (with `menu`), `count_docs`, `updated`, `git_ok`, `source_folder_url` (`git_url('tree')`, the source folder on the git server, `''` without git), `git_repo_url`, `new_root_url` (`git_url('new')`, blog's Create new post), `search_box`, `editor`.

### Builder hooks and core behaviour

- Theme settings (P5): a theme class may set `config_class` (a dataclass; techdoc `TechdocConfig`, apphelp `HelpConfig`). `Frontend._configure()` sets `theme.config` right after `Theme()` with `build_config()`; each unknown key of the `repo.json` block logs `[FRONTEND] THEME_SETTING_UNKNOWN theme= key=` and `kb4it verify` reports it (exit 1), as it does a wrong type. Without `config_class`, `theme.config` is a `ThemeSettings` of `theme.json` (`get`, `[]`, `in`).
- Post-build checks (P7): stage 8 ends with `theme.run_checks()`, which logs each problem of `checks(target)` as `[CHECK] <code> ...` and raises `ThemeError` on an `error`, or on any problem with top-level `repo.json` `"strict": true` (blog also reads `strict` for its post layout). Default `checks()`: `check_anchors` on the HTML pages of the target root. apphelp adds `HELPID_TARGET_MISSING`, `CONTRACT_FILE_MISSING`, `CONTRACT_MISSING` and publishes its version folder in `run_checks()` after the checks pass. `kb4it verify` runs the anchor check on the built target when there is one.
- Diagrams and formulas: `RichContentExtension` (`core/mdrich.py`) marks them in the compiled HTML (`<pre class="mermaid">`, `<span class="kb4it-math">`, `<div class="kb4it-math ...">`). `HeadMetaMixin` adds the Mermaid and KaTeX tags to a page only when its HTML holds one of these tags (`MERMAID_MARKS`, `MATH_MARKS`); a page that draws diagrams with its own script carries `data-kb4it-mermaid="page"` (`MERMAID_PAGE_MARK`) instead; inline code that shows the markup escapes `<`, so it never counts. The browser files live once in `kb4it/resources/render/` (`kb4it-render.js`, `mermaid/`, `katex/`, `VERSIONS`) and `Deployer.deploy_page_assets()` mirrors them into `target/resources/render/` only when an HTML page in the target (built now or kept from an earlier build) loads a file from `resources/render/` (a `src` or `href`, `RENDER_REF`), and removes a stale folder otherwise (`[DEPLOYER] RENDER_ASSETS deployed=...`), so they work from `file://`. `kb4it-render.js` picks Mermaid's `dark` theme from the luminance of the page's first opaque background (body upwards), not from `prefers-color-scheme`, and injects a style that strips the theme's `pre` frame from `pre.mermaid`. Theme code that rewrites `pre` blocks (bookshelf.js, apphelp's copy buttons) skips `pre.mermaid`. A `$` rule: `$...$` needs a non-space character after the opening and before the closing `$`, and no `$` between; `$5/$10` is a formula, `$5 and $10` is text. Bad source shows an error in the page, never fails the build. When `pymdownx.arithmatex` or `markdown_katex` is in `markdown.extensions`, only the math processors are off (`RichContentExtension(math=False)`); diagrams still work. A `$` inside a raw HTML tag, an autolink or an image destination is never a formula (`_protected()`), because those inline patterns run after the math ones.
- Favicon: `HTML_HEAD_META.tpl` writes `<link rel="icon">` in every page (`repo.json` `logo`, else the theme's `favicon`).
- 404 page: `DocumentTheme` (`themekit/notfound.py`) writes `404.html` through `build_page_404()` for techdoc, blog and bookshelf (apphelp has its own `PAGE_404`); it is a system page (`SystemPage: Yes`) and uses absolute links with a `<base>` when `site_url` is set. The class attribute `reserved_pages` (empty on `DocumentTheme`; techdoc, blog and bookshelf set `("404.md",)` because they call `build_page_404()`) lists source names the theme writes itself; the build (`Processor.step_00_extraction`) reports them with `DOC_NAME_RESERVED` and leaves them out, and `kb4it verify` (`Workflow`) reports them as `reserved_name`. `kb4it serve` answers a missing page with the site's `404.html` and status 404, with its `<base href>` rewritten to `/` so it loads the local files (`webserver.py`; the file on disk is not changed).
- `Builder.create_page_about_app()` builds the about-app page into the build tree; the backend never writes into `source/`.
- `Processor.signature_parts()` lists core settings that shape every page (`markdown`, overrides, hooks, the theme fingerprint, and a hash of the whole `repo.json` minus `NON_PAGE_KEYS` = `workers`, `force`, `fail_on_invalid`, `source`, `target`); their hash is stored as `core_signature` in `kbdict.json`, and a change rebuilds everything (`[PROCESSOR] CORE_SIGNATURE_CHANGED`).
- A template that exists but does not compile raises `ThemeError` (`[BUILDER] TEMPLATE_COMPILE_FAIL name= path= error=`, logged once per build); only missing candidates fall through to the next location.
- The title is the first `# ` line outside fenced and indented code (`util.first_heading`); the same line is left out of the page body and of the body hash.
- Page names from property names and values never start with a dot (`valid_filename`); a name or value that cleans to nothing makes the document invalid (`bad_property_name`, `bad_property_value`).
- `Builder.site_signature()` returns a value that changes when every page must be rebuilt (default empty, which turns the check off). The processor stores it in the database and forces a full recompile when it changes; themes that render site-wide content (navigation, related pages) into every page override it.
- A source whose file name starts with `PROFILE-` (any case) is a profile (`core/people.py` `is_profile`), not a document; its title is the value it describes and `ProfileOf` names the key, and a `Person` key elsewhere is an ordinary property: `step_00_extraction` keeps it out of the database (`srvdtb.people` instead), it gets no page, and the compiler rewrites links to it to the person's page (`md.kb4it_redirects`, from `BuildPlan.profile_pages`). techdoc's quality engine skips such links (`DocInput.profile_docs`).
- Links between documents are scanned in stage 3 (`Processor.document_links()`, only for documents whose body changed) and stored in `kbdict.json` as `links`; `BuildPlan.backlinks` holds the inverse, a document whose backlinks changed is recompiled, and the compiler appends `HTML_BACKLINKS.tpl` ("Linked from") to each article unless `repo.json` has `"backlinks": false`. `kb4it verify` reports `LINK_BROKEN` and `ANCHOR_MISSING` and exits 1.
- Markdown links to other `.md` files (`[text](other.md#anchor)`) are rewritten to the generated `.html` page. A target that is not a source document logs `[COMPILER] LINK_BROKEN` (rewrite logic in `kb4it/core/mdlinks.py`).
- YAML frontmatter values that are null (`Tag:` with no value) become `[]`.
- In Mako templates that emit Markdown, write an H2 as `${'##'}` so Mako does not treat `##` as a comment.

### Editor (`kb4it/resources/editor/`)

The Add page (`add.html`) edits Markdown in CodeMirror 6, offline and from `file://`, in every theme whose `Theme` class sets `add_page = True` and calls `create_page_add()` (techdoc, blog, bookshelf, apphelp; a custom theme sets both, otherwise the editor stays off and `add.md` is a normal page). It follows `repo.json` `editor` (true/false, anything else is an error), with the theme default from `theme.json` `editor`: techdoc on, blog, bookshelf and apphelp off. With the editor on, `add.md` is a reserved source name (`DOC_NAME_RESERVED`, `reserved_name` in `verify`).

- `kb4it/services/addpage.py`: `AddPageMixin`, included in `Builder`. `editor_on(repo, theme)` is the one on/off decision (used by `editor_enabled()` and by `verify`); `theme.json` `editor` must be a boolean (`ThemeError`). `create_page_add()` builds the page (or removes a stale one), `register_add_page(html)` registers it (apphelp overrides it to use its own page wrapping), `editor_keys()` gives the completion data (apphelp adds its vocabulary, `DocType` and `Layout` values), `skeleton_set()` finds the skeletons. A theme's `build_page()` must wrap the page (`<!-- kb4it:theme-html -->`) as it does `search.html`.
- Common templates `PAGE_ADD.tpl` (cards; a theme or an override may replace it) and `EDITOR_DIALOGS.tpl` (one native `<dialog>` per card, the `_edit` dialog for an existing document, data blocks, script tags; never replaced). No UIkit in the editor.
- Editing an existing document: `add.html#edit=<file>&text=<Markdown>` (both URI-encoded) opens the `_edit` dialog with that text (`KB4ITEditor.editFromHash()` then `edit(name, text)`), clears the address, and Save and download use `<file>` as the name. techdoc document pages write that address from the source textarea (`page.js`, links with `data-kb-edit`) when `var['editor']` is on.
- The Add page appends the core `PERSON` skeleton (`common/templates/profile/PERSON-SKELETON.md`, category `person`, `AddPageMixin.person_category()`) to whichever set it uses, unless the set has a `person` id or the theme sets `profile_skeleton = False` (apphelp). The editor reads `add.html#new=<category>&<Key>=<value>&title=<title>` (`E.newFromHash`, `KB4ITFrontmatter.withValues`, `withTitle`, `hashParams`). `KB4ITFrontmatter.fileName` names a text of the `person` category `profile-<slug of the title>.md`; a new profile dialog shows that name in its title (`#kb-file-<cat>`) and on Save before the first save (`showFileName`).
- Skeleton lookup: the first of `<repo>/overrides/templates/skeletons/`, the theme's `templates/skeletons/` and the common set (one generic `DOCUMENT` skeleton) that holds a `*-SKELETON.md`; sets are never merged. Optional `skeletons.json`: a list of `{id, name, description, color, icon}`, whose order is the card order (`icon` only in techdoc); unlisted files are ignored (`SKELETON_UNLISTED`).

Files in `kb4it/resources/editor/`:

- `codemirror.min.js`: the bundle, global `KB4ITEditor.cm` (CodeMirror only). Generated by `scripts/devel/editor/build.sh` from `scripts/devel/editor/` (`entry.js`, `package.json`, lockfile). Only a maintainer who upgrades CodeMirror runs npm; users, CI and releases never do. The generated files (`codemirror.min.js`, `LICENSE`, `THIRD-PARTY-NOTICES.txt`, `VERSIONS`) are committed, and the script fails above 700 KB.
- `kb4it-frontmatter.js` (global `KB4ITFrontmatter`): frontmatter parser, lint, name rules; plain ES2017, no build step.
- `kb4it-editor.js` (adds to `KB4ITEditor`): editor setup, completion, properties pane, toolbar, save. Classic scripts only (`type="module"` is blocked from `file://`). Document data reaches the DOM through `textContent` or `setAttribute`, never `innerHTML`.
- `kb4it-editor.css`.

KB4IT logic stays out of the bundle so changing it needs no npm. No file may call the network (no `http://` or `https://` other than `http://www.w3.org/` namespaces).

`Deployer.deploy_page_assets()` mirrors the folder into `target/resources/editor/` only when an HTML page in the target loads a file from it (`EDITOR_REF`), and removes a stale folder otherwise (`[DEPLOYER] EDITOR_ASSETS deployed=<bool>`).

Tests: `tests/core/test_editor_assets.py` and `tests/core/test_deployer_editor.py` (files, notices, offline scan, deploy), `tests/core/test_editor_setting.py` (the setting, `verify`), `tests/core/test_skeleton_sets.py` (skeleton lookup, `skeletons.json`), `tests/core/test_add_page_core.py` (page, stale page, nav link), `tests/themes/test_editor_themes.py` and `tests/apphelp/test_apphelp_editor.py` (the page in each theme), `tests/js/` (frontmatter logic run with `node`; skipped when node is missing), `tests/browser/` (Playwright and Chromium from `file://` with the network blocked; `test_themes.py` runs a shared subset on all four themes; marker `browser`, skipped when Playwright is missing unless `KB4IT_BROWSER_TESTS=required`, which CI sets in its own job). The user documentation is `help/source/howto-write-document-editor.md` and the Add page sections of the theme reference pages.

### Template transformations

`Builder.apply_transformations()` (in `builder.py`) rewrites HTML from `python-markdown` using Mako template pairs. For each name in `Builder._XFORM_NAMES` (`HTML_TAG_TOC`, `HTML_TAG_SECT1` to `SECT4`, `HTML_TAG_SECTIONBODY`, `HTML_TAG_H2` to `H4`, `HTML_TAG_IMG`), a `_MD` template (source pattern, from common templates) and a `_NEW` template (replacement, from the active theme, its base or the common templates) are loaded, the `_NEW` one rendered with `var['theme']`; `tests/core/test_transformations.py` checks that each `_MD` pattern occurs in python-markdown output. The headings and sections (`H2` to `H4`, `SECT1` to `SECT4`) have default `_NEW` templates in the uikit base and in the common templates; they take their classes from `theme.json` `heading_classes` (keys `h2`, `h3`, `h4`, `sect1` to `sect4`), with techdoc's classes as uikit defaults and plain `kb-h2`... `kb-sect4` as common defaults. A theme overrides a wrapper by shipping its own `_NEW` template (bookshelf does); a pair with no `_NEW` template anywhere is skipped (`has_template()`). This system is used for element-level theming (e.g. wrapping tables, code blocks, or admonitions in theme-specific markup). It is plain string replacement on the page body, so a `_NEW` replacement must not add an attribute the matched element may already carry (the link transformation `HTML_TAG_A` was removed for that reason; style document links with CSS on the body container). Section wrappers use classes, never fixed ids, since they repeat on a page.

Additional system templates (not in the required set): `PAGE_ABOUT_KB4IT` (shows the README, from `kb4it/core/readme.py`: `README.md` of a source checkout, else the package description; badges left out, relative links pointed at the repository, `mermaid` fences and `$` formulas shown as source so the page never loads the render files; fences are matched by character and length, so a four-backtick example holding a three-backtick fence stays whole), `PAGE_ABOUT_APP`, and `PAGE_HELP` for a custom theme that calls `create_page_help()`. The bundled themes build no `help.html`: their Help link is `var['help_url']` (`notice.HELP_ONLINE_URL`, the KB4IT help site), opened in a new window.

### Escaping

A theme with `"autoescape": true` in `theme.json` (all bundled themes) compiles its templates, and their overrides, with `default_filters=["h"]`: every `${...}` is HTML-escaped. Print HTML built by KB4IT or the theme raw with `${value | n}` (page bodies, TOC, datatables, metadata sections, the search box, JSON inside `<script>`), never a value taken from a document or `repo.json` as it is. KB4IT's common templates are always escaped. A custom theme without the key renders as before and logs `[BUILDER] THEME_AUTOESCAPE_OFF` once per build. HTML that theme logic builds in Python and passes to a raw expression must escape the values it holds (`html.escape`); JSON printed inside `<script>` must replace `<` with `\u003c`. `scripts/devel/escape_audit.py` lists every expression of a theme; `tests/themes/test_escaping.py` builds every bundled theme with hostile titles and properties.

HTML output must pass `scripts/devel/validate_html.py` with no error and no warning (only the outdated `<dialog>` polyfill notice is ignored). Write UIkit components as `data-uk-*` attributes (`data-uk-icon`, `data-uk-toggle`, `data-uk-modal`...): UIkit reads both forms and `uk-*` is not HTML. Script tags take no `type="text/javascript"`. Every `<section>` and `<article>` has a heading (a visually hidden one, `uk-hidden-visually`, when the design shows none). The build rewrites `<h2 ` (and the other `HTML_TAG_*_MD` patterns) in pages built through `distribute_md`, so a tag written there must not carry its own `class`. Mark the blocks of every page with `<!-- NAME :: START -->` / `<!-- NAME :: END -->` comment pairs (name in capitals, nested like the markup, inside the same `% if` as the block, never holding document values); every page has `PAGE METADATA`, `STYLESHEETS`, `MAIN CONTENT` and `FOOTER`. `tests/themes/test_html_quality.py::test_block_comments_are_paired_and_mark_the_landmarks` checks pairs, nesting, malformed comments and the landmarks of each theme. See `help/source/howto-create-theme.md#html`.

Raw HTML written in a document reaches the page as written (the trust model is in `help/source/reference-document-format.md`). `"markdown": {"sanitize": true}` cleans each document's compiled HTML with nh3 (`mdconfig.sanitize_html`, allow-list in `SANITIZE_TAGS`/`SANITIZE_ATTRIBUTES`) in the compiler, before KB4IT adds its own markup.

### Mako templates

Templates use Mako syntax:

```mako
${var['repo']['title']}
% for item in var['page']['stats']:
    ${item['label']}: ${item['num']}
% endfor
```

Do not confuse with f-string-like `{var}` placeholders -- those are not interpreted.

### Repo config (`repo.json`)

Strictly required (validated in `Backend._validate_config`, raises `ConfigError` if missing): `source`, `target`, `theme`, `title`.

Common optional fields used by themes: `tagline`, `force`, `workers`, `ignored_keys`, `hidden_properties`, `events`, `logo`, `logo_alt`, `menu`, `datatable`, `admin`, `git`, `git_repo`, `git_server`, `git_user`, `git_branch`, `git_path`. `sort`, `timeline` and `webserver`, found in old sample apps, are read by nothing.

Core optional fields added in 0.9 (all part of `Processor.signature_parts()`, so changing them rebuilds every page): `markdown` (`extensions`, `extension_configs`, `highlight` = `client`|`pygments`|`none`, `pygments_style`, `pygments_style_dark`, `sanitize`), `search` (themes with `"search": true` in `theme.json`), `site_url`, `sitemap`, `feed` (`enabled`, `limit`, `categories`, `full_content`; themes declare `"feed": true|false` in `theme.json`), `og_image`, `overrides` (default `overrides`), `hooks`, `backlinks`; 0.12 adds `seo` (`lang`, `structured_data`, `map`, `index`, `noindex_keys`) and `people` (`keys`, `contact_keys`, `private`). `kb4it create --index yes|no` (and the TUI "Allow search engines" choice, which is required there) writes `seo.index` into the new `repo.json`, merged with the sample's `seo` block; without it nothing is written and the sample `repo.json` files carry no `seo.index`.

`kbdict.json` stores `kb4it_version` and, since 0.10, `kb4it_build` (`version.build_cache_key()`: the build version plus a hash of `git diff HEAD` when dirty); a change of either logs `KBDICT_VERSION_MISMATCH` or `KBDICT_BUILD_MISMATCH` and rebuilds everything. `kbdict.json` fields added in 0.9: `core_signature`, `links` (`{docId: [[target docId, fragment], ...]}`), `deployed` (sorted list of the pages written into the target, kept across `--force` and version upgrades), `events` (`{event page: [docIds]}`; `DocumentTheme.build_events` rebuilds a day, month or year page only when one of its documents changed, its documents differ from this record, there is no record, or its cached copy is missing). 0.12 adds `modified` (`{docId: dateModified}`, see `core/moddates.py`) and `profiles` (`{profile docId: {person, aliases, hash, status}}`, see `core/people.py`). An unreadable `kbdict.json` logs `[BACKEND] KBDICT_CORRUPT` and the build runs as a full rebuild; an unreadable `projects.json` is kept with `quarantine` (`PROJECTS_CORRUPT`).

Edit links (`git`, `git_*`) appear only when `git_ready(repo)` is true: `"git": true` and `git_server`, `git_user`, `git_repo`, `git_branch` set (no `{placeholder}`); templates test `var['git_ok']`. Sample `repo.json` files carry no placeholders other than `{source_directory}` and `{target_directory}`, which `create` fills.

`theme_path` (optional) overrides the name-based theme lookup with an explicit directory. When set, `Frontend.theme_search` skips the source-embedded, user-installed, and built-in lookup chain and uses this directory directly; it must contain a valid `theme.json`. Relative values are anchored to the repository root (the parent of the config file's parent), `~` and `$VARS` are expanded, and symlinks are resolved. Intended for applications that embed KB4IT as a library and ship their own theme without installing it under `~/.kb4it/`. The `theme` (name) field is still required and is used for identification and logging.

`source` and `target` are resolved like `theme_path`: relative values are anchored to the repository root (the parent of the config file's parent). If that path does not exist, the old behaviour (relative to the current directory, `PATH_CWD_RELATIVE`) is used as a fallback. `kb4it create` (CLI and TUI, `Workflow`) writes the absolute paths of `<repo>/source` and `<repo>/target` into `repo.json`; a knowledge base kept in git or built in CI changes them to `"source"` and `"target"` by hand.

`publish_sources` (default `true`): when `false`, the Markdown sources are not copied to the target.

`fail_on_invalid` (default `false`): when `true`, any source document whose frontmatter cannot be read fails the build (`CompilationError` listing every invalid document). Without it, such documents are logged as `DOC_INVALID`, left out of the site and counted as `invalid` in the summary.

**`apphelp` block** (read by the `apphelp` theme only). The page names `search.md`, `topics.md`, `go.md` and `404.md` are reserved for theme pages; a user page with one of these names is reported as `META_INVALID reason=reserved_name`. `index.md` is the landing page and replaces the theme's own landing page:

| Key | Meaning |
|---|---|
| `strict` | Default `true`. Metadata problems (documents whose frontmatter cannot be read, `DOC_INVALID`; unknown vocabulary values, missing required properties, reserved page names) and help ids that point to a missing page or anchor fail the build. `LINK_BROKEN` and `ANCHOR_MISSING` are only warnings. Entries of the contract file that the site does not provide always fail the build |
| `lang` | Language of the generated pages (`<html lang>`) |
| `accent` | Accent colour (CSS value) |
| `about` | When `true`, the theme builds an about page |
| `versions` | `{"enabled": true, "latest": "<label>"}`: build into `target/<version>/` (version = top-level `version`); `Builder.target_subdir()` moves the target and `runtime['dir']['site_root']` keeps the root; `apphelp_versions.publish()` writes `latest/`, `versions.json`/`.js`, root `index.html` and `helpids.js` |
| `contract` | Path to a contract file with the help ids the application expects; checked against the documents. An explicit path that does not exist logs `[APPHELP] CONTRACT_FILE_MISSING` |
| `vocabulary` | Allowed values per property (`Feature`, `Level`, `Platform`, ...) |
| `labels` | Overrides of the UI texts (for example `ts_cause`, `ts_fix`) |

**Type of document (`apphelp`).** Every content page must be classified with `DocType`, the same key and values as `techdoc`, following the Diátaxis framework: exactly one of `Tutorial`, `How-to guide`, `Reference`, `Explanation` (exact spelling). A page without a valid `DocType` is never published: it is left out of the site, the navigation, the search index and `helpids.js` (`[APPHELP] DOC_LEFT_OUT`), and reported as `DOCTYPE_MISSING` or `DOCTYPE_INVALID`, which fails the build when `strict` is on. The optional `Layout` key (`faq`, `tips`, `troubleshooting`) selects a special rendering on top of the type. The old `Kind` key is reported as `META_INVALID reason=replaced_by_DocType_and_Layout`. In the generated site the classification is called "Type of document"; the theme never shows the word Diátaxis. See `kb4it/resources/themes/apphelp/README.md` for all page properties.

The `force` field can also be set per-build via `--force` (CLI) or the TUI; either one turns on `runtime["force_all"]` without changing `params` or `repo`.

### Admin area (`admin`, techdoc only)

`"admin": true` in `repo.json` makes the techdoc theme write an `admin/` subdirectory into the target after deployment. It holds a Backup page (`admin/index.html`) plus two zip files:

| File | Content |
|---|---|
| `<title-slug>_sources.zip` | Every `.md` in `source/`, flat, no assets |
| `<title-slug>_site.zip` | The whole compiled target tree, excluding `admin/` |

`<title-slug>` is `util.slugify(repo["title"])`, falling back to the repo directory name when the title slugifies to nothing. Rename the repository and the old zips are deleted on the next build.

Zips are rebuilt when the build compiled at least one document, when `--force` is used, or when a zip is missing; otherwise the step logs `[ADMIN] ZIP_SKIP` and keeps the existing files. They are written to `var/tmp` first and moved into place, so a half written file is never linked and the site zip never packs itself. The page itself is rewritten on every build and reads size and date off the zips on disk.

The page is written straight to disk by `Theme.build_page_admin()`, not through `distribute_md()`, so it never enters the database, the datatables, the search index or the menu. It is only reachable at `<site>/admin/`. Being unlisted is not access control: on a public server anyone who guesses the URL can download the backups.

Because the page lives one level down, `Theme.relocate_links()` rewrites every relative `href`/`src` in the rendered tree with a `../` prefix. Anchors (`#`), absolute paths and scheme URLs (`http:`, `javascript:`, ...) are left alone. The download links are authored as `admin/<file>.zip` in `PAGE_ADMIN.tpl` so they end up correct after the rewrite.

### Key data structures

- **`runtime`** -- the live build state, accessed via `backend.get_dict("runtime")` or `backend.get_value("runtime", key)`. Holds `theme`, `dir` (`DirPaths`, including `root`, the repository root), `docs` (`DocsInfo`), `logfile`, and `force_all`: the build rebuilds everything because `--force` or `repo.json` `force` asked for it, or because the cache was unreadable or from another version (`params` and `repo` stay as given; the processor reads `params["force"] or runtime["force_all"]`, techdoc's backups read `force_all`). **Does NOT hold** `ncd`, `nck`, `K_PATH`, `KV_PATH` anymore -- these moved to `BuildPlan`.
- **docId** -- a document's file name with its extension (`backup.md`); `util.html_id_for()` gives its page name.
- **Processor steps** (stage 3): `step_00_extraction` reads every frontmatter, fills the database and computes the hashes; `step_01_analysis` compares with the previous `kbdict.json` and produces the `BuildPlan`; `step_02_transformation` prepares the documents and key pages to compile in `var/tmp`.
- **`BuildPlan`** (in `kb4it/services/processor.py`) -- dataclass produced by `Processor.step_01_analysis()`. Fields: `docs_to_compile`, `K_PATH` (`[(key, values, compile_flag), ...]`), `KV_PATH` (`[(key, value, compile_flag), ...]`), `force_kv_pairs`, `force_all`, `invalid_docs` (`[(docId, reason), ...]`), `name_clashes` (pages differing only by case), `backlinks`. Exposes `doc_count`, `key_count`, `kv_count`, `invalid_count` properties. Access via `backend.get_plan()`.
- **`AnalysisResult`** (in `kb4it/services/processor.py`) -- dataclass passed explicitly between `step_01_analysis` and `step_01_01_decide_keys_compilation`. Carries the `force_kv_pairs` set.
- **`kbdict`** (`KBDict` TypedDict) -- the persisted compilation cache at `<repo>/var/db/kbdict.json`. Maps docs to body/metadata hashes and metadata key/value indices for incremental compilation.
- **`Database` (`srvdtb`)** -- in-memory per-docId map of `{key: [values]}` plus `keys` (all / blocked / theme / ignored / hidden) and several lookup caches. `hidden` is `repo.json` `hidden_properties` (`hidden_properties()` checks it is a list of names; `Backend._validate_config` and `repocheck` call it): `build_page_properties()` leaves those keys and the ignored ones out of `properties.html`, and `Builder` leaves them out of `kb.keys.menu` (the techdoc Properties submenu); their property and value pages are still built. `Title`, `SystemPage`, `Date` and `Modified` are blocked (`BLOCKED_KEYS` in `kb4it-frontmatter.js` mirrors the list); `Title` is also always ignored.
- **`ENV`** (`kb4it/core/env.py`) -- `APP` (name, version, build version, author, ...), `SYS` (Python, platform, process), `CONF` (root, user dir, max workers), `LPATH` (per-user paths under `~/.kb4it` or `$KB4IT_HOME`), `GPATH` (package resources, common, templates, themes, bases), `FILE` (log file).

### Backward-compat shim

`Backend.get_value("runtime", "ncd"|"nck"|"K_PATH"|"KV_PATH")` redirects to the BuildPlan so the techdoc/blog themes' existing reads keep working. New code should use `backend.get_plan()` directly.

Removed in 0.10.0: `KB4IT.get_service("Processor"|"Compiler"|"Deployer")` (use `backend.pipeline`), `compiler.set_progress_callback` and `set_compile_start_callback` (pass the callbacks to `KB4IT(params)`), and `var['repo']['updated']` (templates read `var['updated']`; `var['repo']` is a copy). `Builder.theme_var` is set per builder in `_initialize`; the shared class-level dict is gone.

### Services

Long-lived services extend `kb4it.core.service.Service`: `start(app)` sets `self.app` and `self.log`, then calls `_initialize()` (override it for setup and sibling lookups with `self.get_service("Backend")`); `end()` calls `_finalize()`. To add one, create `kb4it/services/<name>.py` and register it in the services dict of `KB4IT` in `core/main.py` (or `app.register_service(name, instance)`). A service that lives for one build belongs in `Pipeline`, with its collaborators passed in. Outside a service, get a logger with `kb4it.core.log.get_logger(name)`.

### Error handling

Services raise typed exceptions (`ConfigError`, `ThemeError`, `CompilationError`, `KB4ITError`). `main.py:run()` catches them at the top level and calls `self.stop(error=True)` once. Services must **not** call `app.stop()` directly.

### Logging

Stage names and structured events use `[<COMPONENT>] EVENT key=value` form, e.g.:

- `[WORKFLOW] STAGE n=3 name=process_sources`
- `[PROCESSOR] ANALYZE doc=foo.md body=True meta=False title=False not_cached=True compile=True`
- `[BACKEND] CONFIG_LOADED`
- `[BUILDER] TEMPLATE_NOT_FOUND name=PAGE_KEY`

Timings are not logged. `kb4it build --trace` writes them to `var/log/trace.json` and logs only `[WORKFLOW] TRACE path=...`.

Wrap every `key=value` detail in `kb4it.core.log.q()`: it puts a value in double quotes when it has spaces, quotes or `=` (`reason="boom in run"`), so each line splits on spaces. Numbers need no `q()`.

Every KB4IT logger is under the `kb4it` logger: `get_logger("Backend")` is `kb4it.Backend`. `setup_logging()` puts the console and file handlers there and sets `propagate = False`, so the root logger stays the caller's (TUI, `kb4it serve`, a Python program); `reset_logging()` removes them and restores propagation. A handler that must see every KB4IT record goes on `kb4it_logger()`, not on the root. The same handlers sit on the loggers of the libraries in `LIBRARY_LOGGERS` (`MARKDOWN`, `PIL`) behind a filter that lets through only their warnings and errors. The file always logs at DEBUG (the `kb4it` logger is at DEBUG whenever there is a file); `-L` sets only the console handler, and an unknown level warns `[LOG] LEVEL_UNKNOWN` and uses INFO. `<repo>/var/log/kb4it.log` keeps `LOG_KEEP` (3) earlier builds as `kb4it.log.old`, `kb4it.log.old.2`, `kb4it.log.old.3` (`rotate_log()`). A failed command prints `Log: <path>` on stderr, the file `current_log_file()` names. Per-value database lines are not logged; the processor writes one `[DATABASE] DOC_KEYS doc= keys= values=` line per document. A file line reads `time | LEVEL | thread | logger | module:line | message` (time `%Y-%m-%d %H:%M:%S`), a console line the same without the time: the logger without its `kb4it.` prefix, `compile_N` for the compiler workers, `kb4it-build` for the TUI build. An error logged with `exc_info=True` shows its traceback in the file and one line on the console; `extra={"file_only": True}` keeps a record off the console (`main()` logs `[CONTROLLER] UNEXPECTED_ERROR` that way). Use `exc_info=True` on the error line of every `except Exception`.

### Key runtime paths

| Path | Purpose |
|---|---|
| `~/.kb4it/` | Root of all per-user KB4IT data |
| `~/.kb4it/var/` | Var directory (lock, work, logs) |
| `~/.kb4it/var/log/` | Temporary log of each run, `kb4it.log.<uuid1 time>`, until the backend copies it into `<repo>/var/log/kb4it.log` (rotated to `kb4it.log.old`) and removes it; a run without a repository removes it at `stop()`, a failed one keeps it, and every start removes those older than `TEMP_LOG_MAX_AGE_DAYS` (7, `core/log.py`) |
| `~/.kb4it/var/projects.lock` | Registry lock, held while `projects.json` is written |
| `~/.kb4it/var/create-<digest>.lock` | Lock of one `kb4it create`, per new repository path; every start removes those older than `CREATE_LOCK_MAX_AGE_DAYS` (7, `core/lock.py`) that it can lock |
| `<repo>/var/kb4it.lock` | Build lock of one repository |
| `~/.kb4it/opt/` | Opt directory |
| `~/.kb4it/opt/resources/` | Local resources |
| `~/.kb4it/opt/resources/themes/` | User-installed themes |
| `~/.kb4it/projects.json` | TUI project registry |
| `<repo>/var/db/kbdict.json` | Per-repo compilation cache |
| `<repo>/var/tmp/` | Compiler scratch (Markdown -> HTML fragments) |
| `<repo>/var/cache/` | Hashed HTML cache for incremental builds |
| `<repo>/var/thumbs/` | techdoc Gallery thumbnails, kept between builds |
| `kb4it/resources/` | Built-in assets relative to the installed package |
| `kb4it/resources/common/` | Common assets (templates, images, appdata) |
| `kb4it/resources/common/templates/` | Global template fallbacks |
| `kb4it/resources/common/images/` | Common images |
| `kb4it/resources/vendor/` | Shared third-party and KB4IT libraries, one folder each (`highlight`, `uikit`, `datatables`, `search`); themes list theirs in `theme.json` `assets` |
| `kb4it/resources/themes/` | Built-in themes |

## Terminal User Interface (TUI)

KB4IT ships with a full-featured TUI built on [Textual](https://textual.textualize.io/). It auto-launches when `kb4it` is run with no arguments in an interactive terminal.

### Screens

| Screen | Description |
|---|---|
| **Main** | Project list with actions: New, Import, Delete, Themes, Apps, Quit |
| **CreateProject** | Select theme, app template, enter name + path; runs `create` workflow |
| **ImportProject** | Browse to existing `repo.json`, assign display name, add to registry |
| **Project** | Per-project actions: Compile, Force Compile, Project Info, List Source Files, Explore Keys & Values, View Build Log, Settings Reference, Edit repo.json, Browse Local, Browse via Web Server |
| **SettingsReference** | Every `repo.json` key of the project's theme with its default, meaning and the project's value; read from the help (`kb4it/tui/repo_options.py`) |
| **RepoEditor** | `TextArea` on `repo.json`; Save only after `kb4it/core/repocheck.py` `check_repo()` passes on the current text |
| **Build** | Live progress bar + real-time log output, copy-to-clipboard |
| **Explorer** | Three-pane metadata browser (Keys -> Values -> Documents) with document viewer |
| **LogViewer** | Build log with level filters (All / Info / Warnings+ / Errors only) |
| **Info** | Shows `repo.json` contents |
| **FileList** | Shows source documents with sizes |
| **Themes/Apps** | Browser for installed themes and their app templates |
| **WebServer** | Built-in HTTP server on `127.0.0.1` (auto port-scan from 8642) |

### Compiler callbacks

A build takes its callbacks as parameters: `KB4IT(argparse.Namespace(..., progress_callback=fn, compile_start_callback=fn))`. The controller moves them out of `params` into `KB4IT.callbacks` (`CALLBACK_PARAMS`), and the pipeline gives them to that build's Compiler:
- `progress_callback(basename, rc)` -- called per compiled doc
- `compile_start_callback(total)` -- called once with the number of documents

### Settings screens

`kb4it/tui/repo_options.py` reads the settings tables of the help: `reference-repo-json.md` (sections `required`, `optional`, `markdown`, `people`, `seo`, `feed`) and the `settings` section of `reference-theme-<theme>.md`. A table counts when its first column is `Key` or `Setting` and its last `Meaning`; its `Values` and `Default` columns, found by header name, fill the values and the default; a code sample right before it (`"seo": {`) names the block of its keys, and a paragraph before it naming `theme.json` excludes it. It reads the built pages in `kb4it/resources/help/` and falls back to `help/source/*.md` in a checkout without them (CI). So a new `repo.json` setting shows in the TUI once its row is in those tables. `kb4it/core/repocheck.py` `check_repo(text, config_path)` runs the build's own checks (`check_editor_setting`, `mdconfig.load_settings`, `site_url`, `load_seo`, `load_profiles`, `load_dates`, `check_target`, the theme lookup of `Frontend.theme_search`) and checks that the hooks file exists without running it; a new check in `Backend._validate_config` belongs there too.

### Clipboard

`kb4it/tui/clipboard.py` uses the platform's tool found on `PATH` (`wl-copy`, `xclip`, `xsel` on Linux; `pbcopy` on macOS; `clip.exe` on Windows, fed UTF-16), falling back to the OSC 52 escape sequence. Screens call it as `clipboard._copy_to_clipboard`, so tests patch that one module. `KB4ITTUI.copy_to_clipboard` (Ctrl+C on selected text, copies in an `Input`) uses the same tools through `clipboard._copy_with_tools`. Logs and tables are `SelectableRichLog` and `SelectableDataTable` (`kb4it/tui/widgets.py`), which add mouse selection to the Textual widgets.

### Project registry

The TUI reads/writes `~/.kb4it/projects.json`, a JSON file with:
```json
{"projects": [{"name": "My Project", "config": "/path/to/repo.json"}, ...]}
```

Projects are registered automatically by `kb4it create` and manually via ImportProjectScreen.

## Source documents

KB4IT consumes Markdown files only (`.md` / `.markdown`). Each must begin with a YAML frontmatter block, followed by an H1 heading used as the document title.

A document that does not meet this (`missing_frontmatter`, `missing_frontmatter_close`, `invalid_frontmatter`, `missing_h1_title`, `yaml_error line=<n> col=<n> <problem>`, `bad_property_name key=<k>`, `bad_property_value key=<k>`) is logged as `[UTIL] DOC_INVALID`, left out of the site and recorded in `BuildPlan.invalid_docs`. Quote values that contain `: ` (for example `Project: "Phase 2: rollout"`), otherwise YAML reads them as a nested mapping.

```markdown
---
Author: Tomas Virseda
Category: Procedure
Date: 2026-05-19
DocType: How-to guide
Tag: tag1, tag2
---

# Document Title

## Section
...
```

Frontmatter rules and the controlled vocabulary for `Category`, `WorkType`, `DocType`, semantic properties (`OS`, `Product`, `Database`, ...) live in the `kb4itdoc` skill, shipped as `kb4it/resources/skills/kb4itdoc/SKILL.md` (user help: `help/source/howto-write-with-ai-assistant.md`). `tests/themes/test_kb4itdoc_skill.py` checks that its skeleton table, Category/WorkType pairs and core keys match the techdoc skeletons and `logic/quality.py`; when either side changes, change the other. In techdoc every document has a `WorkType`: `Knowledge` (with Category Procedure, Note, Post, Report or Template) or a record type (`Change`, `Incident`, `Task` with `Record`; `Meeting` with `Minutes`); `logic/records.py` `work_type()` returns `''` for `Knowledge`. Multi-value strings are comma-separated. `Title` must come from the `# H1`, not the frontmatter -- a warning logs and ignores any `Title:` key in frontmatter. `Summary` (`documents.TEXT_KEYS`) is free text: read whole, never given property pages. techdoc does not use it any more: `Builder.describe()` returns an old `Summary` or the first paragraph; apphelp still requires it.

**Contract with editors.** `kb4it/resources/themes/techdoc/contract.json` is what an editor of techdoc documents (such as [syspad](https://github.com/t00m/syspad)) must agree on: properties, values, date keys, skeletons, and Markdown and frontmatter examples with KB4IT's result. `scripts/devel/contract.py` writes it from the sources of truth (`theme.json`, the skeletons, the skill's Section 12, `RESERVED_DATES`, `parse_markdown_attributes`, `MarkdownSettings`); never edit it by hand. `tests/themes/test_techdoc_contract.py` fails when it is out of date: review what changed, run the script, and refresh the copy in syspad. Add an example to the script with each change to the Markdown or frontmatter rules. Raise its `FORMAT` only when a key changes its meaning or goes away.

`Date` is optional. Undated documents are kept and sorted after the dated ones; the datatables list them with an empty date cell. `Modified` (optional, same forms) is the explicit last-modified date, see `core/moddates.py`.

`Date` values are parsed by `guess_datetime` in `core/dates.py` (re-exported by `core/util.py`), which accepts the common separated forms (`YYYY-MM-DD`, `DD/MM/YYYY`, `YYYY.MM.DD`, ISO `T` variants, with optional time) plus the compact `YYYYMMDD` and `YYYYMMDDHHMMSS` forms used in MiAZ filenames. A `Date` that no pattern matches yields `None` and is treated as missing.

## Dependencies

- Python >= 3.11, < 4.0, on GNU/Linux, macOS and Windows (CI runs all three with 3.11, 3.13, 3.14 and 3.15). Platform-specific code is limited to `kb4it/core/lock.py` (flock/msvcrt), `kb4it/core/env.py` (platform description) and the TUI clipboard; `KB4IT_HOME` relocates `~/.kb4it`.
- `Mako==1.4.2` -- templates.
- `argcomplete>=3.0` -- shell completion (`kb4it/core/completion.py`, the `# PYTHON_ARGCOMPLETE_OK` marker in `core/main.py`); `enable()` is a no-op without it.
- `Markdown>=3.5` -- Markdown -> HTML, with `extra`, `admonition`, `toc`, `sane_lists` extensions always on, plus KB4IT's own `RichContentExtension`, `ListIndentExtension` (lists nested by two or three spaces), `BlockBreakExtension` (lists and tables right after text) and `MdLinkExtension`; `repo.json` `markdown.extensions`/`extension_configs` add more (`kb4it/core/mdconfig.py`, checked at config load). `pymdown-extensions>=10.0` is a dependency too: every sample app's `repo.json` turns on `pymdownx.superfences`, `pymdownx.tasklist` and `pymdownx.tilde` (without subscript), and the four themes style `li.task-list-item` (the checkbox replaces the bullet). Optional extra `KB4IT[extras]` installs `nh3` (for `markdown.sanitize`); with `pymdownx.superfences` or `pymdownx.highlight`, `all_configs()` sets `pymdownx.highlight.use_pygments` from `highlight`. `kb4it verify` warns `MD_FENCE_IN_BLOCK` (fence inside an indented block, without superfences) and, while `sanitize` is off, lists `DOC_RAW_SCRIPT` (information).
- `PyYAML>=6.0` -- frontmatter parsing.
- `Pygments>=2.15` -- build-time code highlighting (`markdown.highlight: pygments`).
- `lxml` -- XML parsing for post-processing.
- `Pillow>=10.0` -- image thumbnails of the techdoc Gallery page.
- `rich>=14.2.0` -- terminal formatting (used by TUI and log output).
- `textual>=6.7.0` -- TUI framework (6.7.0 is the first release where mouse selection and Ctrl+A work as the TUI expects).
- Mermaid and KaTeX are bundled browser files in `kb4it/resources/render/`, not Python dependencies. `scripts/devel/fetch_render_assets.sh` downloads the versions pinned in `kb4it/resources/render/VERSIONS` (needs network; run it only to update them).

## Conventions for contributions by AI assistants

- **Never use the em dash (U+2014).** Use a comma, semicolon, colon, or rewrite the sentence.
- **Git workflow.**
  - Commit when a piece of work is done; do not wait to be asked.
  - One-line Conventional Commits message: `type(scope): description`, types `feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `chore`, `build`; omit the scope for project-wide changes; description in lower case, imperative, no full stop, describing the change.
  - No trailer lines (no `Co-Authored-By`, no `Claude-Session`).
  - Creating branches and merging are allowed.
  - Never push. A PreToolUse hook (`.claude/hooks/git-guard.py`) enforces this.
  - Stage files by name, never `git add .` or a whole directory. Never commit `.claude/` (it is in `.gitignore`).
  - One commit per kind of change; a mixed commit takes the type of the main change, or is split if the split is clean.
  - After a fix or a feature, add an entry to `CHANGELOG.md` under `## [Unreleased]`, in Keep a Changelog format (`### Added`, `### Changed`, `### Fixed`, `### Removed`).
  - Never change anything on GitHub (settings, Pages, releases, issues, pull requests, comments) without asking first; explain the change and give the command.
  - If a hook or guard blocks a git command, do not work around it; use another way that respects the rule, or tell the user.
- **Save analysis responses and plans** under `responses/` using the `kb4itdoc_md` skill (KB4IT Markdown format). `responses/`, `docs/` (specs and plans) and `claude/` (agent skills) are local working folders: git-ignored, never tracked, never referenced from tracked files.
- **Match KB4IT's existing log style** (`[<COMPONENT>] EVENT key=value`).
- **Prefer dataclasses + typed exceptions over runtime side-channels** when adding new cross-service communication. A service that belongs to one build takes its collaborators in its constructor (see `Pipeline`) instead of `get_service`; a build's decisions go into `runtime` or the build's objects, never into `params` or `repo`.
- **Module size.** No module under `kb4it/` is over 600 lines (theme `framework/` folders and `kb4it/resources/vendor/` aside); `tests/test_module_size.py` enforces it. Split by concern, and when a name moves, keep the old import path working (`tests/test_public_names.py` lists the names of `kb4it.core.util` and `kb4it.tui.app`).
- **Types.** The modules that `scripts/devel/typecheck.sh` lists pass `mypy --strict`; keep them annotated, and add a module to the list when it is fully annotated.
- **Shared theme code.** Code that two document themes need goes into `kb4it/services/themekit/`, with a class attribute or hook method for each difference, not into a copy in each `theme.py`; templates two UIkit themes share go into `kb4it/resources/bases/uikit/templates/`.
- **Templates are Mako** -- `${var}` and `% for`/`% if`, never `{var}` or `{include:...}`.
- **`ENV` is frozen** after `env.py` finishes initializing. Do not attempt to write to it from services; raise an `ENV is frozen` error early at runtime.
- **Time every step that can be slow** with `@timeit` or `with trace.span(name):`. Timings go to the trace (`--trace`), never to the log.
- **TUI screens** live in `kb4it/tui/screens/`, one module per screen or pair of small screens, as Textual `Screen` subclasses; a new screen is added to `kb4it/tui/app.py`'s imports and `__all__` only if outside code needs it by that path.
- **CLI actions** require three touches: (1) argparse subparser in `main.py`, (2) dispatch `elif` in `KB4IT.run()`, (3) method on `Workflow` service in `workflow.py`.
- **User help.** `help/` is the user documentation, an `apphelp` knowledge base published to https://t00m.github.io/KB4IT/ by `.github/workflows/help.yml`, which builds it with the KB4IT of the same commit. When a change alters what users see (commands, `repo.json` keys, document rules, theme behaviour, the TUI), update the matching page in `help/source/` in the same change, and check it with `kb4it verify help/config/repo.json`. `help/source/dev-help.md` describes how to write the pages.
