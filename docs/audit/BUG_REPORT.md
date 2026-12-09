# Defect register

Audit date: 2026-12-08 (Asia/Taipei). Baseline: main at 3833478. SEC-001 has a local source mitigation; revocation and deployment remain outstanding. All other findings remain open. Static confirmation is not a successful browser reproduction.

## SEC-001 — Browser-exposed Telegram credential

- Priority: P0
- Location: `js/home.js:110`
- Verification: Implemented and tested locally; PARTIALLY REMEDIATED overall
- Description/evidence: The fetch URL embeds a bot credential in public JavaScript.
- Root cause: Browser is being trusted to hold a service secret.
- Reproduction/verification procedure: Inspect the fetch call without executing it.
- Expected: Service credentials remain server-side.
- Actual/impact: Visitors can recover the credential; validity was not tested.
- Recommended fix: Revoke/rotate through the owner; remove client delivery and use a protected backend or safe email alternative.
- Required regression tests: Secret scan and mocked notification tests.
- Dependencies/risks: Owner credential rotation required; never test the exposed credential.

## SEC-002 — Client-only administrator gate

- Priority: P1
- Location: `js/admin.js:5,30,46`
- Verification: Confirmed client defect
- Description/evidence: A literal password comparison reveals the UI and starts a database read; no Firebase Auth integration is loaded.
- Root cause: UI visibility is used as authentication.
- Reproduction/verification procedure: Inspect the comparison and database call offline.
- Expected: Server rules enforce authenticated administrator privileges.
- Actual/impact: Gate is bypassable; actual database access depends on unseen rules.
- Recommended fix: Replace with authenticated backend authorization or disable admin pending infrastructure.
- Required regression tests: Emulator denies anonymous session listing and visitor impersonation.
- Dependencies/risks: Production rules unavailable; do not infer public database access.

## SEC-003 — Database authorization cannot be established

- Priority: P1
- Location: `js/home.js:24,70,106; js/admin.js:46,125`
- Verification: Suspected deployment risk
- Description/evidence: Client chooses session IDs and sender fields; no rules or authentication configuration exists in the checkout.
- Root cause: Authorization implementation is outside reviewed evidence.
- Reproduction/verification procedure: Review owner-provided rules in an emulator.
- Expected: Session ownership and administrator claims enforced by rules.
- Actual/impact: Production policy unknown.
- Recommended fix: Obtain sanitized rules and verify isolation, schema, rate limits and retention.
- Required regression tests: Cross-session reads/writes and forged sender denied.
- Dependencies/risks: Requires owner-provided configuration; no private reads performed.

## SEC-004 — Unescaped database key in administrator HTML

- Priority: P1
- Location: `js/admin.js:71`
- Verification: Confirmed unsafe sink; exploit unverified
- Description/evidence: item.id is concatenated into innerHTML, while preview text is escaped.
- Root cause: Database key crosses an HTML parsing boundary.
- Reproduction/verification procedure: Use a synthetic HTML-bearing key in an isolated DOM fixture.
- Expected: Keys displayed as text.
- Actual/impact: Markup can be interpreted if a crafted key reaches this renderer.
- Recommended fix: Use textContent and validate database schema.
- Required regression tests: Synthetic markup key remains inert text.
- Dependencies/risks: Exploitability depends on write rules; no production payload sent.

## BUG-001 — Chat input cleared before delivery and failures ignored

- Priority: P1
- Location: `js/home.js:97,102,106,118; js/admin.js:122,125`
- Verification: Confirmed code path; browser test pending
- Description/evidence: Writes are not awaited, listener cancellation errors absent, Telegram catch empty and HTTP status unchecked.
- Root cause: No delivery state machine or failure feedback.
- Reproduction/verification procedure: Mock denied database writes, unavailable SDK and HTTP 429.
- Expected: Preserve input and show actionable failure or confirmed delivery.
- Actual/impact: Input disappears even when delivery fails.
- Recommended fix: Await writes; retain drafts; show pending/error state; decouple notification.
- Required regression tests: Offline, permission-denied, SDK-blocked and HTTP failure cases.
- Dependencies/risks: Depends on secure messaging design.

