# Services: reports, crashes, the board, the site

```
F8        → the player's words, a picture, the log, shown first → the relay → a work item on the Azure DevOps board
each run  → a few numbers, if the player said yes              → the relay → its D1 database
crash     → the engine's minidump → next start, if the player said yes  → Sentry
```
No secret is in the game: Sentry's DSN is public by design, everything else is behind the relay. Set it up before the first playtest, one service at a time, in this order. Free plans without a card stop instead of charging. Each service gets its lines in `docs/SERVICES.md`.

The scaffold has the relay whole. The game's side of it (consent, F8, crash sender) is a pattern, described below, that you write when you get here.

## 1. The relay (Cloudflare Worker + D1): `tools/relay`
`py tools/suite.py quick --only relay` tests it with nothing installed. To switch it on:

| Who | What |
|---|---|
| Owner | a Cloudflare account; an Azure DevOps personal access token with *Work Items: Read, write & manage* only |
| Agent | in `tools/relay`: `npm install` |
| Owner | `npx wrangler login` |
| Agent | `npx wrangler d1 create <slug>-relay`; its id, and Azure's organization and project, into `wrangler.toml` (`FILL_IN_...`) |
| Agent | the tables: `npx wrangler d1 execute <slug>-relay --remote --file schema.sql`. If `--file` is refused for this login, one statement at a time with `--command` |
| Agent | `npm run deploy` (it runs the test first). It answers 503 until its secrets are in |
| Owner | types each at wrangler's prompt: `npx wrangler secret put ADO_TOKEN`, `... SALT` (32 or more random characters), `... SENTRY_DSN` (step 2) |
| Agent | the token's end date in `src/tokens.json`, deploy again, one report sent by hand, look at the board |

- Always `npm run deploy`, never a bare `wrangler deploy`: that would drop the Steam app id.
- With the game's own Steam app, add the secret `STEAM_WEB_API_KEY` (Steamworks, a publisher key): then every request must carry a ticket (`X-Steam-Ticket`, from `GetAuthTicketForWebApi("<slug>-relay")`) that Steam confirms. Until then a sender is a random id the game made on its PC (`X-Sender`, 32 hex digits). Ship the game that sends tickets before setting the key.
- Limits are in `wrangler.toml`. Add your game's own numbers to `SESSION_KEYS` in `src/index.js`; the table needs no change.
- Read the numbers: `npx wrangler d1 execute <slug>-relay --remote --command "SELECT data FROM sessions"`.
- Once a day it deletes what's past 90 days, on the board too, and warns before a token runs out: on the board and, through a Sentry event, by email. A service never carries the only warning of its own end. A changed cron time can take a while to apply.

## 2. Sentry
1. Owner: a free Developer account, a project of type *Unreal* or *Native*; its DSN goes in the relay and in the game's settings (**in quotes**: `//` starts a comment in an ini). An organization token for symbols goes in the secrets folder as `sentry_token.txt`.
2. Owner, **before the first real event**: Data Scrubber, Default Scrubbers and Prevent Storing of IP Addresses on, Store Minidumps off. Sentry still keeps a rough location: under Advanced Data Scrubbing add `[Remove] [Anything] from [user.geo.**]` and `[Mask] [Usernames in filepaths] from [** || debug_meta.**]`.
3. Owner: an alert that emails on new issues, and one on every event in the environment `ops` (the relay's reminders).
4. Agent: `sentry_org` and `sentry_project` in `game.json`, `sentry-cli` on PATH. From then `tools/steam/upload.py` sends each build's symbols; without them a Shipping crash is a list of numbers.
5. Once for real: package, crash it on purpose, start it again, and read the event **field by field**. Is the stack readable? Is there anything that shouldn't be there?

## 3. The game's side
- **Ask once**, at the first start: *Send crash reports and run summaries?* Until there's an answer nothing is written to be sent. "No" deletes what was kept. The setting stays in the menu.
- **Crash:** the engine writes `UEMinidump.dmp` and `CrashContext.runtime-xml` in `Saved/Crashes`, with `IncludeCrashReporter=False` too. Each run keeps a small file of notes (version, map, host or guest, PC parts), matched to a crash by process id **and** start time. At the next start: a multipart POST to `https://<host>/api/<project>/minidump/?sentry_key=<key>`, a `sentry` field of JSON (level, release, environment, tags, contexts) and the dump as `upload_file_minidump`. The same crash once a day, three a start, none older than a week. This also works under Easy Anti-Cheat, where a crash handler outside the game can't.
- **Bug report (F8):** the picture is taken before the page covers the game, a JPEG of at most 1280×720. The log is a ring of the last 64 KB in memory. All but the player's own words is scrubbed of names, accounts, Steam ids, addresses and the user in paths, by a function in `Core/` with a test for each kind. The player sees what goes. One a minute; what can't be sent is saved on the PC, and they're told.
- **Run summary:** sent at the next start, kept until taken, 30 days at most.
- `UE_LOG` is compiled out of Shipping with the launcher's engine: give the game its own log macro that writes to the ring there (`#if NO_LOGGING`).
- `-CrashTest=null` to crash on purpose. A test run uses only addresses from its command line. The test plays the package against stand-ins: not asked yet, yes, and no.

## 4. Azure DevOps
The repository with LFS and locks (`references/setup.md`, step 4), and the board. Players' reports arrive tagged `player-report`. Read them at the start of a session, move what's real into `docs/BUGS.md` with a class, close the item when its fix ships. *Agile* projects have Bugs; in a *Basic* one the relay files Issues. Tokens last a year at most.

## 5. The site (Cloudflare Pages)
Steam needs a privacy policy at an address, and press wants a kit. A small Python script (`tools/build_site.py`, written then) turns the same texts the game shows into static pages in `build/site`: no scripts, no cookies, no analytics. The owner deploys: `npx wrangler pages deploy build/site --project-name <slug> --branch main`. One file is 25 MiB at most: videos smaller, or on YouTube. Vercel's free plan forbids commercial use.

## Privacy, in short
Collect what fixes bugs. Say what, before; show it; let them refuse; delete on a schedule. No address, no location, no chat, no names: not read, not hashed, not kept. `docs/SERVICES.md` and the privacy policy say the same, and a new field means both change first. If children are likely to play, or anything is sold or profiled, or real terms are needed, the owner sees a lawyer: this isn't legal advice.
