# Crash reports, bug reports and privacy

Set this up before the first playtest: friends say "it crashed" and nothing more.

```
crash     → the engine writes a minidump in Saved/Crashes → next start, if the player said yes → Sentry
F8        → the player's words, a picture, the log, shown first → the relay → the project's board
each run  → a short summary, if the player said yes → the relay → its database
```
No plugin and no secret in the game: Sentry's DSN is public by design, and the board's token is only in the relay.

## In the game
- **Asks once,** at the first start: *Send crash reports?* Until there's an answer nothing is written to be sent. "No" deletes what was kept.
- **Crash:** each run keeps a small file of notes (version, map, host or client, PC parts, a code like `7KQ2-M9XD`). A crash is matched to its run by process id **and** start time, because Windows reuses ids. The notes are deleted or marked closed on a clean exit. It's sent as a multipart form to `https://<host>/api/<project>/minidump/?sentry_key=<key>` (all from the DSN): a `sentry` field with JSON (level, release, environment, tags, contexts) and the dump as `upload_file_minidump`. The same crash goes once a day; at most three per start; none older than a week.
- **Bug report (F8):** the picture is taken before the page covers the game. All text except the player's own words is scrubbed: names, accounts, Steam ids, addresses, the Windows user in paths. That function lives in `Core/`, with a test for every kind of text. The log is a ring of the last 64 KB kept in memory; the picture a JPEG of at most 1280×720 and 1 MB. One report a minute. If it can't be sent it's saved on the PC and the player is told.
- **Summary of a run:** version, minutes, closed normally or crashed, errors, a few of the game's own counts. Sent at the next start, kept until the relay takes it, 30 days at most.
- **A test run** uses only addresses given on its command line, so no test can reach a real service. The test plays the packaged game against stand-ins for Sentry and the relay: not asked yet, yes, and no.
- **A switch to crash on purpose** (`-CrashTest=null|fatal|stack`), to try it all.

## Switching it on
1. **Sentry:** a free Developer account, a project of type *Native* or *Unreal*. Its DSN goes in the game's settings, in quotes. An organization token, in the secrets folder, is for uploading symbols only.
2. **Sentry's privacy settings,** before the first real event; by default it can keep addresses and a rough location. Data Scrubber on, Default Scrubbers on, Prevent Storing of IP Addresses on, Store Minidumps off. Advanced Data Scrubbing: `[Remove] [Anything] from [user.geo.**]` and `[Mask] [Usernames in filepaths] from [** || debug_meta.**]`.
3. **The relay** (below): `npx wrangler login`, `d1 create`, the tables, two secrets the owner types at wrangler's prompt (`ADO_TOKEN`: an Azure DevOps token that may only *read, write & manage work items*; `SALT`: long random text), deploy. If `wrangler d1 execute --remote --file` is refused, send the statements with `--command`.
4. **Once for real:** package, `-CrashTest=null`, start again, and read the event in Sentry **field by field**: is the stack readable, and is there anything that shouldn't be there? Send one bug report and look at the board.

## The relay
A small Cloudflare Worker with a D1 database, both free.

| Route | Does |
|---|---|
| `POST /v1/report` | checks a report (JSON, 16 KB), files a work item on the board, answers its id and a one-time upload key |
| `PUT /v1/report/<id>/screenshot`, `/log` | attaches the picture (1 MB) or the log (256 KB), once each, with the key |
| `POST /v1/session` | keeps a run's summary (8 KB), known fields only |
| `GET /v1/config` | the share of crashes to send |

- It answers 503 until its secrets are set. All text is escaped before it goes on the board. No answer ever carries a token.
- Limits: 5 reports a day from one sender, 300 in all; 50 summaries from one sender, 20,000 in all.
- It **never reads a sender's address or location** (`CF-Connecting-IP`, `request.cf`). A sender is a random id the game made on its PC, kept only as a salted code that changes daily.
- Once the game has its own Steam app and the relay a Steam Web API key, every request carries a ticket (`GetLinkedAccountAuthToken` with `WebAPI:<identity>`) that Steam confirms (`ISteamUserAuth/AuthenticateUserTicket`).
- Once a day (a cron trigger): old rows and players' reports past 90 days are deleted, the board's token is tried, and the owner is reminded 30 days, 7 days and 0 days before a token runs out: on the board, and by email through a Sentry event. A service never carries the only warning of its own end. Reminders run before deletes, and each part fails alone.
- Test it on this PC with `wrangler dev --local` and stand-ins for the board, Sentry and Steam.
- A project of Azure's *Basic* process has no Bug type: fall back to Issue, then Task. Another board works the same way.

## Symbols
A Shipping crash without symbols is a list of addresses. Take the `.pdb` files out of the package (they never ship: they're most of an update and a map of the code), keep them for every build players have, and send them: `sentry-cli debug-files upload --org <org> --project <project> --wait <folder>`, the token in `SENTRY_AUTH_TOKEN`, never printed.

## Limits, not bills
Free plans without a card stop instead of charging. Sentry: 5,000 events a month; turn the relay's share down and games follow without an update. Cloudflare: 100,000 requests a day.

## Facts about the engine
- Its crash folder has `UEMinidump.dmp` and `CrashContext.runtime-xml` (process id, seconds since start, a hash of the call stack). It's written with `IncludeCrashReporter=False` too, which keeps Epic's own reporter out of the package.
- `UE_LOG` is compiled out of Shipping with a launcher engine. Give the game its own log macro that writes to the bug report's ring there (`#if NO_LOGGING`).
- A URL in an `.ini` needs quotes: `//` starts a comment.

## Privacy, in short
Collect what fixes bugs. Say what, before; show it; let them refuse; delete on a schedule. No address, no location, no chat, no names. Write it in `docs/SERVICES.md`, and in the privacy policy the store page links to. A new field means both change first. If children are likely to play, or anything is sold or profiled, the owner needs real legal advice: this isn't it.
