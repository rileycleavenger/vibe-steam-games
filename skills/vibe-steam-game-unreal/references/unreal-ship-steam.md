# Shipping an Unreal multiplayer game on Steam

Read `../../vibe-steam-game/references/steam-release.md` first. The Steamworks timeline, store assets, AI disclosure and pre-release checklist all apply unchanged. This file adds the Unreal and online specifics.

## Builds (BuildCookRun)
- **Client (Win64 Shipping):**
  `Engine\Build\BatchFiles\RunUAT.bat BuildCookRun -project="<path>.uproject" -platform=Win64 -clientconfig=Shipping -build -cook -stage -pak -iostore -archive -archivedirectory="<out>\client" -noP4 -utf8output`
- **Dedicated server (Linux):**
  `... BuildCookRun -project="<path>.uproject" -server -serverplatform=Linux -noclient -serverconfig=Shipping -build -cook -stage -pak -archive -archivedirectory="<out>\server"`
  This needs a source-built engine plus the Linux cross-compile toolchain for your engine version.
- Run the server with: `./<Game>Server.sh /Game/Maps/<Map>?listen -log -port=7777`. Open the UDP port on the host.
- Read the full UAT log for `Error:` and `Warning:` lines in your code, and quote the summary. Cook warnings about missing references are real bugs.

## Online services
- **Steam:** enable `OnlineSubsystemSteam` and configure `DefaultEngine.ini` with your App ID. Use `480` (Spacewar) until you have one. Steam handles the store, ownership and the overlay.
- **EOS** (sessions, lobbies, voice, Easy Anti-Cheat, player reports and sanctions): create a product in the Epic Developer Portal, link Steam as an identity provider, and log in through EOS Connect with the Steam session ticket. Lyra's CommonUser layer already wraps sessions. Check Lyra's docs for 5.8 to confirm which online stack it uses by default before you change any config.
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
- **Playtest app:** Steam "Playtest" lets you run closed or open playtests without wishlist cannibalisation. Use it for the multiplayer slices.
- **Server-side kill switch:** a config value that can disable a broken item or mode without a client patch.
- **Crash and log upload:** turn on the Crash Reporter (or a service like Sentry or BugSplat) before the first public playtest.
- **Player reports** go through EOS, and the Steam page links your Discord.
- **Region choice:** start with one region. Matchmaking a 16-player game needs a healthy player count, so expect weekends-only scheduled playtests early on.
