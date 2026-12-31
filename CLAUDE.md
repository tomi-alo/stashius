# stashius

DM a post to a bot, it saves a teardown, and you ask your own AI about it later.

Status, mode and learning notes are in the hub (`projects/stashius/notes.md`), not here.
Read `docs/PLAN.md` before design or planning work.

## Stack
- Decided: Python + FastAPI, Supabase (Postgres), Docker, GitHub Actions for CI/CD.
- Not decided: host and job list (leaning AWS Lambda + SQS), AI model, MCP setup. Don't build as if they were.

## Layout (planned)
- `intake/` (Instagram), `worker/` (Gemini), `mcp/` (the user's AI).
- `core/`: the saved-item shape and all database access. Only `core/` touches the database.

## Rules
- X (Twitter) is the next source after Instagram. Not built yet, but design for it: only `intake/` knows where a post came from, and every item records its `source`.
- Every database read and write filters by `user_id`, with a test that user A can't see user B's items.
- Verify `X-Hub-Signature-256` on Meta webhooks, and dedupe on message ID (Meta retries).
- The MCP token goes in a header, never in the URL.
- Delete downloaded videos after the teardown.
- Secrets live in `.env`, which is never committed.
- New Meta apps use Unified Login. A sample webhook was signed with the app secret; a real DM is untested.

## Commands
- Stage 0 tests (from `stage0/`): `python -m unittest`
