# Portfolio implementation

Preserve the static multipage site and personal professional focus. Do not add tutorials, fake achievements or public placeholder content.

Edit content/*.json, scripts/build_site.py, css/ and js/; regenerate HTML with `python3 scripts/build_site.py`. Keep all nine locales complete. Technical names stay recognizable; unresolved personal experience requires evidence rather than invented classifications.

Run local links, security, Matrix and backend regressions after relevant edits. Browser tests accept PLAYWRIGHT_MODULE, CHROMIUM_PATH and PREVIEW_URL. Mock all messaging traffic; never read private production conversations or send real test messages without explicit authorization.

Keep messaging disabled until protected backend setup and owner-authorized end-to-end verification. Secrets never belong in frontend assets, logs, fixtures or tracked files. Preserve licenses and Git history. Keep progress in docs/DEVELOPMENT_STATUS.md. Do not commit, push, merge or deploy without explicit user approval.
