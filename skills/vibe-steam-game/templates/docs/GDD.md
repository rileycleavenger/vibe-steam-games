# <Game name> — one-page GDD

> This page is the single source of truth. If the code disagrees with it, ask which one is right, then update this page.

## Hook
One sentence a Steam visitor would read under the capsule.

## Core loop
"You ___, to ___, so that ___." Name the thing the player does every ~10 seconds.

## Controls
| Action | Keyboard/Mouse | Gamepad |
|---|---|---|
| Move | WASD | Left stick |
| Jump | Space | A / Cross |
| Attack | LMB | X / Square |
| Interact | E | Y / Triangle |
| Pause | Esc | Start |
| Restart | R | Back / Select |

## Systems (build in this order, one at a time)
1. Player controller + camera
2. Core loop mechanic
3. Rules: goal, fail, restart, HUD
4. …
5. …

## Win / lose
- Win: …
- Lose: …
- Restart: works from both, at any moment.

## Content
- Levels/areas: …
- Enemies: …
- Items: …
- Target play time: … (first release: 1–3 h is plenty)

## Art & audio direction
- Style: (e.g. low-poly flat-shaded, 3 colour palette per area)
- Reference images: `docs/refs/*.png`
- Asset sources: (packs, Blender, AI-gen → disclose)
- Mood: (e.g. "warm dusk, never fully dark")

## Tech targets
- 60 fps on mid-range PC at 1080p, 30+ fps on Steam Deck (1280×800)
- Platforms: Windows, Linux (Steam Deck). macOS: no / later.

## Scope cut list (things we will NOT do in v1)
- Multiplayer
- Procedural world
- …

## Steam
- App ID: …
- Achievements: `ACH_…` (name, unlock condition)
- Price: …
- Languages: English (…)
