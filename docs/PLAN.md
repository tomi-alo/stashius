# stashius: high-level plan

**Idea:** DM a post to a bot, it saves a teardown, you ask your own AI about it later.
**Goal:** a cool project you use and post about. SaaS only if people come back.
**No deadline.** The 5 days is dropped. Finish what sosu still needs first, or give only Stage 0 one day.

## Stage 0: prove it (1 day, throwaway code)
- Publish the Meta app with a simple privacy policy. On Gemini's free tier, it says your content is used to improve Google products.
- DM it Reels, carousels and images. Does a real video file arrive? (Carousels give only the first image.)
- Run a few videos through both `gemini-3.5-flash-lite` and `gemini-3.8-flash`. Compare on-screen text and code, usefulness and cost, then pick.
- Connect a dummy MCP tool to the AI app you actually use.
- **If Instagram fails:** switch to upload or paste, but only if you'd still use that daily.

## Stage 1: just you (one slice at a time)
1. Instagram message becomes a saved job (checked as real, never twice).
2. Worker: download, Gemini teardown, save (with user_id, source, type), delete the file. Retry failures.
3. The bot replies in the DM once the teardown is done: "Saved: topic, 2 takeaways". The reply is stored with the item, so you can ask your AI about it later. If it fails, it says so. No chatting back. (Link to a web page comes later.)
4. MCP server: search and open your saved items.
- **Gate:** 2 weeks of saving without forcing it, and your AI answers real questions on several days.

## Stage 2: 10 testers you add to the app
- First: pairing codes, each user sees only their own items, delete on request, spending cap.
- Add the "why I saved it" note. Post build updates and open a waitlist.
- **Gate:** 4 of 10 still sending in week 2 and searching more than once. Ask what they would pay for.

## Stage 3: open it up
- Write one sentence on why someone picks this over FavStash. No sentence, stay a portfolio project.
- Data deletion callback, Meta business verification, App Review.
- **Gate:** 100 waitlist signups before doing this.

