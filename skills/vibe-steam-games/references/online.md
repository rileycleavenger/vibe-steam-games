# Playing online over Steam, hosted by a player

A design that works, why, and what goes wrong.

## How it fits together
- (A design for later than the scaffold, which starts in the test room.) Every player starts in their **own room, already listening** (`LocalMapOptions=?listen` in the game's maps settings), with a Steam lobby open to friends. There's no "host" button. Joining a friend leaves your room; losing them brings you back to yours.
- **OnlineSubsystemSteam** gives identity, lobbies, invites. **SteamSockets** carries the game: peer to peer through Valve's relays, free, with no port to open and no address shown to the others.
- An invite, "Join Game" in the friends list, and starting the game from an invite (`+connect_lobby`, handled by the subsystem) all end in the same join.
- The network driver list belongs under `[/Script/Engine.Engine]`. Under another heading it's silently ignored and the game quietly uses plain IP. Check the driver's class in the running game, not the .ini.
- The scaffold's `Config/DefaultEngine.ini` has it all; a Lyra project needs it added:
```
[/Script/Engine.Engine]
!NetDriverDefinitions=ClearArray
+NetDriverDefinitions=(DefName="GameNetDriver",DriverClassName="/Script/SteamSockets.SteamSocketsNetDriver",DriverClassNameFallback="/Script/OnlineSubsystemUtils.IpNetDriver")
[OnlineSubsystem]
DefaultPlatformService=Steam
[OnlineSubsystemSteam]
bEnabled=true
SteamDevAppId=480
bRelaunchInSteam=false
[PacketHandlerComponents]
+Components=OnlineSubsystemSteam.SteamAuthComponentModuleInterface
```
- Plugins: `OnlineSubsystemSteam`, `SteamSockets`. The fallback is `IpNetDriver`: with `-nosteam`, copies on one PC connect to `127.0.0.1`. That's how the automatic tests play.

## Rules
- **Who is it, really?** A client writes its own Steam id into its login, so it could write anyone's. A Steam peer-to-peer connection proves an id; the host compares the two in the game mode's `PreLogin` and refuses a mismatch: find the `UNetConnection` in `Driver->ClientConnections` that has no controller yet and the same `PlayerId` and address; if its `GetRemoteAddr()` is of protocol `SteamSocketsP2P`, that address **is** the Steam id Steam proved. Do this before bans, saved progress or "friends only" mean anything.
- **Versions:** the engine refuses a different `ProjectVersion` by itself, so raise it with every build players get. Tell the player in words ("runs another version"), or they'll report a broken connection.
- **Full:** `GameSession->MaxPlayers`, enforced by the host at the door. The lobby's own number is only a hint: two can join at the same moment.
- **Timeouts:** Steam gives up connecting after 10 s by default; the first connection through relays can take longer. Set 60 s to connect and 30 s when connected (`SteamNetworkingUtils()->SetGlobalConfigValueInt32` with `k_ESteamNetworkingConfig_TimeoutInitial` and `_TimeoutConnected`; the module needs the `Steamworks` third-party dependency).
- **Say why.** `OnNetworkFailure`, `OnTravelFailure` and a failed session join each get a sentence on screen. A silent return to the menu is the most reported "bug" there is.

## Facts that cost time
- A PC has one Steam account, and Steam won't connect an account to itself. Real tests need two PCs or a VM (`references/testing.md`).
- Development builds pass their app id through the environment (`SteamAppId`), so `steam_appid.txt` isn't needed and must never ship.
- With the Steam subsystem running, Steam's callbacks can arrive on the online thread. Go to the game thread before touching a UObject.
- `FindSessionById` isn't implemented for Steam lobbies in the engine's subsystem.
- `ClientTravel` keeps the old world ticking until the new one is ready. Timers and widgets of the old world still run: check the world before acting.
- A client that failed to join gets a failure event with no world attached.
- A leaving player's pawn is already gone when `Logout` runs. Drop what they carried in the pawn's own `EndPlay` or `UnPossessed`.
- The overlay appears only when Steam started the game or knows it's running, and never in a `-nullrhi` test.
- The host's upload is the limit: measure it (`stat net`). 16 moving players cost very roughly 0.3 Mbit/s with sensible replication. Four players on home internet are no problem.

## When the host leaves
The default: the session ends, everyone is told, and each is back in their own room. For a game played in rounds with friends that's fine; keep progress between rounds on each player's own PC or in Steam Cloud.

**Host migration** (another player takes over) is weeks of work. It has been done on this stack, and what made it work:
- The host sends the others a snapshot of the whole rules state every few seconds. Design the state for it from the start: anything that lives only in actors is lost.
- The next host is agreed in advance, not voted on after the loss. A planned leave hands over properly and is far more reliable than recovering from a crash.
- The Steam lobby outlives the connection: its member list tells a crashed host from someone's own internet being down.
- Everyone reconnects to the new host and gets their player back by proven id. Keeping the map loaded instead of travelling brings the pause down to a second or three.
- Better than any of it: give hosts a reason to stay to the end.

## Easy Anti-Cheat (free, from Epic Online Services)
Only when strangers compete, and after everything else works. It works for player-hosted games (peer-to-peer mode); a cheating host is still the host.
1. Owner: an EOS product in Epic's Developer Portal, a client policy that allows peer-to-peer and Anti-Cheat, Steam as an identity provider (it needs the game's own app id), and the anti-cheat's keys into the secrets folder.
2. The game signs in to EOS Connect with its Steam session ticket. Sign-in by device id is refused by that policy.
3. In code: `EOS_AntiCheatClient_*` in peer-to-peer mode (`EOSShared` gives the SDK): begin a session, register each peer, carry its messages over your own connection, act on violations.
4. At each Shipping package, after the symbols are out and before the upload: the anti-cheat's own tool signs the files, and its installer and `start_protected_game.exe` go beside the game. The installer gets a step with its own `HasRunKey` in `tools/steam/installscript.vdf`.
5. Steam's launch option starts `start_protected_game.exe`, not the game.
6. **Set the policy's Anti-Cheat actions on purpose** in the portal: left alone, a cheater is reported and nothing happens. Turned on, every copy not started through the launcher is refused, your unprotected test packages too.
7. Under it no other program may read the game: outside crash handlers fail. The engine's own minidump, sent at the next start, still works (`references/services.md`). Proton (Steam Deck) has its own switch in the portal.

## Dedicated servers
A source-built engine with the Linux cross-compile toolchain, rented machines, a monthly bill, and matchmaking to fill them. In outline: `BuildCookRun -server -serverplatform=Linux -noclient -serverconfig=Shipping ...`, run as `./<Game>Server.sh <map> -log -port=7777` with that UDP port open; one small machine for playtests, a fleet host with measured cost per match before release. Players' depot gets the client only. This part isn't proven by the finished game.
