# Assets

## A style first
Collect a few pictures of what the game should look like, let the owner choose one, save it as `docs/art/style_reference.*`, and write what makes it work: palette, light, detail, texture size, font, what it must never look like. Compare every model and room with it. A consistent simple style beats a mix of good assets.

The reference is for looking at. If it was made by an AI or found online, it never ships.

## Where things come from
| | Good free sources | Careful |
|---|---|---|
| Models, textures | Fab (its free section and licence), Kenney, Quaternius, Poly Haven, ambientCG | Sketchfab: read each model's licence; its "Free Standard" one forbids some uses |
| Sound | Freesound (**CC0 only** filter), Sonniss GDC bundles, Kenney | |
| Music | CC0 or CC BY composers | well-known free tracks are in YouTube's Content ID, so streamers get claims |
| Fonts | Google Fonts (OFL, Apache) | their licence text ships with the game |
| Made by scripts | Blender with no window, below | good for hard shapes: furniture, tools, buildings |

Before committing anything: its licence allows a paid, closed game (`references/licensing.md`), and it has its row in `docs/CREDITS.md`. Check brand names and logos on props, and search the names you invent.

## Models from scripts
```
blender -b --factory-startup --python-exit-code 1 -P tools/blender/build_models.py -- SM_Crate
py tools/game.py python tools/unreal/import_models.py SM_Crate
```
A model is a function in `tools/blender/models.py`; helpers are in `common.py`. Each build exports a `.glb` and renders three views. **Look at the pictures**, against a photo of the real thing and the style reference. Then look again in the game, next to a player. Take **one** model all the way into the game before making ten.

- 1 Blender unit is 1 metre, 100 in Unreal. Pivot where it stands or is held. Blender's -Y is Unreal's +Y.
- Real sizes, from a real thing's measurements. Wrong proportions are what makes a prop look cheap.
- Bevel every edge a little: a hard one catches no light and looks fake.
- Parts that meet must overlap or touch: gaps, floating parts and two faces in one plane (flicker) are the usual faults. View it from below and behind.
- One UV map with the same name on every part, or joining loses one. glTF wants one image node per material input. Textures in powers of two. At most 4 bone weights per vertex.
- Never two headless Blenders building at once: they break each other's files.
- What moves separately in the game is a separate mesh with its own pivot.
- Creatures, cloth and faces from scripts look like toys. People: MetaHuman (free in Unreal; its terms are Epic's), dressed with garments made in Blender. A long job: decide early whether the game needs it.

## In Unreal
- Check size, pivot, collision and materials after an import. A re-import keeps old material instances (the import script deletes them first), and can turn Nanite back on.
- **Nanite** drops thin geometry, and collision may use its simplified fallback: leave it off for thin things and for floors and stairs people walk on.
- Collision: simple shapes. One convex hull over a table fills the space under it.
- A moving object shouldn't affect navigation (`SetCanEverAffectNavigation(false)`), or the nav mesh is rebuilt all the time.
- Emissive colour far above 1 turns white. Glass is one-sided unless told otherwise.
- Lights without shadows shine through walls. Every light needs an attenuation radius and a max draw distance: many small lights are what fills the render thread.
- Small textures with text: never stream, or they're blurry when it matters. Read every sign from the side players see.
- **Only what's referenced is cooked.** An asset loaded by name from C++ (a name put together with `Printf` above all) works in the editor and is missing from the package. Reference it from something cooked, or add its folder to *Additional Asset Directories to Cook*.
- Ship a PSO cache (or rely on precaching and test it) so effects don't stutter the first time.
- Compare pictures from the same fixed cameras before and after an art change.

## Editor Python
- Run scripts with no editor open: `py tools/game.py python <file>`. Raise on every fault, and look at the result, not only the exit code.
- A committed asset is read-only until `git lfs lock`: the save **fails silently**. Check what `save_loaded_asset` returns.
- Struct arrays come back as copies: change the copy, then set the property again.
- `unreal.Rotator(roll, pitch, yaw)`: not the order the editor shows. Name the arguments.
- Save with `save_loaded_asset(asset, False)`; the default skips assets it thinks are unchanged.
- Never import or save while Play is running. Never call `execute_console_command` with no world.
- `new_level` refuses to replace a map: delete the file first.
- After a forced close the editor opens with a restore question that blocks scripts: move `Saved/Autosaves/PackageRestoreData.json` away, if the owner agrees to lose those autosaves.
