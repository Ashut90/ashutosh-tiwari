# Security review

See BUG_REPORT.md for complete SEC-001–004 records and BUG-001 delivery handling. No credential values are reproduced here.

SEC-001 is P0 because a service credential is distributed publicly. The owner should revoke it and rotate any reused secret. Removing it from the current file does not invalidate copies in Git history. Do not rewrite history as part of this audit. SEC-002 is a confirmed frontend authentication defect, but unauthorized database access is not established. SEC-003 remains an unresolved rules review. SEC-004 is a confirmed unsafe HTML sink with conditional exploitability.

Firebase client configuration is not inherently secret. Database authorization must be assessed separately using owner-supplied rules and an emulator. No Firebase records were accessed and no Telegram requests or active production security tests were performed.

Messages are written to Firebase and forwarded to Telegram by the current design. Retention, consent/disclosure, ownership checks, quotas and deletion policy need owner review. External Firebase scripts and Google Fonts introduce availability/privacy dependencies. No dependency vulnerability database scan was executed; no CVE claim is made.

Remediation acceptance: revoked bot credential; no service secrets in delivered assets; server-enforced admin and per-session access; validated message schema; inert rendering; explicit failure handling. If infrastructure is unavailable, disable messaging/admin and expose existing email contact after approval.

## SEC-001 limited remediation — 2026-12-08

SEC-001 is PARTIALLY REMEDIATED. The local frontend contains no detected Telegram bot token or direct Bot API endpoint. Notifications are removed. Homepage chat and the admin interface are temporarily disabled as authorized containment because secure authorization cannot be established. This is not a database access restriction: existing clients and direct API requests are outside this change. js/admin.js remains unloaded and still contains the separately audited defects. Revocation, historical exposure and production deployment remain outstanding. The owner must revoke the old token; a replacement must never be placed in public assets. No new secret or backend was introduced. See BUG_REPORT.md for the four historical revisions and scope rationale.
