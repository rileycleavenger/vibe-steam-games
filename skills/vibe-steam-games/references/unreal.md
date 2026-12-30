# Unreal multiplayer: rules and traps

Check these before writing any networked code. Most "it works in single player" bugs are on this list.

## Who exists where
| Class | Server | Owning client | Other clients |
|---|---|---|---|
| GameMode | ✔ | ✗ | ✗ |
| GameState | ✔ | ✔ (replicated) | ✔ |
| PlayerController | ✔ | ✔ (own only) | ✗ |
| PlayerState | ✔ | ✔ | ✔ |
| Pawn/Character | ✔ | ✔ | ✔ (simulated proxy) |
| HUD / widgets | ✗ | ✔ | ✗ |

- Match rules go in GameMode, which is server-only. Use GameState or other replicated actors for state that clients need to see (timers, scores, targets).
- UI reads only replicated state. It never computes rules.

## RPC rules
- **A Server RPC can only be called on an actor the calling client owns:** its PlayerController, Pawn, PlayerState, or components on them. Calling `ServerUse()` on a world actor like a door **is silently dropped.** Route it through a component on the Pawn or Controller (`UInteractionComponent::ServerUse(AActor*)`), and let the server call into the object.
- Mark every Server RPC `UFUNCTION(Server, Reliable, WithValidation)` and implement `_Validate`. Also re-check everything in `_Implementation`: range, ownership, cost, cooldown.
- Use `Reliable` for state-changing intents (use, buy, build) and `Unreliable` for cosmetic, high-frequency events.
- Use `NetMulticast` **only for cosmetic one-shots** (a jingle, confetti). Never for state: late joiners miss multicasts. State goes in replicated properties.
- Client RPCs (`UFUNCTION(Client, Reliable)`) go to the owning client only. Use them for private results.

## Replicated properties
- Mark the property `UPROPERTY(ReplicatedUsing=OnRep_X)`, add `DOREPLIFETIME(AThis, X)` in `GetLifetimeReplicatedProps`, and set `bReplicates = true` in the constructor. Missing any of the three means it doesn't replicate, and there's no error.
- `OnRep_` runs **on clients only.** A listen server must call it manually after changing the value. Write `SetX()` helpers that do both.
- Use conditions to save bandwidth and keep secrets: `DOREPLIFETIME_CONDITION(..., COND_OwnerOnly)` for private data.
- Arrays of structs that change often should be `FFastArraySerializer` with per-item callbacks.
- Large or rare data doesn't belong in replicated properties. Send a Client RPC on demand instead.
- **Late joiners** get properties, not events. For everything that can happen, ask what someone who joins now sees. `OnRep` runs for them with the current value, so it must not play "it just happened" effects: compare with the old value or a server time.
- For an actor **placed in the level**, a client compares with the class's default, not with what the level saved: a value changed in the editor may never be sent. Set it on the host at `BeginPlay`.
- Beyond its net cull distance an actor doesn't exist for that client. In a small game with a few players make important actors always relevant.
- An object a player carries must have one owner of the truth: a replicated holder. Attach, detach, physics on or off all follow from it, on every machine, in one function.

## Randomness and fairness
- Only the server rolls: `FRandomStream` per system, seeded from a per-match seed that's logged.
- **Never send the client future outcomes or the hidden odds.** It's your game's wallhack. Send results only after they're decided. For animation, send an `AnimSeed` the client can use cosmetically.
- If the client animates a result it already knows (a wheel stopping), start the animation when the replicated result arrives, not when the client predicts it.

## Showing a player's own action at once
Waiting 200 ms for the host makes a game feel broken. The pattern, for picking something up:
1. The client checks the same rule the host will and shows the result at once.
2. It asks the host, which decides with a little extra allowance: the client saw the room as it was a moment ago.
3. The replicated answer arrives. Same: nothing visible happens. Different: the client's version is undone.
4. If the answer never changes anything (the host refused and nothing replicates), a reply or a short time limit undoes it.

Predict only what's cheap to undo. Never predict a win, a loss, money or another player.

