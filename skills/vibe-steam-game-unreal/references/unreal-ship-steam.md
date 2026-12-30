# Shipping an Unreal game on Steam

`../../vibe-steam-game/references/steam-release.md` has the timeline, picture sizes and general checklist. This page adds Unreal and online play; `project-tools.md` describes the packaging and upload scripts. Valve changes details: check the Steamworks pages before every deadline. **The owner alone publishes, submits, sets prices and releases.**

## Packaging
A Development package for tests, a Shipping one for players. Shipping also shows its commit, keeps its symbols aside, and carries the Visual C++ runtime, Steam's install script and the licence texts. Only what's committed gets uploaded.

## Before the first upload
1. The owner joins Steamworks (identity, bank, tax), pays $100, and gets the app id. **A 30-day wait** to release starts.
2. The id goes in `steam.env`, and from there into `SteamDevAppId`, the install script and the relay.
3. In Steamworks: a Windows depot; a launch option with `<Game>.exe`, 64-bit, Windows; **no** redistributables ticked (the install script brings the right one); a `playtest` branch with a password.
4. A separate Steam account for uploads, allowed only *Edit App Metadata* and *Publish App Changes To Steam*, with Steam Guard.
5. Turn on **Steam Input** for controllers other than Xbox: Unreal on Windows reads XInput only.

## Uploading
To the `playtest` branch, never the public one. Rehearse first (`--dry-run`). The owner types the password into steamcmd's own prompt. steamcmd may sign the Steam client on this PC out.

Going live and going back are both one choice in Steamworks (SteamPipe → Builds), made by the owner. Write down the live build's id first.

Playtests: friends in the partner group or with a key can enter the branch password. **Steam Playtest** is a separate free app for strangers.

## The store page
- Needs ≥ 5 screenshots of real play at 1920×1080, the capsules, a short description (≤ 300 characters), tags (use all 20, the most specific first) and system requirements measured on real PCs. A trailer with play in the first 5 seconds.
- Capsules carry the game's name and nothing else: no reviews, no "new", no prices.
- Everything on it must be true of the build: players, languages, controller support.
- Review takes days: hand in ≥ 7 business days ahead. **Coming Soon ≥ 2 weeks** before release, and months are better. The date can't move in the last 2 weeks.
- **Content survey:** three parts: general content, mature content, generative AI. Declare AI-made pictures, sound, text or voices that players see or hear, in the game or on the page. Coding help isn't what it asks about. Steam gives age ratings from the answers. Germany hides games without one. Simulated gambling, and violence, change where it may be sold: answer exactly.
- Link a privacy policy that says what `docs/SERVICES.md` says.

## Price
- Compare five similar games of similar size. Friends buy together, so the price is multiplied by the group: small co-op games do well low.
- A launch discount (10 to 15% is common, 40% is the most) is set **before** release and runs 7 to 14 days. After it, no other discount for 30 days. Raising the price also blocks discounts for a while.
- Take Valve's suggested regional prices, then look at each. A regional price can't be removed once saved, only changed.

## Being seen, without money
1. The page as early as the game looks like itself. Wishlists before launch decide what Steam shows.
2. **Short vertical clips,** two or three a week, something happening in the first second. Funny failures of friends beat trailers.
3. **Steam Next Fest,** once, with a demo that's good.
4. **Creators:** small ones who already play this kind of game (roughly 50 to 2,000 viewers on Twitch, 10,000 to 500,000 subscribers on YouTube). A short mail: one personal line, one sentence on the game, a clip, and **keys for the whole group** in the mail itself. One follow-up a week later. Keys can work before release (*Release State Override*); a new developer can request them only some weeks after getting the app id. Curator Connect sends copies without keys.
5. Reddit: take part for weeks before posting your own. Press: three to six weeks before, with a press kit.
6. Links with UTM tags show what worked, in Steamworks.

Everything public is written for the owner to post, never posted by Claude.

## Release checklist
Copy into `docs/RELEASE.md`. Every line, on the exact build that ships. A line that fails stops the release.