## Stage 4: charge, then Stage 5: more apps
- Stripe (a guardian owns the account if you're under 18). **Gate:** 5 paying in the first month.
- Then X, pasted links, uploads.
- **X is the next app, so design for it from the start** (Tomi): each source gets its own intake, and the worker, database and MCP server work for any source. How posts get in from X is not researched yet.

## The pieces
```
Instagram ──► intake ──► job list ──► worker ──► Gemini
                                        │
your AI ◄──► MCP server ◄──────────── database
```

## Stack
Database and language are decided. Host, job list, model and MCP setup are open and get explored later.
1. **Server host**, the always-on computer that runs your code. Your guess: AWS or GCP?
   - Good guess: both fit your cloud direction. Prices below come from third-party guides, so confirm before paying.
   - **AWS Lightsail** (a small rented computer): about $5 a month (512 MB) or $12 (2 GB). Simple, flat bill, background work just runs. You do the updates and security. Swish already gets you AWS practice.
   - **GCP Cloud Run** (runs your container only when needed): likely near $0 at your size, with a free allowance. Catch: it slows your code after the reply is sent, so the worker needs "instance-based billing" or a separate job queue. New cloud to learn.
   - **Render** (does the server upkeep for you): about $7 a month. Easiest, but teaches the least cloud.
   - **EC2** (the same kind of rented computer, more settings): Swish already runs on one, so you know it, and it's the better Terraform practice. Parts are billed separately.
   - **ECS** (AWS runs your containers for you): more pieces and cost than one small app needs. A later step.
   - **Open:** leaning AWS Lambda (see "If Lambda" below), not final.
2. **Database**, where saved items live. Brief said Supabase. Your guess: Supabase, or Firebase if GCP?
   - Host and database are separate choices: Supabase works fine with AWS or GCP.
   - **Supabase** (Postgres, a SQL table database, plus logins): $0 to start but pauses after a week idle, then $25 a month. Word search is built in, and SQL carries over to interviews.
   - **Firebase Firestore** (stores documents instead of tables): generous free daily allowance. Catch: full-text search needs the Enterprise edition, and searching your saves is the whole product.
   - Claude's lean: Supabase, whichever host you pick.
   - **Decision:** Supabase
3. **Language and web framework**, what receives Instagram's messages. Brief said Python, FastAPI. Your guess: TS could work, but you lack a Python project.
   - Your reason is a good one, and it matches your LeetCode language.
   - **Python + FastAPI**: fills the gap in your projects, Gemini and MCP libraries are ready, and request shapes get checked from your type hints.
   - **TypeScript**: also has both libraries and suits a web dashboard later, but adds no Python to your resume.
   - **Decision:** Python + FastAPI
4. **Job list**, a to-do list of posts waiting to be processed. Your guess:
```
HOST = a computer that stays on, renting it is decision 1
┌───────────────────────────────────────────────┐
│ your code: "got a Reel" ──► writes a to-do     │
│                                  │             │
│ your code: worker  ◄── picks it up ┘  ──► Gemini│
└───────────────────────────────────────────────┘
```
   - Why: Instagram wants an answer in seconds, and watching a video takes longer. So you note it down, answer, then do the work.
   - **A table in Supabase:** nothing new to pay or run, survives restarts. You write the retry rule.
   - **In memory (FastAPI BackgroundTasks):** least code, but a restart loses the list.
   - **Redis + Celery** (a separate queue service): made for this, but one more thing to run and pay for.
   - **Open:** goes with the host. On Lambda it would be SQS.
5. **AI model**, what watches the posts. Your guess: cheapest that does the job, Gemini over Haiku.
   - You're right for Reels: Claude Haiku 5.5 reads text and images only, no video or audio.
   - It is cheaper for images ($0.10 in / $0.50 out per million tokens, against Gemini Flash-Lite's $0.30 / $2.50), but two models means two setups.
   - Claude's lean: `gemini-3.5-flash-lite` for everything. Move up only if Stage 0 teardowns are weak.
   - **Open:** picked after the Stage 0 comparison.
6. **MCP library and login**, how your AI connects. Brief said FastMCP. Your guess: not sure yet, new to MCP.
```
you: "what was that hook?" ──► Claude ──► your MCP server ──► database
                                          (a menu of functions:
                                           search_saves, get_save)
```
   - MCP is a standard way for an AI app to call your functions. FastMCP turns a Python function into one of them.
   - Login: a secret token the app sends with each request. No choice needed until Stage 1.
   - **Open:** explored later, starting with the Stage 0 dummy tool.
- Later, not now: website and sign-up, payments, domain.
- Also needed, little to choose: Meta app, Gemini API key, GitHub repo, privacy policy page, error logs.
- Rough running cost to start: about 1¢ per Reel, plus the server (likely near free on Lambda).

## Host and job list go together (from arch-challenger)
- **Cloud Run** needs **Cloud Tasks** (a queue that calls your worker). A loop polling a job table doesn't work when everything is switched off.
- **AWS Lambda + SQS** is the same pattern on AWS, likely near free at this size.
- **EC2** is the only one of the three where the simple job-table loop just works.
- On any of them: a unique message ID, retries with a limit, and a cap on how many copies can run.

## If Lambda (leaning, not final)
- Three functions: intake, worker, MCP. SQS replaces the job list; Supabase still records each item's status.
- A dead-letter queue keeps jobs that keep failing. One job at a time, with a cap on copies.
- Nothing stays in memory between calls. Videos go in temporary storage and are deleted. MCP runs stateless.
- Each function gets an HTTPS address (Function URL). FastAPI runs through AWS Lambda Web Adapter.
- Deploy: GitHub Actions builds the Docker image, pushes it to AWS's image store (ECR) and updates the functions. Terraform later.

## Statuses (Tomi's design)
- `received`: intake saves the item, then puts the job in SQS.
- `analysed`: worker saves the teardown JSON and this status in one write.
- `replied`: saved after the DM is sent.
- `failed`: after the last retry; the user gets a message saying so.
- A retry reads the status and continues from there.

## Required: Docker and CI/CD
- **Docker** from the first slice, so the host can be changed later.
- **CI/CD** with GitHub Actions: every push runs the tests, and a merge to main deploys.
- **Budget:** about $220 in AWS credits left, shared with Swish (almost $20 in its first month). Set a billing alert on whichever cloud you use.

## Login and permissions (draft)
- **Stage 1, only you:** no login page. One secret token for your AI, and only your Instagram ID is accepted.
- **Stage 2, testers:** sign in on a small web page with Supabase Auth, get a pairing code, DM it to the bot. Each person gets their own token and can revoke it.
- **Meta to your server:** the signature check proves a message really came from Meta.
- **Roles:** `user` (only their own saves) and `admin` (you: usage and limits, not reading people's saves by default).
- **Rule:** every database read and write in `core/` filters by `user_id`, with a test that user A can't see user B's items.

## Repo shape, so worktrees don't collide (draft)
A worktree is a second folder of the same repo, on its own branch, so two pieces can be built side by side.
- `intake/` (Instagram), `worker/` (Gemini), `mcp/` (your AI), one job each.
- `core/`: the saved-item shape and all database access. Only this touches the database.
- Build `core/` first and merge it; only then split into worktrees. One worktree per piece.
- **Decided:** one session per worktree.
- Design mode still means explaining each slice back; two worktrees at once doubles that, so start with one.

## Before Stage 1
- Before Stage 1 code, you draw the design: pieces, what moves, where data lives, what fails.
