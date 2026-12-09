# Codebase review

Audit date: 2026-12-08 (Asia/Taipei). Local HEAD 3833478, branch main; initial working tree clean. Requested portfolio-v2-development branch is absent locally. No checkout, commit, push or deployment performed.

## Architecture

Seven root HTML documents form a static multipage site: home, about, skills, resume, projects, contact and admin. Public pages load css/style.css, their page stylesheet, js/matrix.js and their page script. Home additionally loads connectors.js and Firebase app/database compat 10.7.1. Admin uses its own stylesheet and Firebase SDKs. There is no application bundler or package manifest. Relative page and asset paths support the repository hosting subpath.

DOMContentLoaded starts page rain and feature wiring. Matrix owns a canvas RAF loop, debounced resize and visibility listener; its navigation listener fades the document before assigning location.href. Home staggers cards and draws SVG monitor connectors. Rebuilding connectors removes paths but retains card handlers and pending timers. Skills draws SVG paths between related data-skill spans on hover. Projects stores four records in JavaScript, renders escaped detail HTML and draws an animated connector; old connector RAF is cancelled on selection. About renders trusted boot strings then reveals sections and counters. Resume is static content with rain. Contact types terminal text then opens a mailto composer.

Home creates a tab-scoped random session ID, subscribes to Firebase child_added when chat opens, writes visitor messages and sends a Telegram alert. Admin compares a browser-side password, subscribes to all sessions, switches message subscriptions and writes sender=ash replies. Session IDs are identifiers, not authenticated ownership. Admin detaches the prior message listener when switching; home retains its subscription while the panel is closed. No repository Firebase rules or backend exists.

## Assets and deployment

Current root pages use custom CSS/JS, Google Fonts and two Firebase scripts. Large Bootstrap, jQuery, animation, icon-font, SCSS and lib trees remain from earlier implementations; spa.js, main.js and geeky-animations.js are not loaded by current root HTML. Treat these as cleanup candidates, not proven safe deletions: CSS/font/transitive references and license obligations require a dedicated reference graph. Tracked .vs, SQLite and .DS_Store artifacts are present. No application README, AGENTS.md, test suite, package lock or Firebase rules was found in the file inventory.

.nojekyll requests static serving. The only workflow runs Jekyll in an unpinned latest container on main pushes/PRs, with a recursive chmod. It does not publish a Pages artifact. Actual Pages publishing settings cannot be inferred from this workflow. Recent history adds Telegram, then Firebase/admin, then .nojekyll and a reply URL correction; history was inspected without altering it.

## Scope and limits

Active custom JavaScript, HTML relationships, stylesheet behavior and repository inventory were reviewed. Vendored libraries were inventoried and root js syntax checked, not exhaustively audited line by line. No visual browser, runtime integration, CV contents, dependency advisory scan or full CSS asset graph was completed. Public website/repository were read through web retrieval; this is not proof that local HEAD exactly matches deployed assets.

The existing multipage architecture is reasonable for this portfolio. No framework replacement is justified. See BUG_REPORT.md for verified defects and explicit uncertainties, FEATURE_INVENTORY.md for functionality, and BASELINE_TEST_RESULTS.md for executed checks.

## SEC-001 limited remediation — 2026-12-08

Local development is now isolated on portfolio-v2-development. SEC-001 changes index.html, js/home.js and admin.html only in application source. Home now runs Matrix/card/connector effects and a contact-links panel without Firebase initialization, session storage, subscriptions or message delivery. Admin is a static availability notice. The original architecture description above records the audited baseline, not current messaging behavior. js/admin.js is retained but unloaded; no backend security remediation is claimed. Two regression files were added under tests/. All six existing audit documents were updated. No framework, stylesheet, navigation destination or animation implementation changed.
