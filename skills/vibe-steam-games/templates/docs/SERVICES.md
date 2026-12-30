# Outside services

Every one, before it's used. A new field sent means this page and the privacy policy change first.

| Service | For | Who reaches it | What it's sent | Kept | Free up to | When it's down |
|---|---|---|---|---|---|---|
| Azure DevOps | the code; the board | us; the relay | bug reports | reports 90 days | 5 people | the game keeps the report on the PC |
| Steam | playing together | the game | Steam's own | Valve's terms | | local play only |
| Cloudflare: the relay | bug reports, run summaries | the game, after a yes | see below | 90 days | 100,000 requests a day | tried again at the next start |
| Sentry | crashes | the game, after a yes | see below | by its plan | 5,000 events a month | tried again at the next start |

## What leaves a player's PC
| What | When | Fields |
|---|---|---|
| A bug report | the player sends it, having seen it | their words, a picture, the scrubbed log, version, map, PC parts |
| A run summary | the next start, if they said yes | `SESSION_KEYS` in `tools/relay/src/index.js` |
| A crash | the next start, if they said yes | the minidump, version, map, PC parts |

Never: an address, a location, a name, a Steam id, chat.

## Secrets (where they are and when they run out, never their value)
| Secret | Where | Runs out | To renew |
|---|---|---|---|
| Azure DevOps token, *Work Items: read, write & manage* | the relay's `ADO_TOKEN` | | `tools/relay/src/tokens.json` |
| The relay's salt | the relay's `SALT` | never | |
| Sentry's symbols token | secrets folder, `sentry_token.txt` | | |
| Steam publisher Web API key | the relay's `STEAM_WEB_API_KEY` | never | |
