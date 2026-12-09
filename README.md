# Ashutosh Tiwari · Engineering portfolio

Static professional portfolio with a neon-green Matrix background, touch-responsive PCB interactions, 28 skill groups and seven engineering project summaries. Six public pages share nine locales: English, Traditional Chinese, Simplified Chinese, Japanese, Korean, German, French, Spanish and Hindi. Experience links to the About timeline.

## Edit and preview

Edit `content/ui.json`, `content/skills.json`, `content/projects.json`, `scripts/build_site.py`, `css/` and `js/`. Generated HTML is not the source of truth. The generator validates translation coverage and produces 63 pages, including nine disabled, noindex legacy admin landing pages. Public blog and educational boot demos have been removed.

```sh
python3 scripts/build_site.py
python3 -m http.server 8765 --bind 127.0.0.1
```

Open http://127.0.0.1:8765/. Relative assets and navigation also support the GitHub Pages repository subpath. The CV uses the official Google Drive link with a user-triggered preview and an external-link fallback.

## Validation

```sh
python3 tests/check_local_links.py
node tests/sec-001.test.cjs
node tests/matrix.test.cjs
python3 tests/test_chat.py
python3 tests/test_chat_http.py
find js -name '*.js' -exec node --check {} \;
```

For browser and HTML checks, install QA tools outside the source tree:

```sh
npm install --prefix /tmp/portfolio-qa playwright@1.65.2 axe-core@4.14.1 html-validate@11.27.0
/tmp/portfolio-qa/node_modules/.bin/playwright install chromium firefox webkit
/tmp/portfolio-qa/node_modules/.bin/html-validate '*.html' 'locales/*/*.html'
PLAYWRIGHT_MODULE=/tmp/portfolio-qa/node_modules/playwright AXE_PATH=/tmp/portfolio-qa/node_modules/axe-core/axe.min.js BROWSER=chromium node tests/browser.cjs
```

Repeat the last command with `BROWSER=firefox` and `BROWSER=webkit`. Keep the preview server running. Optional `CHROMIUM_PATH` selects an existing Chromium binary; `PREVIEW_URL` changes the preview URL. Browser tests cover all pages at seven widths and mock external APIs and chat. Screenshots and the Chromium print PDF are written under `/tmp`. CI runs quality checks only, with no deployment job.

## Messaging and evidence

Public chat remains disabled in `content/chat.json`. The server-side Telegram bridge and protected SQLite sessions are implemented in `backend/`; follow [backend setup](backend/README.md) for private configuration, HTTPS proxying, retention and owner verification. Generate the site after changing chat configuration. Never place Telegram secrets in frontend configuration. Local tests use mocked transport and never send real messages.

Professional content uses existing portfolio evidence. Unsupported skills remain explicitly unconfirmed; no achievements, benchmarks or current employment status have been invented. CV availability, employment details and native-speaker translation review need owner confirmation. See [development status](docs/DEVELOPMENT_STATUS.md) for measured checks and limitations. Preserve historical audit documents and vendor licenses. No commit, push, merge or deployment without approval.
