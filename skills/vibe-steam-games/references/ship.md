# Shipping on Steam

Valve changes details: check the Steamworks pages before every deadline. **The owner alone pays, submits, publishes, sets prices and releases.** Draft everything for them.

## When (L is launch day)
| When | What |
|---|---|
| the loop is fun | Steamworks: identity, bank and tax, $100 (back after $1,000 of sales). **30 days** must pass before a release |
| L − 6 to 3 months | the store page: hand in for review 7 business days ahead, then **Coming Soon**. Every week up collects wishlists |
| 3 weeks after the app id | a new developer can ask for keys, for friends and creators |
| L − 4 weeks | a release candidate for Valve's build review (allow two weeks; newer builds can still go up meanwhile) |
| L − 2 weeks | the latest for Coming Soon to be up; from here the date is locked |
| L | the owner presses Release |

## Packaging
```
py tools/package.py                                  Development: for tests
py tools/package.py --config Shipping --name Ship    what players get
```
The editor closed, the tree committed. The first cook compiles every shader: an hour or more. Shipping also carries the Visual C++ runtime and Steam's install script, and its symbols go to `build/symbols`. Before the first release add the engine's licence texts (`references/licensing.md`). **Look in the package**, not only the editor: what's missing is usually an asset loaded by name, or a material on one slot.

Shader stutter: record a PSO cache by playing the package with `-logPSO`, turn the recordings into a `.spc` with the engine's `ShaderPipelineCacheTools`, and put it in `Build/Windows/PipelineCaches`. Do it once the look is settled.

## The first upload
1. Owner, in Steamworks: a Windows depot (app id + 1); a launch option with the game's exe, Windows, 64-bit; **no** redistributables ticked (the install script brings the right one); *Steam Input* on for controllers other than Xbox (Unreal reads only XInput). Then Publish.
2. Owner: a separate Steam account for uploads, with only *Edit App Metadata* and *Publish App Changes To Steam*, and Steam Guard.
3. `py tools/game.py app-id <number>`, commit; deploy the relay again.
4. steamcmd into `tools/steam/steamcmd` (git ignores it).
5. An entry in `docs/PATCH_NOTES.md`, `ProjectVersion` in `Config/DefaultGame.ini`, commit, `py tools/suite.py release`.
6. `py tools/steam/upload.py --dry-run`, read `files.txt`, then `--user <build account>`. The owner types the password into steamcmd's own prompt. It may sign the Steam client on this PC out.
7. Commit `docs/steam_uploads.csv`.
8. Owner: SteamPipe → Builds, set live on `default` (before release only the owner and key holders can install it; Steam makes other branches only after that). Then a `playtest` branch with a password, and `--branch playtest` from then on.

Every later build: a new higher version, patch notes, release tier, upload, `playtest`, then the owner sets it live. Going back is the same choice with the old build: write down its id first. **Steam Playtest** is a separate free app, for strangers.

## The store page
- Capsules (check the *Graphical Assets* page): header 920×430, small 462×174, main 1232×706, vertical 748×896; library capsule 600×900, hero 3840×1240, logo 1280×720 transparent; page background 1438×810. The game's name and nothing else on them: no reviews, no "new", no prices.
- At least 5 screenshots of real play at 1920×1080 or more, at the highest settings, the best three first. A trailer of 30 to 90 seconds, play in the first 5.
- A short description (300 characters), all 20 tags, the most specific first, system requirements measured on real PCs.
- Everything on it true of the build: players, languages, controller support.
- **Content survey:** general content, mature content, generative AI. Declare AI-made pictures, sound, text or voices that players see or hear, in the game or on the page. Coding help isn't what it asks about. Age ratings come from the answers, and simulated gambling or violence change where it may be sold: answer exactly.
- A privacy policy that says what `docs/SERVICES.md` says (`references/services.md`, step 5).

## Price
- Compare five similar games of similar size. Friends buy together, so the price is multiplied by the group: small co-op games do well low.
- A launch discount (10 to 15% is common, 40% the most) is set **before** release, for 7 to 14 days. No other discount for 30 days after it, nor for a while after raising the price.
- Take Valve's suggested regional prices, then look at each. A saved price can be changed but not removed: leave a currency empty before the first save if you don't want to sell in it.

## Being seen, without money
1. The page as early as the game looks like itself: wishlists before launch decide what Steam shows.
2. **Short vertical clips**, two or three a week, something happening in the first second. Friends failing beats trailers.
3. **Creators:** small ones who already play this kind of game (50 to 2,000 viewers on Twitch, 10,000 to 500,000 subscribers on YouTube). A short mail to the address on their own page: one personal line, one sentence on the game, a clip, and **keys for the whole group**. One follow-up a week later. Curator Connect sends copies without keys.
4. **Steam Next Fest**, once, with a demo that's good.
5. Reddit: take part for weeks before posting your own. Press: three to six weeks before, with a kit.
6. Links with UTM tags show in Steamworks what worked.

## Release
`docs/RELEASE.md`, every line, on the exact build that ships, installed from Steam on a PC that never had Unreal. Then the owner sets it live, presses Release and plays it from the public page. Watch Sentry and the board for the first hours. A fix: new version, notes, `release` tier, test branch, live.