## Movement, hits and lag
- `CharacterMovement` already predicts walking. State that changes speed (sprint, slow, stunned) must travel inside its saved moves, or the player rubber-bands.
- Other players' characters on a client move only when an update arrives, smoothed. Don't read precise positions from them.
- The client's idea of the server's time (`GetServerWorldTimeSeconds`) is late by about the one-way delay. Give timed actions a tolerance on the host.
- Shared physics objects: let the host simulate and replicate. Unreal's predictive physics replication helps when players push things; test it for the slow player before designing the game around it.
- Server-side hit validation with rewind (lag compensation) is a real feature you have to build or choose. Lyra's default is client-reported hits confirmed by the server. Decide early, and write the decision in `docs/GDD.md`.
- Test everything at 100–200 ms with packet loss, with several packaged copies (`-PktLag=`), PIE's network emulation, or the console commands `NetEmulation.PktLag 150` and `NetEmulation.PktLoss 2`.

## Lyra
Epic's sample shooter: characters, weapons, abilities (GAS), teams, bots, menus. Months saved for a shooter, wasted on anything else. The finished game behind this skill used it on Unreal 5.8; on a newer one, take the Lyra made for that version.

**Starting from Lyra**
1. Owner: Epic's launcher → Fab library → *Lyra Starter Game* → create the project in the game's folder, so its `.uproject` is at the root.
2. `py <skill>/scaffold.py "<Title>" --out <folder> --lyra`: everything but the project file, targets, settings and game mode, which Lyra has.
3. By hand:
   - `.uproject`: add `{ "Name": "<Game>", "Type": "Runtime", "LoadingPhase": "Default" }` to `Modules`, and `OnlineSubsystemSteam`, `SteamSockets`, `PythonScriptPlugin`, `ModelContextProtocol`, `AllToolsets` to `Plugins`.
   - `Source/LyraGame.Target.cs` and `LyraEditor.Target.cs`: `ExtraModuleNames.Add("<Game>")`, and `WindowsPlatform.CompilerVersion` as `game.json` says.
   - Settings: the Steam block in `references/online.md` into `Config/DefaultEngine.ini`; `bRemoteExecution=True` under `[/Script/PythonScriptPlugin.PythonScriptPluginSettings]`; in `Config/DefaultGame.ini` a `ProjectVersion` and your `MapsToCook`. A custom config like Lyra's own `Custom/Steam` can't be packaged with the launcher's engine: Steam goes in the normal settings.
   - `game.json`: `test_map`.
   - `.gitignore`: Lyra's stock `Content/` and plugins' content you don't change. It's gigabytes that every PC can get from Fab, and it may not be published. Write in `CLAUDE.md` how to get it back.
4. For the game's own name on its exe: a `<Game>.Target.cs` whose class derives from `LyraGameTarget`, and `game_target` in `game.json`.

**Working in it**
- Your mode is an **Experience** (`ULyraExperienceDefinition`) in your own Game Feature plugin; abilities, input and interface go in through its actions. Content in `/Game` can't refer to a plugin's.
- With little editor time: a C++ subclass of `ALyraGameMode` adds your components (`InitGameState`, `PostLogin`, `FinishRestartPlayer`), blocks respawns (`ControllerCanRestart`, for bots too), sets teams. Set it as the map's GameMode override from a script. Effects can be made in code (`NewObject<UGameplayEffect>`).
- Copy an existing weapon before writing one. Use its `ULyraCharacterMovementComponent`; don't write movement replication.
- Several Lyra classes aren't exported and fail to link from your module: put `LYRAGAME_API` on the class if none of its members has it.
- Avoid editing Lyra's own files. Every edit you must make gets a line in `docs/LYRA_EDITS.md` (file, what, why), or the next Lyra update loses it.
- New screens: `UCommonActivatableWidget`, pushed to a layer of Lyra's UI manager.

## Screens and input
- A viewport widget outlives a map change unless you remove it, and so does an input mode: whoever takes the mouse gives it back.
- A dead or spectating client still owns a view: say which.
