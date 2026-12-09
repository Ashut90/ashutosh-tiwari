# Protected recruiter messaging

This service is separate from GitHub Pages. It uses Python's standard library and SQLite, avoiding the previous unauthenticated Firebase access model. No browser has database access or provider credentials. Firebase was not reused because its deployed rules and authentication policy were unavailable. The existing Firebase project is not changed or secured by this service.

The browser receives a random 256-bit session capability; only its hash is stored. A bearer capability accesses only its own conversation, expires after seven days and can delete it. Telegram messages are sent server-side as plain text. Owner replies must be replies to a recorded bot notification, originate from both the configured owner user and chat, and pass Telegram's webhook secret header. Update IDs deduplicate replies. A visitor cannot supply a target session ID.

## Local tests

```sh
python3 tests/test_chat.py
```

Tests use an in-memory database, synthetic session data and a mock Telegram transport. They never send real messages. For local frontend integration, use `CHAT_MOCK=1` with synthetic owner IDs, a randomly generated webhook secret, an allowed loopback origin and a disposable database. Never enable mock mode on a public deployment. The public build intentionally sets `content/chat.json` to disabled.

## Owner configuration

Do not paste fresh credentials in chat, source files, public configuration or shell commands containing their literal values. Configure protected values in the hosting provider's secret manager. For a temporary private terminal session, these commands accept values without displaying them or placing their literal values in shell history:

```sh
read -rs 'TELEGRAM_BOT_TOKEN?Fresh bot token: '; echo
export TELEGRAM_BOT_TOKEN
read -rs 'TELEGRAM_WEBHOOK_SECRET?Webhook secret (at least 32 characters): '; echo
export TELEGRAM_WEBHOOK_SECRET
read -r 'TELEGRAM_OWNER_USER_ID?Authorized Telegram user ID: '
export TELEGRAM_OWNER_USER_ID
read -r 'TELEGRAM_OWNER_CHAT_ID?Authorized Telegram private chat ID: '
export TELEGRAM_OWNER_CHAT_ID
export CHAT_ALLOWED_ORIGINS=https://ashut90.github.io
export CHAT_DATABASE=/var/lib/portfolio-chat/conversations.sqlite
export CHAT_PORT=8787
python3 backend/chat_service.py
```

These prompts use zsh, the workspace shell. Use the same named environment secrets in production; do not persist them in a tracked environment file. Create the database directory outside the static website, owned only by the service user, mode 0700. The service sets the database mode to 0600. Run a single service process with persistent storage. Terminate TLS at a reverse proxy and forward only API routes to loopback port 8787. Enforce request size, connection, per-IP and request-rate limits at the proxy; do not expose the stdlib HTTP server directly to the internet. Configure process restart and encrypted storage/backups according to the hosting environment.

The service does not trust client-supplied forwarding headers. Behind a reverse proxy, its per-IP session limit applies to the proxy address; configure proxy-side per-client limits and consider this conservative shared limit before public activation. Global and per-conversation limits remain enforced by the application.

Owner webhook registration (a separate terminal with the same protected configuration):

```sh
export CHAT_WEBHOOK_URL=https://YOUR_BACKEND_HOST/telegram/webhook
python3 backend/configure_webhook.py
```

The script uses Telegram's [`setWebhook` secret header](https://core.telegram.org/bots/api#setwebhook). Owner notifications use [`sendMessage`](https://core.telegram.org/bots/api#sendmessage) without HTML parsing. This registration has NOT been run by the agent. Reply to the actual bot notification in Telegram; standalone owner messages are not routed.

After HTTPS deployment, secret configuration, revocation of all previously exposed credentials, origin validation and an owner-authorized end-to-end test, set `content/chat.json` to `{"enabled": true, "endpoint": "https://YOUR_BACKEND_HOST"}` and regenerate. Only the public backend URL belongs there. Final publication still requires approval.

## Limits and operational responsibilities

- Maximum 80-character name, optional validated email and 2,000-character messages; 16 KiB HTTP body limit.
- Five new sessions per source IP per hour, 100 globally; ten visitor submissions per session per minute, 200 globally; 200 messages per conversation.
- API responses and errors never expose tokens, private session IDs, transport URLs or exception details. API payload logging is disabled; redact authorization/webhook headers at the proxy as well.
- Owner replies arrive by polling every three seconds while the chat panel is visible. Polling pauses in hidden tabs and stops on navigation.
- Only a successful Telegram response yields a delivered status. Failed sends retain the draft and can retry with the same idempotency key. Telegram does not provide exactly-once delivery: an ambiguous timeout may have delivered a notification before a retry; check this operational edge case. A process crash during a send may require operator reconciliation of a `sending` row. Do not blindly replay uncertain notifications.
- Expired conversations and mappings are purged on access and by a five-minute sweeper. Visitor deletion removes the local record. Telegram copies and external backups require the owner's separate retention policy and deletion; deleting the website conversation cannot erase a recipient's copies.
- Capabilities persist in browser local storage. Protect against XSS, use HTTPS and avoid shared-browser sessions. Deletion invalidates the server capability.
- Built-in limits reduce abuse but cannot replace production monitoring, proxy controls, quotas and capacity testing. Production deployment and real Telegram routing remain unverified until owner configuration.
