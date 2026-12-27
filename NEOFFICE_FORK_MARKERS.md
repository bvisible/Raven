# Neoffice fork markers

This repository is a **fork of [The-Commit-Company/raven](https://github.com/The-Commit-Company/raven)**
(`bvisible/raven`, branch `version-15`). Every change Neoffice makes to code that is not ours
carries a `//// Neoffice` comment saying **why**, so that `grep -rn "////"` maps the whole
divergence before an upstream merge.

**Common base with upstream:** `v3.3.0` since 2026-12-27 (below). The first one with v3 was `e890308e96`
(2026-09-25, upstream `main` after v3.0.0), merged into `origin/version-15` on 2026-09-30 with the v3 port (#567). Upstream has no `version-15`
branch. Before that merge the base was `dfde9b1e4a8e1da526a63891e78b5d31404b38d7` (2026-01-12,
tagged **v2.7.1**). Everything on `origin/version-15` that is not in upstream `main` is Neoffice
work.

**Merged on 2026-12-27:** upstream `v3.3.0` (`a3ff80b94`, 92 commits) went in whole; the common base is now `v3.3.0` and
`fork_markers.py check --base v3.3.0` maps the divergence. (Another merge, `b784fbbe5`, came between this one and October's.)
- Kept off: the **year recap** (`show_year_recap` defaults to 0 and the patch that turns it on is a bare `return`): it ranks the
  people who write the most by name and announces Raven's releases. A site turns it on by its box in Raven Settings.
- Not shown: upstream's **app switcher** (`AppSwitcher.tsx` exports the plain logo in Neoffice): the cockpit around the app is
  the only switcher.
- Taken as upstream wrote it: GIFs by KLIPY (nothing is called until a site types its key; Tenor is gone), voice notes (two
  touches of ours: the dot and the square of the recorder wear the design system's signal), location sharing (map tiles of
  tile.openstreetmap.org, asked by the browser of the person who opens the picker, and only then; the message keeps an image on
  our server), contact cards, mute, timed status, scheduled messages with files.
- Given back to upstream: `raven/public/icons/`, `raven/public/manifest/` and `apps/web/public/splash_screens/`, which nothing of
  ours names any more; our `icon-intern-chat.jpg` is deleted; the `linkpreview` dependency and our guard around
  `server_script_enabled` are gone with upstream's own version of both.

**Merged a third time on 2026-10-29:** upstream `v3.2.0` (`5a5e4c48e`, 41 commits) went in; the common base is now `v3.2.0` and `fork_markers.py check --base v3.2.0` maps the divergence. Nothing we dropped or kept below changed; the unique (workspace, user) constraint of 3.2 is the reason `open_workspaces.join_open_workspaces` ignores a duplicate.

**Merged again on 2026-10-25:** upstream `main` at `0de8cea54` (3.1.0, 200 commits) went into
`version-15`; the common base is now `0de8cea54` and `fork_markers.py check --base 0de8cea54` maps
the divergence. What the merge dropped on purpose: `apps/mobile/` (the mobile app lives in
`neoffice-mobile`; upstream deleted its own, #2309), `frontend/`, the root `app.json` and `ios/`
(dead remains of before v3), and the module onboarding of the desk workspace (upstream removed
it). What it kept on purpose: the desk chat widget (below), `apps/native/` as upstream ships it
(nothing builds it here), and no first-admin setup screen (`install.py`, `raven_settings.json`).

This file is the **manifest**: it carries the entries for files that cannot hold a comment —
JSON, binaries, symlinks, bundled assets — plus the notes that belong to a whole directory.

## Contracts: what the next merge must not undo

`fork_contracts.py` of `bvisible/neoffice-ci` judges this table on every push. Red: remove it again (marked), or change the row and
say why; never delete a row to get a green run.

| Contract | Rule | Pattern | Why |
| --- | --- | --- | --- |
| `raven/api/threads.py` | present | `frappe\.only_for\("Raven User"\)` | #4158: a raw query ignores the role permissions; the lists ask for the role first |
| `raven/api/notifications.py` | present | `frappe\.only_for\("Raven User"\)` | #4158, same |
| `raven/api/mentions.py` | present | `frappe\.only_for\("Raven User"\)` | #4158, same |
| `raven/api/search.py` | present | `frappe\.only_for\("Raven User"\)` | #4158, same |
| `raven/api/raven_message.py` | present | `frappe\.only_for\("Raven User"\)` | #4158, same (saved messages, unread counts) |
| `raven/api/raven_channel.py` | present | `frappe\.only_for\("Raven User"\)` | #4158, same (list of channels) |
| `raven/permissions.py` | present | `^def is_portal_account\(` | a portal account never enters the chat nor reads its directory |
| `raven/api/raven_message.py` | present | `^def get_messages_with_dates\(` | the desk chat widget reads its messages there; upstream removed both |
| `raven/public/js/raven.bundle.js` | present | `raven_chat` | the desk chat widget is kept |
| `raven/public/js/raven.bundle.js` | absent | `startsWith\(.16.\)` | the docked chat opens on Frappe 16 too: upstream's guard made the menu's entry do nothing there |
| `raven/raven/doctype/raven_settings/raven_settings.json` | present | `"fieldname": "show_raven_on_desk"` | the box that shows the widget on the desk |
| `raven/raven/doctype/raven_settings/raven_settings.json` | present | `nFirebase` | we push through our own Firebase project |
| `raven/hooks.py` | absent | `^app_include_icons` | it would load the Raven mark into the desk, beside our own icon |
| `raven/patches/v3_0/add_native_oauth_redirect.py` | present | `^\treturn$` | our OAuth client is the Neoffice mobile app's; upstream's app must not sign in with it |
| `raven/patches/v3_0/show_year_recap_by_default.py` | present | `^\treturn$` | the year recap stays off until a site ticks its box |
| `apps/web/src/components/layout/PrimarySidebar/AppSwitcher.tsx` | present | `export default FRAPPE_INTEGRATION \? RavenLogo : AppSwitcher` | the cockpit is the only app switcher |
| `apps/web/src/components/features/ChatInput/RecordingMeter.tsx` | absent | `bg-surface-red-6 animate-pulse` | design system §6.21: never red while listening, no endless pulse |

## raven

### Repository-level facts

- **Product name.** Upstream's app is *Raven*; Neoffice shows it as **Business messaging**
  (« Messagerie d'entreprise »), the name the cockpit's menu gives it, with the brand's hand-drawn chat bubble
  (`/assets/neoffice_theme/icons/streamline/chat-bubble-text.svg`) as its icon everywhere: hooks, desk widget,
  timeline button, the SPA, the PWA (Jérémy, 27.10; maintenance#1884). It was **Synk** from 2026-01-03 to
  2026-10-27: comments and the theme's file names (`icons/synk/`) still say so. The module names,
  routes (`/raven`), doctype names (`Raven Message`, `Raven User`, …) and the `raven` app name are
  deliberately **unchanged** — only user-visible strings and the mobile bundle id move.
  Bundle id / OAuth redirect scheme: `io.synk.app` (upstream: `raven.thecommit.company`).
- **commit-the-build.** Upstream gitignores the vite output and rebuilds on every instance.
  `yarn build` OOM-kills a 4 GB Neoffice instance, so GitHub Actions builds it and the artefacts
  are committed (`e47b794fe`, 2026-05-07). Consequences: `raven/public/raven/**`,
  `raven/www/raven.html` and the `.gitignore` lines that used to exclude them.
- **Frappe Shell Native.** `/raven` renders the same chrome as `/app/home` (`1c1c81edc`,
  2026-05-11; then the shared NeoCockpit, `549919c71`, 2026-06-10). Adds `raven/api/boot.py`,
  `frontend/src/components/layout/frappe/*`, and rewrites `raven/www/raven.py`.
- **AI.** `raven/ai/` gains local-LLM support (LM Studio / Ollama, `7cdc45189`), a NORA model
  provider (`6375b651f`) and a pending-action confirmation workflow. Upstream supports OpenAI only.
- **Mobile.** The mobile app is `neoffice-mobile` (a separate repository); its OAuth client is
  made by `neoffice_theme.mobile.ensure_all_oauth_clients`, which is why `get_client_id` hands out
  the configured client and the 3.1 patch `add_native_oauth_redirect` is skipped (marked in code).
  Its push tokens go to `neoffice_theme`'s Mobile Device registry instead of Raven Cloud.
- **No setup screen.** Upstream 3.1 opens a first-admin setup flow on a new site. We provision the
  space ourselves, so `after_install` sets `Raven Settings.setup_completed` and the DocType
  defaults of `setup_completed` and `Raven User.onboarded` are `1`.

### Built assets — `raven/public/raven/**` (committed build output)

The whole tree is **generated** by `vite build` from `frontend/` and committed on purpose
(commit-the-build, above). Upstream gitignores it. **Never edit anything under it** — the next
build reverts it. The Neoffice divergence it contains is marked in the sources:
`frontend/index.html`, `frontend/src/**`, `frontend/public/**`.

The first cell of the header must read `Artifact`: `fork_markers.py` takes the paths of this table from
that exact word, and a table headed `Path` is prose to it. Headed `Path`, it asked for a marker on the
hash lines of `index.html` and `www/raven.html` after every rebuild (24 hunks, 2026-10-02).

| Artifact | Note |
|---|---|
| `raven/public/raven/assets/**` | vite chunks, hashed. Pure build output. |
| `raven/public/raven/index.html` | Generated from `frontend/index.html`. Carries a `////` header that is regenerated with it. |
| `raven/public/raven/frappe-push-notification.js` | Verbatim copy of `frontend/public/frappe-push-notification.js`. Same. |
| `raven/public/raven/sw.js` | Workbox service worker, generated by `vite-plugin-pwa`. Pure build output. |
| `raven/public/raven/manifest.webmanifest` | PWA manifest, copied by `vite build` from `apps/web/public/manifest.webmanifest` (see the JSON table below). Pure build output: rebuild, never edit. |
| `raven/public/raven/safari-pinned-tab.svg` | Verbatim copy of `frontend/public/safari-pinned-tab.svg`, which is **unchanged from upstream** — it only appears in the diff because the build output is committed. The `////` note lives in the **source** file so that every rebuild carries it into the copy; that is the only reason an otherwise-untouched upstream file carries a marker. |
| `raven/public/raven/splash_screens/**` | Copies of `apps/web/public/splash_screens/**` (upstream's). Not referenced: the launch images are the theme's. |
| `raven/www/raven.html` | Generated from `frontend/index.html` by `yarn copy-html-entry`. Carries the same regenerated `////` header. |

### Binary files

A binary diff has no line a marker could sit on, so `fork_markers.py check` excuses a binary we add
or change only when this manifest names it, or when a pattern of this table matches it
(neoffice-maintenance#414). Measured from the common base above, these are all of them.

| Binary | Why |
|---|---|
| `raven/public/raven/splash_screens/*` | Copies of upstream's `apps/web/public/splash_screens/`, made by `vite build` (commit-the-build, above). Never edit them: rebuild. |
| `raven/public/raven-logo.png` | Synk wordmark. |
| `raven/public/fonts/*` | The fonts of the desk chat widget's stylesheet (`CalSans`, `NewsreaderVariable`), **kept** with the widget that upstream removed (decision of 2026-10-25). |
| `raven/public/favicon.ico` | The same `apps_v2` tile at 128 px (PNG data, as upstream's was). No longer the `favicon_ico` fallback of `www/raven.py` since 2026-10-08 (the theme's `icon-48.png` is). `raven/public/raven_logo.svg` carries the same tile and its own marker; the rail shows the theme's `chat-bubble-text.svg` instead (the About panel, which shows `raven_logo.svg`, is hidden in Neoffice). |

### Bench bundle — `raven/public/js/raven.bundle.js`

Not commentable for the marker tool (`.bundle.js`), but it **is** source: the desk chat widget
entry point, recompiled on each instance by `bench build --app raven`. Neoffice divergence
(`4b543c6b9` + `49527d053`, 2026-06): the widget is mounted **docked** next to the NeoCockpit
rail instead of floating at the bottom of the page, and the mount is gated on
`frappe.boot.neoffice_cockpit` rather than on a DOM class — the class is added late, so the
floating launcher flashed under the cockpit on every page load. The React side of that change
is marked in `raven/public/js/raven_chat/**` and `raven/public/scss/raven.bundle.scss`.

### DocType / fixture JSON

| File | Neoffice change |
|---|---|
| `apps/web/public/manifest.webmanifest` | The PWA's manifest (JSON, no comment syntax): name « Messagerie d'entreprise » and short name « Messagerie » (**Synk** until 2026-10-27), a French description, `lang` `fr`, the cream paper `#FAF3EA` for the background and theme colours, and the icons of neoffice_theme, `/assets/neoffice_theme/icons/synk/icon-*.png` and the two maskable ones (2026-10-08, maintenance#1316). The v3 merge had brought back upstream's "Raven" name and black colours. `src/installIdentity.test.ts` keeps it so. |
| `raven/raven/doctype/raven_user/raven_user.json` | `time_format` default `12-hour` → `24-hour`, the reason in the field's own `description`: our customers are in Suisse romande, where nobody reads a 12-hour clock. `onboarded` (upstream 3.1) defaults to `1` instead of `0`: nobody meets the profile step of the setup flow we never show (decision of 2026-10-25). |
| `raven/raven/doctype/raven_settings/raven_settings.json` | `push_notification_service` options `Frappe Cloud\nRaven` → `Frappe Cloud\nFirebase\nRaven` (`47b8b2243`): we self-host and push through our own Firebase project, not Raven Cloud. Labels name the app « the business messaging » (Synk until 2026-10-27; the tab « Synk Mobile » is « Mobile app »). `show_raven_on_desk` (Check, default 1, in `field_order`) is kept although upstream removed it with the desk widget: `boot.py` hands it to the desk as `show_raven_chat_on_desk`, which shows the Synk icon in the cockpit's rail. `setup_completed` (upstream 3.1) defaults to `1` instead of unset (no setup screen, decision of 2026-10-25). `show_year_recap` (upstream 3.3) defaults to `0` instead of `1` (2026-12-27, see the merge record). `modified` was moved to `2026-12-27 12:00:00` so that the change is imported. |
| `raven/raven/doctype/raven_ai_pending_action/raven_ai_pending_action.json` | **New doctype** (`7cdc45189`), no upstream equivalent. Fieldnames: `action_type`, `status`, `channel_id`, `message_id`, `bot`, `priority`, `expires_at`, `confirmed_at`, `executed_at`, `action_data`, `preview_message`, `confirmation_message`, `handler_path`, `execution_result`, `error_message`. Backs the confirmation workflow of `raven/ai/pending_action_manager.py`: a local model is far likelier to propose a wrong write, so a create/update/delete is parked until the user confirms. |
| `raven/raven_bot/doctype/raven_bot/raven_bot.json` | `model_provider` options gain `Nora` + a `description` (`6375b651f`): a bot can delegate the whole turn to NORA (prompt, RAG, ERP tools). `modified` was hand-edited to `2026-01-04 10:00:00.000000` so the change reimports. |
| `raven/raven/workspace/raven/raven.json` | Desk workspace label/title/content rebranded Raven → Synk (`1d6dea095`, `49ee6e172`). The header reads `synk`; the onboarding block of the content is gone because upstream 3.1 removed the module onboarding. |
| `apps/web/package.json` | Adds `@neoffice/frappe-sidebar-react` (the NeoCockpit chrome), pinned to a commit SHA and re-pinned on every cockpit release (`scripts/cockpit-release.sh` in neoffice-devops). Was `frontend/package.json` before v3 moved the SPA to `apps/web` (2026-09-30). |
| `package.json` (root) | `build` gated on the presence of `raven/public/raven/assets` (commit-the-build; `FORCE_REBUILD=1` forces it), `build:force` added, and `postinstall` also installs the desk widget's own dependencies (`install-desk`, in `raven/`). |
| `raven/package.json`, `raven/yarn.lock` | The desk chat widget's build (`bench build --app raven`): its dependencies (the bundles are `raven.bundle.js`, `raven.bundle.scss` and `raven_chat.bundle.jsx`; upstream's `build.json`, which fed a `raven.min.js` that nothing loads, is gone as upstream deleted it). **Kept** although upstream removed the widget (#2311, 2026-10-16): the Synk icon of the cockpit's rail opens it (decision of 2026-10-25). Goes away with the widget. |

### Symlink

| File | Note |
|---|---|
| `WARP.md` | Symlink to `CLAUDE.md` (git mode `120000`), added file. Its blob is the single line `CLAUDE.md`, so **it cannot carry a comment** — that is why it is listed here and not marked inline. `fork_markers.py check` still reports it as one unmarked hunk (it only consults this manifest for extensions with no comment syntax, and `.md` has one); that single hunk is structural, not an omission. **TO REVIEW: origin unknown** — it rides along in `c34011b46` (2026-01-04), whose subject is about a Python `after_insert` call. |

### Images and binaries

All of them are the Neoffice/Synk artwork replacing upstream's Raven artwork
(`040d0b8a9` 2024-10-07 "change logo", `f5dd1d497` 2025-06-27 "change logo and name",
`1d6dea095` 2026-01-03 rebrand). No behaviour, no code.

| Path | Note |
|---|---|
| `raven/public/favicon.ico` | The Neoffice favicon. |

### Deleted / renamed

| Path | Note |
|---|---|
| `raven/ai/sdk_tools.py` (**deleted**, 764 lines) | Replaced by `raven/ai/function_executor.py` + `raven/ai/lmstudio/` (`7cdc45189`, 2025-08-22): the SDK tool wrappers only worked with native function calling, which local models do not have. |
| `raven/www/__pycache__/__init__.py` (**deleted**) | A `.pyc` build artefact that had been committed. |
| `.idea/` (**deleted**, 5 files) | JetBrains project settings, committed by mistake (`d70a6fb2e`, 2024-02-23). Per-developer editor state, and `.idea/misc.xml` advertised a real production host and login (`root@demo.neoffice.me:22`). Removed on 2026-09-04; `.idea/` is in `.gitignore` now. |
| `raven/raven/doctype/raven_ai_pending_action/__init__.py` (**renamed**, R100) | Empty package marker for the new doctype (`7cdc45189`). |

### Defects found while marking — fixed on 2026-09-04

The marking pass of 2026-09-03 added comments only and listed eleven defects. They were fixed
the next day; each line below says what was wrong and what was done.

1. ✅ **`frontend/src/components/feature/chat/ChatStream/ChatBoxBody.tsx`** imported `useIsMobile`
   **twice**, left by the "organize imports" pass. Two bindings of the same name in one ES module:
   `@babel/parser` refused the file outright ("Identifier 'useIsMobile' has already been declared",
   reproduced with the repository's own parser). The second import was removed.
2. ✅ **`introduction_to_raven.json`**: the rebrand had set `"action": "Go to synk"`. `action` is a
   **Select** on `Onboarding Step` and that is not one of its options. Frappe skips select
   validation while importing (`frappe.flags.in_import`), so the value was stored as is and only
   failed at use: `onboarding_widget.js` looks the action up in a map, so clicking the step threw
   a TypeError. Back to `Go to Page`.
3. ✅ Same file and **`access_the_web_app.json`**: the rebrand had eaten a newline escape —
   `"\n\n\nRaven is"` became `"\n\n\\synk is"`, a literal backslash instead of a line break.
   Repaired, and `modified` bumped on both files: `import_file` skips a file older than the record
   already in the database, so the correction would otherwise never have reached an existing site.
4. ✅ **`access_the_web_app.json`** told the user the app was at **`/synk`**. The route is `/raven`
   (`raven/www/raven.py`, `website_route_rules`); the text says `/raven` now.
5. ✅ **`raven/ai/agents_integration.py`**: seven `frappe.log_error(...)` calls had been replaced by
   `pass` (`87fa1010c`, 2025-08-04) and the top-level `raise` by a fabricated result object. All
   seven are restored, and the two fabricated `Result` objects are replaced by an explicit
   `success: False` return — `raven/ai/ai.py` already turns that into the user-facing error, so a
   failure now reaches both `Error Log` and the user instead of neither.
6. ✅ **And one of them was already firing.** `_setup_tools()` imported `create_raven_tools` from
   `raven/ai/sdk_tools.py`, deleted by `7cdc45189`. The `ImportError` landed in the `except … pass`
   of defect 5, so every agent ran with **no Raven AI Function at all**. The tools are rebuilt from
   the bot configuration (`RavenAgentManager._create_function_tools`) and executed through
   `raven/ai/function_executor.py`, the module that replaced `sdk_tools`. Two more defects surfaced
   while proving it on osiris and were fixed in the same commit: `_create_crud_tools()` raised
   `UserError` with openai-agents 0.6.x (a strict JSON schema forbids the `additionalProperties`
   that a `dict` parameter compiles to), which killed the whole constructor before any tool was
   registered; and `execute_raven_function()` covered six of the eighteen function types, its
   "Update Document" branch calling a signature that cannot match. Measured before/after on osiris:
   0 tools registered (constructor raised) → 9 tools, 2 of them Raven AI Functions, both invoked
   successfully against a real document.
7. ✅ **`raven/raven_bot/doctype/raven_bot/raven_bot.py`** disabled link validation
   (`ignore_links=bool(link_document)`) exactly when a link was present. Back to upstream's plain
   `insert(ignore_permissions=True)`; verified on osiris that a message linking to a real ToDo
   inserts and one linking to a missing document is refused with `LinkValidationError`.
8. ✅ **`apps/mobile/…/DMList.tsx`**: `toast.error('Could not create channel')` goes through `t()`,
   reusing the existing `channels.channelCreationFailed` key rather than adding a second wording.
9. ✅ **`apps/mobile/app/_layout.tsx`** and **`hooks/useFirebasePushTokenListener.ts`**: the dozen
   `console.log` calls are behind `__DEV__`, and the line that printed the first 30 characters of
   the FCM token is gone — a push token is a credential and is not logged at all.
10. ✅ **`.idea/`** is out of the repository and in `.gitignore`. `.idea/misc.xml` had recorded a
   real production host and login (`root@demo.neoffice.me:22`).
11. 🟡 **French in source.** `.gitignore` was already English — that part of the report did not
    hold. The docstrings and comments of `raven/ai/tests/test_context_injection.py` and
    `test_lmstudio_integration.py` are English now, and the three hardcoded French sentences of
    `raven/ai/response_formatter.py` go through `frappe._()`. Left as they are, on purpose:
    `CLAUDE.md` prose and `raven/ai/lmstudio/SDK_KNOWLEDGE_BASE.md` (documentation), and the
    `print()` diagnostics and model questions of `test_lmstudio_integration.py` — that script
    cannot run as it stands (it calls `EnhancedLMStudioHandler(bot=bot)` and
    `lmstudio_sdk_handler(message=…, bot=…)`, neither matching the current signature) and wants a
    rewrite rather than a translation. **Open:** `raven/locale/` holds only `main.pot`, no `fr.po`,
    so the three `_()` fallbacks render in English for a French user until raven goes through the
    translation pass.
