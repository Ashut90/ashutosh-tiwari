# Portfolio development status

2026-12-09 · `portfolio-v2-development` · local implementation ready for review. No commit, push, merge or deployment.

## Implemented

- Six recruiter-focused public pages: introduction, expertise, professional history, contributions, seven project summaries, official CV and contact. Experience navigation anchors the About timeline.
- Removed educational boot sequence, Engineering Notes/blog routes, empty results and proposed boot-stability case study. Removed obsolete scripts/styles after reference checks; retained vendor licenses, historical audits and Git history.
- Preserved/enhanced neon-green Matrix rain, responsive PCB connections, touch feedback, bounded animation lifecycle, pause/reduced-motion controls, skill search/filter/details with normal navigation.
- Nine complete catalogs and localized static routes: en, zh-Hant, zh-Hans, ja, ko, de, fr, es, hi. 63 generated HTML pages include nine disabled noindex admin landing pages; sitemap contains 54 public pages. Browser preference detection, manual selection persistence, English fallback and localized metadata included.
- Official CV link and on-demand Drive preview with fallback; mobile menu, semantic markup, focus styles, favicon, Person data, canonical/hreflang, social metadata and sitemap.
- Protected Python/SQLite Telegram bridge and chat client implemented with hashed session capabilities, session isolation, owner/webhook checks, rate limits, idempotency, expiry/deletion, safe text rendering and failure/draft retention. Public chat is disabled. All tests use mocks; no real Telegram messages or webhook registration performed.
- Replaced legacy Jekyll/chmod workflow with static build, syntax, link, translation, security, backend, HTML and three-browser accessibility checks. Workflow has read-only permissions and no deploy step. Updated README, AGENTS and backend configuration instructions.

Final continuation re-ran generation, local links, security, Matrix, JavaScript syntax, all 21 backend tests and the complete Chromium interaction suite successfully. Screenshots were regenerated and copied into the workspace after temporary storage was cleared.

## Actual validation

| Check | Result |
|---|---|
| Static generation | 63 pages, 28 skills, seven projects; all nine locale fields validated |
| Local references | All 63 pages pass file, fragment and duplicate-ID checks |
| HTML | html-validate 11.27.0 passes all 63 pages |
| Security / Matrix | Two credential/interface regressions and one animation lifecycle regression pass |
| Backend | 14 unit tests + seven loopback HTTP integration tests pass |
| JavaScript | All current js/*.js syntax checks pass |
| Chromium | 63 pages × seven widths (441 checks), axe and all interaction regressions pass |
| Firefox | 63 pages × seven widths (441 checks), axe and all interaction regressions pass |
| Repository subpath | Chromium full suite passes at /ashutoshtiwari.github.io/ on checkout-only loopback server |
| Accessibility | axe-core 4.14.1: zero reported WCAG 2/2.1/2.2 A/AA violations on tested page states; not a conformance certification |
| Lighthouse | Local homepage, Chromium simulated mobile: performance 100, accessibility 100, best practices 100, SEO 100; one local lab run, not production/field measurements |
| WebKit | Browser downloaded; launch blocked by missing libevent-2.1-7t64 and libmanette-0.2-0 host libraries. No successful run claimed |
| Diff whitespace | git diff --check passes |

Browser suites cover language persistence, motion controls, reduced motion, connector lifecycle, skill keyboard/search/filter, GitHub success/429 mocks, touch drawing, no-JS content, blocked storage, mobile menu, chat failure/retry/replies/session persistence and Chromium print PDF. External messaging is mocked. CI configuration is implemented but has not run on GitHub. Native mobile devices, mail-client handoff and screen-reader testing remain unverified.

Screenshots are saved in ignored `artifacts/previews/`. The earlier Lighthouse JSON and temporary QA installations were cleared between sessions; the measured scores above were collected before that reset. Desktop/mobile home and chat screenshots were visually inspected. The enabled chat screenshot is a mocked test conversation, not live delivery; a separate disabled-chat screenshot reflects the public configuration.

## Changed files

- Source/data: `scripts/build_site.py`, `content/{ui,skills,projects,chat}.json`, `css/{style,v2}.css`, `js/{matrix,connectors,contact,projects,skills,site,chat,chat-config}.js`, `images/favicon.svg`.
- Generated: `{index,about,skills,projects,resume,contact,admin}.html`, corresponding seven files in each of eight `locales/*/` directories, `sitemap.xml`, `robots.txt`.
- Backend: `backend/{chat_service,configure_webhook}.py`, `backend/.env.example`, `backend/README.md`.
- Validation/docs: `tests/{browser,sec-001.test,matrix.test}.cjs`, `tests/{check_local_links,test_chat,test_chat_http}.py`, `.github/workflows/jekyll-docker.yml`, `.gitignore`, `README.md`, `AGENTS.md`, this tracker. Existing audit documents preserved.
- Removed obsolete code: `js/{admin,about,resume,home,spa,geeky-animations,main,google-map}.js`, `css/{admin,contact,projects}.css`; public blog outputs and `content/posts.json` from the earlier uncommitted implementation. Removed 12 tracked `.DS_Store` files and three `.vs` files.

## Evidence and release blockers

- Existing portfolio supplies historical role/education data. Official Drive CV contents/sharing were inaccessible to automated verification; exact dates and current employment require owner confirmation. No current employer is asserted and no new achievements or metrics are invented.
- Eight skill groups remain explicitly unconfirmed because personal usage is unsupported: U-Boot; I2C/SPI/UART/GPIO; Git/Gerrit; Jenkins/CI/CD; API Testing/Postman; Networking/iperf3; PyMuPDF; AI Model Evaluation. Do not fabricate Applied/Working Knowledge/Learning classifications. Partial grouped technology evidence (e.g. FastAPI versus Flask) is explained in the card. Native-speaker review remains advisable for all translations.
- Automated Boot Stability Framework, Linux USB Test Lab and JobPilot AI omitted without verified publication evidence. No fake benchmark visualizations.
- Secure production backend hosting, HTTPS proxy limits, fresh private secrets, webhook registration and owner-authorized real-message verification remain outstanding. Follow `backend/README.md`. Legacy Firebase permissions are not changed by this replacement. Historical credentials remain in Git history; credential revocation is an owner-side responsibility.
- Frontend is ready for local review with email/contact alternatives. Production release awaits owner content review, missing WebKit validation and explicit approval. Messaging must stay disabled until configured and verified.

## Latest targeted correction

Removed the Portfolio terminal from all nine homepages at owner request, including its command handler, exclusive CSS and five translation keys. Browser regressions now assert the widget is absent on every generated page.

Validation for terminal removal: generation, 63-page local links, security, Matrix, JavaScript syntax, 14 backend unit tests and diff whitespace checks pass. Chromium passes all 63 pages at seven widths and all interaction regressions; an initial reduced-motion wait timed out, then the unchanged test passed on rerun. Refreshed screenshots saved in artifacts/previews/.

## Pixel circuit graphic

Replaced the homepage processor panel with original SVG 8-bit circuit art: pixel AT monogram, stepped chip outline, square pins and orthogonal PCB traces in the existing green palette. Preserved the connector anchor and Matrix/touch interactions; removed exclusive old processor styles. All nine homepages regenerated. Local links, security, Matrix and full Chromium suite (63 pages × seven widths plus interactions) pass. Desktop graphic visually inspected; screenshot saved as artifacts/previews/processor-pixel.png. Existing staged changes were left untouched; this update is unstaged.
