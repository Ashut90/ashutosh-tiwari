# Implementation plan — approval required

Status: SEC-001 local mitigation implemented under limited approval; all subsequent implementation awaits approval.

1. P0 SEC-001: owner revokes bot credential; approve removal of exposed client transport. If no backend is available, use an honest email alternative. Rotation is an external owner action, not completed here.
2. SEC-002/003: obtain sanitized Firebase rules and intended access policy. Establish emulator authorization tests before implementing admin/session authentication, or disable insecure functions. Keep this separate from unrelated visual work.
3. SEC-004: replace database-key HTML interpolation; verify with isolated synthetic fixtures.
4. BUG-001 then BUG-002: independently repair messaging failure states and email-compose wording; test each before advancing.
5. A11Y-001: semantic controls and keyboard/touch parity. BUG-003: preserve native modified navigation behavior.
6. PERF-001 and A11Y-002: fix connector lifecycle, then introduce motion policy/controls and visibility cleanup with regression tests.
7. Establish baseline browser checks and MAINT-001 CI gates. Cover seven widths (320, 375, 412, 768, 1024, 1440, 1920), Chromium/Firefox/WebKit, navigation, CV, input failure, focus, touch and motion. Measure actual accessibility/performance; do not assume Lighthouse 95.
8. SEO-001 and confirmed responsive defects; verify repository-subpath URLs. Review dependencies/licenses and full reference graph before cleanup. Add README, AGENTS, SECURITY and developer/testing docs.
9. After stable baseline and further approval, preserve Matrix/terminal/PCB identity while redesigning incrementally. Build verified skill data/search (FEAT-004/005), project case studies (006), then locale architecture (007), Traditional Chinese (008), Simplified Chinese (009), Hindi (010), one feature/language at a time.
10. Remaining backlog FEAT-001–003/018–020 overlaps baseline work; FEAT-011–016 remains deferred pending factual content and acceptance criteria. FEAT-017 depends on security architecture. No deployment until explicit approval.

Likely files: js/home.js, admin.js, contact.js, connectors.js, matrix.js, projects.js, skills.js; corresponding HTML/CSS; .github/workflows; new test configuration and rules/backend only after architecture approval. No framework migration proposed.

For each fix: reproduce offline, add meaningful regression, make the smallest change, run targeted tests, inspect diff, update defect status and docs/DEVELOPMENT_STATUS.md, BUG_TRACKER.md, FEATURE_TRACKER.md, TEST_RESULTS.md, ARCHITECTURE.md and CHANGELOG.md. Create those progress files with implementation, not an invented completed history. Focused commits require authorization.

Blockers: external credential rotation; absent Firebase policy/backend; unverified CV and professional claims; no local Playwright installation; unverified Pages settings. Browser tooling can be provisioned in an approved subsequent implementation task. Audit approval is required by the supplied user instructions before the first fix.

## SEC-001 limited remediation — 2026-12-08

Only SEC-001 implementation was authorized. Its source mitigation is implemented with passing local offline checks; full remediation is pending owner revocation and an explicitly approved deployment. No next defect has been implemented. The authorized contingency disabled chat/admin interfaces without implementing authentication or changing rules. Next recommended work is SEC-002, gated on review of SEC-003 rules and intended authorization. Existing source defects and historical credentials remain documented. Do not re-enable messaging until authorization and delivery behavior have been verified.