## BUG-002 — Contact reports queued without delivery

- Priority: P1
- Location: `js/contact.js:101`
- Verification: Confirmed
- Description/evidence: Timer sets Message queued before opening mailto; there is no queue or delivery transport.
- Root cause: Email composition is mistaken for delivery.
- Reproduction/verification procedure: Inspect Enter handler or mock window.open.
- Expected: Explicitly state that an email composer opens.
- Actual/impact: False success and cleared draft.
- Recommended fix: Use honest compose-email language and preserve draft.
- Required regression tests: No client, blocked popup and compose cancellation.
- Dependencies/risks: Mail client behavior varies.

## PERF-001 — Connector rebuild accumulates handlers and orphan animation loops

- Priority: P2
- Location: `js/connectors.js:79,91,97,115`
- Verification: Confirmed static control flow
- Description/evidence: Every resize rebuild adds mouse handlers; delayed callbacks can start pulses on removed paths.
- Root cause: Timers and listeners have no shared cleanup lifecycle.
- Reproduction/verification procedure: Rebuild repeatedly before 3 seconds, then hover and leave a card.
- Expected: One handler and pulse per current path.
- Actual/impact: Repeated handlers can start multiple RAF chains; detached paths can animate.
- Recommended fix: Bind once, cancel delayed work, make pulse start idempotent.
- Required regression tests: Fake-timer rebuild and RAF-count regression.
- Dependencies/risks: Must preserve appearance.

## A11Y-001 — Project and skill interactions exclude keyboard users

- Priority: P1
- Location: `projects.html:37; js/projects.js:230; skills.html:26; js/skills.js:87`
- Verification: Confirmed markup; browser verification pending
- Description/evidence: Project cards are click-only divs; skill spans use mouseenter/mouseleave only.
- Root cause: Nonsemantic interactive markup and pointer-only handlers.
- Reproduction/verification procedure: Tab through projects and skills.
- Expected: Keyboard can activate projects and reveal skill relationships.
- Actual/impact: Cards/chips have no native focus or activation.
- Recommended fix: Use semantic controls and focus/pointer parity.
- Required regression tests: Tab, Enter, Space and touch tests.
- Dependencies/risks: Visual focus styling required.

## A11Y-002 — No reduced-motion or animation pause support

- Priority: P2
- Location: `js/matrix.js:30,74; css/style.css:31,78`
- Verification: Confirmed
- Description/evidence: Continuous rain and blinking styles have no motion preference branch.
- Root cause: Animation is unconditional.
- Reproduction/verification procedure: Emulate prefers-reduced-motion and inspect scheduling.
- Expected: Respect reduced motion and provide pause for ongoing animation.
- Actual/impact: Animation still scheduled.
- Recommended fix: Centralize motion policy and stop/resume lifecycle.
- Required regression tests: Reduced-motion, visibility and repeated initialization tests.
- Dependencies/risks: Hidden-tab RAF throttling is browser behavior, not explicit cleanup.

## BUG-003 — Link fade overrides modified-click behavior

- Priority: P2
- Location: `js/matrix.js:87`
- Verification: Confirmed code path
- Description/evidence: All matching link clicks call preventDefault without checking modifier keys.
- Root cause: Transition interception disregards native navigation semantics.
- Reproduction/verification procedure: Ctrl/Cmd-click an internal page link.
- Expected: Open a new tab while preserving current page.
- Actual/impact: Handler navigates current page after timeout.
- Recommended fix: Ignore modified/non-primary clicks and download links.
- Required regression tests: Modified click, normal navigation and back/forward tests.
- Dependencies/risks: Back-forward cache opacity needs browser verification.