**The build**
- [ ] `docs/BUGS.md` has no open [A], and every [B] has been looked at
- [ ] `docs/PATCH_NOTES.md` has this version; the version number is new and higher
- [ ] committed, the `full` suite passes on that commit
- [ ] the Shipping package, symbols kept and sent
- [ ] a two-hour run with no crash and no growing memory
- [ ] performance within 10% of the last release, on the slowest PC it promises to run on

**From Steam, on a second PC that never had Unreal** (the `playtest` branch)
- [ ] installs, starts, and the Visual C++ runtime installs by itself
- [ ] a whole game with real people on different networks: invites, joining through the friends list, someone leaving and coming back
- [ ] Steam overlay; starting with Steam offline says something sensible
- [ ] alt-tab, window and full screen, 1080p, 4K and Windows scaling at 150%
- [ ] a controller, and a second kind of controller
- [ ] settings and progress still there after an update
- [ ] sound: the right device, volumes, nothing too loud
- [ ] the credits, in the game
- [ ] a crash made on purpose arrives in Sentry readable; a bug report arrives on the board

**The page**
- [ ] screenshots, features, languages, players and system needs are true of this build
- [ ] the content survey still fits, including the AI question
- [ ] the live build's id is written down, to go back to

**Then, the owner:** sets the build live on the default branch, and plays it from the public page.

**After:** watch Sentry and the board for the first hours. Going back: Steamworks → SteamPipe → Builds → the old build → default.

## Release day and after
The checklist, then the owner presses the button. Watch Sentry and the board for the first hours. A fix: new version number, patch notes, `full`, the test branch, then live. Answer reviews kindly or not at all.

# With dedicated servers
Only for games that need them (SKILL.md, *Choose first*).

## Builds (BuildCookRun)
- **Client (Win64 Shipping):**
  `Engine\Build\BatchFiles\RunUAT.bat BuildCookRun -project="<path>.uproject" -platform=Win64 -clientconfig=Shipping -build -cook -stage -pak -iostore -archive -archivedirectory="<out>\client" -noP4 -utf8output`
- **Dedicated server (Linux):**
  `... BuildCookRun -project="<path>.uproject" -server -serverplatform=Linux -noclient -serverconfig=Shipping -build -cook -stage -pak -archive -archivedirectory="<out>\server"`
  This needs a source-built engine plus the Linux cross-compile toolchain for your engine version.
- Run the server with: `./<Game>Server.sh /Game/Maps/<Map>?listen -log -port=7777`. Open the UDP port on the host.
- Read the full UAT log for `Error:` and `Warning:` lines in your code, and quote the summary. Cook warnings about missing references are real bugs.

## Online services
- **EOS** (sessions, lobbies, voice, Easy Anti-Cheat, player reports and sanctions): create a product in the Epic Developer Portal, link Steam as an identity provider, and log in through EOS Connect with the Steam session ticket. Lyra's CommonUser layer already wraps sessions. Check Lyra's docs for your version to confirm which online stack it uses by default before you change any config.
- **Easy Anti-Cheat:**
  - Enable it in the EOS portal and integrate the EAC client and server modules.
  - The game must **launch through the EAC bootstrapper**. Set this as the Steam launch option.
  - Turn on **Linux/Proton support in the EOS portal**, or Steam Deck players will be kicked.
- **Dedicated server hosting:**
  - Start with one Linux VM for playtests.
  - Before Early Access, choose a fleet host (Edgegap, Amazon GameLift, Hathora, etc.) and measure cost per match in the soak test.
  - Don't put server credentials in the repo. They belong in CI secrets, which the user adds themselves.

## Steam depots for a client/server game
- Ship **only the client** to players: one depot for Win64. A Linux client is optional, because Proton runs the Win64 build on Steam Deck if EAC allows it.
- Distribute server builds separately: to your hosting provider, or as a separate Steam "dedicated server" tool app if you let players host. Never ship server builds in the player depot.
- The SteamPipe VDFs from `../../vibe-steam-game/templates/steam/` work unchanged. Point `ContentRoot` at the archived client directory.

## Release extras for online games
- **Server-side kill switch:** a config value that can disable a broken item or mode without a client patch.
- **Player reports** go through EOS, and the Steam page links your Discord.
- **Region choice:** start with one region. Matchmaking a 16-player game needs a healthy player count, so expect weekends-only scheduled playtests early on.
