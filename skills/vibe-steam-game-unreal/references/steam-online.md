# Playing online over Steam, hosted by a player

A design that works, why, and what goes wrong.

## How it fits together
- Every player starts in their **own room, already listening** (`LocalMapOptions=?listen` in the game's maps settings), with a Steam lobby open to friends. There's no "host" button. Joining a friend leaves your room; losing them brings you back to yours.
- **OnlineSubsystemSteam** gives identity, lobbies, invites. **SteamSockets** carries the game: peer to peer through Valve's relays, free, with no port to open and no address shown to the others.
- An invite, "Join Game" in the friends list, and starting the game from an invite (`+connect_lobby`, handled by the subsystem) all end in the same join.
- The network driver list belongs under `[/Script/Engine.Engine]`. Under another heading it's silently ignored and the game quietly uses plain IP. Check the driver's class in the running game, not the .ini.
- ```
[/Script/Engine.Engine]
!NetDriverDefinitions=ClearArray
+NetDriverDefinitions=(DefName="GameNetDriver",DriverClassName="/Script/SteamSockets.SteamSocketsNetDriver",DriverClassNameFallback="/Script/OnlineSubsystemUtils.IpNetDriver")
[OnlineSubsystem]
DefaultPlatformService=Steam
[OnlineSubsystemSteam]
bEnabled=true
SteamDevAppId=480
bRelaunchInSteam=false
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

**Host migration** (another player takes over) is weeks of work, and never finished. If the game truly needs it: the host sends the others a snapshot of the whole rules state every few seconds; a planned leave hands over properly and is far more reliable than recovering from a crash; the new host is agreed in advance, not voted on after the loss; the Steam lobby outlives the connection, so its member list tells a crash from someone's own internet being down; everyone reconnects to the new host and gets their player back by proven id. Design the state for it from the start: anything that lives only in actors is lost.

## Dedicated servers and anti-cheat
Source-built engine, rented machines, a monthly bill, and matchmaking to fill them. See `references/unreal-ship-steam.md`. **Easy Anti-Cheat** is free through Epic Online Services and means: an EOS product, signing in with the Steam ticket, starting through its own launcher program, a protected build at every package, Proton turned on in its portal for the Steam Deck, and crash handlers that can't look inside the protected game. It works for player-hosted games as well (peer-to-peer mode), where a cheating host is still the host.
