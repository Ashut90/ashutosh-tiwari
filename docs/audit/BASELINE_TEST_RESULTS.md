# Baseline test results

Date: 2026-12-08 (Asia/Taipei). Commit: 3833478. No production message delivery or private database reads.

| Check | Actual result |
|---|---|
| git status --short before changes | Clean |
| git branch --show-current | main |
| git branch --list portfolio-v2-development | No local match |
| git log -5 --oneline | Reviewed latest five commits |
| node --check for every js/*.js | 26 passed, 0 failed; projects.js passes |
| Python HTMLParser href/src file existence across seven root HTML files | No missing relative local paths found |
| require.resolve('playwright') | Not installed locally |
| Public repository and production home web retrieval | Content retrieved; not a rendered browser test |
| Existing automated tests | None identified; no package manifest/test runner |

Local-reference check skips schemes, fragments and protocol-relative URLs; it does not validate fragment targets, CSS URLs, remote availability or HTML conformance. Syntax checks do not execute JavaScript or assert browser compatibility.

Not run: Chromium/Firefox/WebKit, all seven viewport widths, visual overflow, touch, keyboard interaction, accessibility tooling, Lighthouse, CV download, external link sweep, Firebase emulator, Telegram integration, secret-scanner tool, HTML validator and CI workflow execution. No scores, passing browser tests or service delivery are claimed.

Review observations rather than executed regressions: unsafe client credential/gate, missing delivery handling, unsafe database-key HTML interpolation, repeated connector listener registration, pointer-only controls and absent motion preferences. BUG_REPORT.md records proposed safe reproduction/tests.

Sources read: https://github.com/Ashut90/ashutoshtiwari.github.io and https://ashut90.github.io/ashutoshtiwari.github.io/ . Public retrieval confirms visible portfolio content only, not deployment revision or integration health.

## SEC-001 limited remediation — 2026-12-08

Executed remediation checks:

- `node --test tests/sec-001.test.cjs`: 4 passed, 0 failed after authorized escalation. The initial sandboxed attempt failed because Node could not spawn subprocesses (EPERM); this was an environment restriction, not a passing test.
- `python3 tests/check_local_links.py`: 7 root HTML pages, 0 missing local file references.
- Python loop invoking `node --check` on every `Path('js').glob('*.js')`: 26 passed, 0 failed.
- `git diff --check`: passed.
- Redacted byte-pattern scan of tracked files before change: one matching file, js/home.js. Scan of all locally reachable Git revisions: four matching commit/file pairs, all js/home.js. No matching content printed.
- Regression scan uses Git tracked plus untracked/nonignored files, including documentation and test assets: no Telegram token pattern or privileged endpoint detected. This is a targeted scan, not a universal secret detector.
- Offline VM regression: homepage initialization, six card reveals, Matrix initialization, email focus, panel close and overlay close pass. Fetch, XMLHttpRequest, Firebase access and session storage are tripwires; none invoked.
- HTML assertions: disabled interfaces have email alternatives and notices, no messaging inputs or Firebase/admin scripts, no false queued/sent/online claims. Homepage has all five internal destinations.
- Baseline byte comparison: matrix.js, connectors.js, skills.js and home.css unchanged.

Playwright Node bindings and Python module are unavailable (`require.resolve` and `python3 -m playwright --version` checks fail). A stale launcher and cached Chromium binaries exist, but no automated browser run was executed. Rendered homepage/navigation, Matrix/PCB visuals, touch, mobile layout and accessibility remain UNVERIFIED. No Telegram requests, Firebase reads or mail client launches occurred. No deployment or production-asset verification occurred in this remediation.
