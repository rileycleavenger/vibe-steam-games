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

- Match rules go in GameMode, which is server-only. Use GameState or other replicated actors for state that clients need to see (timers, team banks, bounty targets).
- UI reads only replicated state. It never computes rules.

## RPC rules
- **A Server RPC can only be called on an actor the calling client owns:** its PlayerController, Pawn, PlayerState, or components on them. Calling `ServerSitDown()` on a world actor like a table **is silently dropped.** Route the interaction through a component on the Pawn or Controller (`UTableInteractionComponent::ServerRequestSeat(ATable*)`), and let the server call into the table.
- Mark every Server RPC `UFUNCTION(Server, Reliable, WithValidation)` and implement `_Validate`. Also re-check everything in `_Implementation`: range, seat ownership, balance, cooldown.
- Use `Reliable` for state-changing intents (bet, buy, build) and `Unreliable` for cosmetic, high-frequency events.
- Use `NetMulticast` **only for cosmetic one-shots** (a win jingle, confetti). Never for state: late joiners miss multicasts. State goes in replicated properties.
- Client RPCs (`UFUNCTION(Client, Reliable)`) go to the owning client only. Use them for private results like "your hand".

## Replicated properties
- Mark the property `UPROPERTY(ReplicatedUsing=OnRep_X)`, add `DOREPLIFETIME(AThis, X)` in `GetLifetimeReplicatedProps`, and set `bReplicates = true` in the constructor. Missing any of the three means it doesn't replicate, and there's no error.
- `OnRep_` runs **on clients only.** A listen server must call it manually after changing the value. Write `SetX()` helpers that do both.
- Use conditions to save bandwidth and keep secrets: `DOREPLIFETIME_CONDITION(..., COND_OwnerOnly)` for private data (hole cards, a hidden ladder layout).
- Arrays of structs that change often (ledgers, seats) should be `FFastArraySerializer` with per-item callbacks.
- Large or rare data doesn't belong in replicated properties. Send a Client RPC on demand instead.
- **Late joiners** get properties, not events. For everything that can happen, ask what someone who joins now sees. `OnRep` runs for them with the current value, so it must not play "it just happened" effects: compare with the old value or a server time.
- For an actor **placed in the level**, a client compares with the class's default, not with what the level saved: a value changed in the editor may never be sent. Set it on the host at `BeginPlay`.
- Beyond its net cull distance an actor doesn't exist for that client. In a small game with a few players make important actors always relevant.
- An object a player carries must have one owner of the truth: a replicated holder. Attach, detach, physics on or off all follow from it, on every machine, in one function.

## Randomness and fairness
- Only the server rolls: `FRandomStream` per system, seeded from a per-match seed that's logged.
- **Never send the client future outcomes or the hidden odds.** It's your game's wallhack. Send results only after they're decided. For animation, send an `AnimSeed` the client can use cosmetically.
- If the client animates a result it already knows (a roulette ball landing), start the animation when the replicated result arrives, not when the client predicts it.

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
- With Lyra, use its `ULyraCharacterMovementComponent` and its ability-based firing (GAS). Don't write new movement replication.
- Server-side hit validation with rewind (lag compensation) is a real feature you have to build or choose. Lyra's default is client-reported hits confirmed by the server. Decide early, and write the decision in `docs/LESSONS.md`.
- Test everything at 100–200 ms with packet loss, with several packaged copies (`-PktLag=`), PIE's network emulation, or the console commands `NetEmulation.PktLag 150` and `NetEmulation.PktLoss 2`.

## Lyra specifics
- Lyra is organised around **Experiences** (`ULyraExperienceDefinition`) and **Game Feature plugins**. Add your mode as a new Experience in your Game Feature plugin, and add abilities, input and UI through Game Feature actions instead of editing core Lyra classes.
- Weapons and abilities are **GAS** (Gameplay Ability System): new weapons are new ability sets and equipment definitions. Pattern-match an existing Lyra weapon (the pistol or rifle) before writing new code.
- Lyra uses CommonUI. New screens belong in a UI layer (`UCommonActivatableWidget`) pushed through the Lyra UI manager.
- **No-asset integration** (good when the human has little editor time):
  - A C++ `ALyraGameMode` subclass can add your components (in `InitGameState`, `PostLogin` and `FinishRestartPlayer`), choose spawns, block respawns (`ControllerCanRestart` covers bots too) and rebalance teams (`SetGenericTeamId`). That avoids editing the Experience.
  - Gameplay effects can be built in code (`NewObject<UGameplayEffect>` with instant `Modifiers`).
  - Set the map's World Settings GameMode override from an editor Python script.
- **Calling Lyra from your own module:** several Lyra classes (e.g. `ULyraQuickBarComponent`) aren't exported, so they fail to link. Add `LYRAGAME_API` to them and log the edit.
- **Plain-file data** (CSVs read with std I/O): stage them with `DirectoriesToAlwaysStageAsNonUFS`, because UFS puts them in the pak.
- **Before any UI exists**, add `FAutoConsoleCommandWithWorldAndArgs` test commands that call the same Server RPCs the UI will call, plus a `UDebugDrawService` text overlay. That makes the whole loop playable in PIE on day one.

## Screens and input
- A viewport widget outlives a map change unless you remove it, and so does an input mode: whoever takes the mouse gives it back.
- A dead or spectating client still owns a view: say which.

## Testing patterns
`references/testing.md` has the whole method. In short: rules in plain C++, several real clients from a script, one of them slow.
- Plain-C++ logic gets `IMPLEMENT_SIMPLE_AUTOMATION_TEST` with names like `<Game>.Economy.Bank.NoNegative`. Copy the test flags from an existing test in your engine version, because flag names have changed across 5.x releases.
- Statistical tests: simulate N = 1,000,000 rounds per game and tier, and assert the measured return is within a tolerance of the data table.
- Network tests: PIE with 2–4 clients plus a written checklist. Later, add Gauntlet or functional tests for the core loop.
- Soak: run a dedicated server with bots for a full match length. Fail on any `Ensure`, `Error` or desync log line, and on memory growth.
