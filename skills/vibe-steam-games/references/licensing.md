# Licences and what the game owes

Checked in late 2026; read the current texts before release. This is a developer's checklist, not legal advice.

## Unreal Engine
- 5% royalty on lifetime gross revenue above $1,000,000 for each product, counted before Steam's share. Nothing below that.
- The owner files Epic's release form (Developer Portal) before the first sale, and after it a report or "skip" each quarter.
- The credits must carry Epic's notice: "*[Game]* uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal® Engine, Copyright 1998 – *[year]*, Epic Games, Inc. All rights reserved." The Unreal **logo** needs its own, separate agreement: leave it out.
- Players need terms that disclaim warranties on Epic's behalf: Steam's subscriber agreement plus a short EULA on the store page.
- **The licences of the software inside the engine ship with the game.** `RunUAT ListThirdPartySoftware "-Target=<Game> Win64 Shipping" -Project=<file>` lists the records that apply. Copy `Engine/Source/ThirdParty/Licenses` into the package, and the licence files the records name elsewhere: texts only, never code. A few are missing from the engine (AMD's AGS, MIT): get the text from its makers.
- No engine code, Lyra or MetaHuman may train a generative AI: model training stays off in the AI tools used on the project.
- Engine code and Fab assets can't be published: private repository.

## Assets
| Licence | In a paid game? | Needs |
|---|---|---|
| CC0, public domain | yes | nothing (credit anyway) |
| CC BY | yes | the credit it asks for, the licence's name and link, "changed" if you did. No DRM over the files that would stop people using that right |
| MIT, BSD, Apache 2.0, zlib | yes | their text in the package |
| OFL (fonts) | yes | the licence text; don't sell the font alone |
| Fab | yes | not as standalone files, not in a public repository |
| CC BY-NC, "personal use" | **no** | |
| CC BY-SA, GPL, LGPL in one binary | **no** | they'd reach the rest of the game |
| "royalty free" with no text | **no** | ask, or find another |
| Maps from OpenStreetMap | yes | "© OpenStreetMap contributors" where players see it |

Save the licence page with the date: pages change. Some AI model licences exclude countries (Hunyuan3D's excludes the EU, UK and South Korea), so what they make can't be sold there.

Every asset gets its row in `docs/CREDITS.md` before it's committed. Compare it with the credits in the game before each release.

## Names
Before falling in love with a title: search Steam, a web search, and the trademark registers (USPTO, EUIPO, WIPO's Global Brand Database) in the games classes. The same for invented brands inside the game. No real brands, no real people, no names of other games in tags or descriptions.

## Steam's DRM
Its wrapper and encrypted packages add little, and clash with CC BY assets. Leave both off.