## SEO-001 — Missing page descriptions and sharing metadata

- Priority: P2
- Location: `index.html:4; about.html:4; projects.html:4`
- Verification: Confirmed
- Description/evidence: Root pages have titles and viewport but no description/canonical/social metadata.
- Root cause: No shared SEO convention.
- Reproduction/verification procedure: Inspect page heads.
- Expected: Page-specific metadata with correct repository subpath.
- Actual/impact: Search/social previews lack supplied descriptions.
- Recommended fix: Add verified descriptions, canonical and sharing metadata.
- Required regression tests: Parse all public heads and validate URL base.
- Dependencies/risks: Do not index admin; avoid invented professional claims.

## MAINT-001 — No quality gates or reproducible test setup

- Priority: P2
- Location: `.github/workflows/jekyll-docker.yml:15`
- Verification: Confirmed repository gap
- Description/evidence: Only a Jekyll container build exists; no test manifest, rules tests or browser suite found.
- Root cause: Legacy build workflow does not validate current static application.
- Reproduction/verification procedure: Inspect workflow and repository inventory.
- Expected: Reproducible static and browser checks before release.
- Actual/impact: Mutable container tag and no functional/security gates.
- Recommended fix: Introduce targeted validation after audit approval.
- Required regression tests: CI fixture verifies failures block release.
- Dependencies/risks: Actual Pages settings and workflow execution unavailable.

## Investigation targets not confirmed as bugs

All 26 JavaScript files directly under js/ pass node --check, including projects.js. The alleged syntax error is not present. Header CV is hidden below 768px (css/home.css:617), but a separate CV card remains in index.html:125; total loss of CV access is not established. Project values are escaped by buildHTML; chat bubbles use textContent, so innerHTML presence alone is not proof of XSS. Legacy spa.js is not loaded by current root pages; its behavior is not a current navigation defect. Mobile overflow, contrast, focus trapping, actual Firebase permissions and service availability require further verification.

## SEC-001 implementation update — 2026-12-08

Development branch: portfolio-v2-development, created from 3833478 after confirming origin points to Ashut90/ashutoshtiwari.github.io. Existing untracked audit documents preserved. No commits or deployment.

Removed the browser Telegram request and embedded credential from js/home.js. Current tracked-file scan found only that file before the fix. Historical scan across all locally reachable commits found four matching commit/file pairs (3833478, c647fda, 40cfb29, 5218207; all js/home.js). History is unchanged. Pattern scanning does not establish that encoded or externally stored copies do not exist.

Scope decision: Telegram alerts were independent of Firebase delivery, but the available reply workflow depended on the insecure admin gate and unknown database rules. Under the explicit fallback authorization, temporarily disabled homepage messaging and admin page operation rather than retaining an unverified channel. index.html no longer loads Firebase or offers message input; admin.html is an availability notice with email/home links and no scripts. home.js retains card animations and contact panel open/close, focusing the email link. No Firebase or Telegram settings changed. js/admin.js remains an unloaded legacy asset; SEC-002/003/004 are NOT resolved and direct database access is NOT prevented by this UI mitigation.

Tests: four Node regression tests pass, all 26 js/*.js syntax checks pass, seven root HTML local-reference checks pass, git diff --check passes. Tests prevent network/messaging access in a VM and check contact panel behavior; they are not rendered browser tests. Existing Matrix, connectors, skills JavaScript and home CSS are byte-identical to baseline. Browser navigation, actual animations and touch remain unverified; no active touch-pulse implementation existed in the baseline.

Owner must revoke the exposed bot token (and rotate any reused credential), approve deployment separately, and verify deployed assets afterward. Token validity was never tested. Production was not changed; its current asset content was not re-fetched for this remediation. Treat production exposure as outstanding. Recommended next defect: SEC-002, with SEC-003 authorization evidence as a dependency. BUG-002 on the separate contact page remains unchanged and open.
