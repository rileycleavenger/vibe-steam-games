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
| Made by scripts | Blender with no window (`blender --background --python`) | good for hard shapes: furniture, tools, buildings. Creatures and cloth from scripts look like toys |

Before committing anything: its licence allows a paid, closed game (`references/licensing.md`), and it has its row in `docs/CREDITS.md`. Check brand names and logos on props, and search the names you invent.

## Models from scripts
One script per model, on a few shared helpers (box, cylinder, extruded outline, material, join, export, preview). Each run exports a `.glb` and renders a picture. **Look at the picture.** Then look again in the game, next to a player.

- 1 Blender unit is 1 metre, which becomes 100 in Unreal. Pivot where it stands or is held.
- Bevel edges slightly: a hard edge catches no light and looks fake.
- One UV map with the same name on every part, or joining loses one.
- glTF export wants one image node per material input. Textures in powers of two.
- At most 4 bone weights per vertex.

## In Unreal
- Import with a script or by hand, then check size, pivot, collision and materials. A re-import keeps old material instances, and can turn Nanite back on.
- **Nanite** drops thin geometry, and collision may use its simplified fallback: leave it off for thin things and for floors and stairs people walk on.
- Collision: simple shapes. One convex hull over a table fills the space under it.
- A moving object shouldn't affect navigation (`SetCanEverAffectNavigation(false)`), or the nav mesh is rebuilt all the time.
- Emissive colour far above 1 turns white. Glass is one-sided unless told otherwise.
- Lights without shadows shine through walls. Every light needs an attenuation radius and a max draw distance: many small lights are what fills the render thread.
- Small textures with text: never stream, or they're blurry when it matters. Read every sign from the side players see.
- **Only what's referenced is cooked.** An asset loaded by name from C++ works in the editor and is missing from the package. Reference it from something cooked, or add its folder to *Additional Asset Directories to Cook*.
- Ship a PSO cache (or rely on precaching and test it) so effects don't stutter the first time.
- Compare pictures from the same fixed cameras before and after an art change.

## Editor Python
- Run scripts with no editor open: `UnrealEditor-Cmd <project> -run=pythonscript -script=<file>`. Read its log: the command's exit code and standard output leave things out.
- Struct arrays come back as copies: change the copy, then set the property again.
- `unreal.Rotator(roll, pitch, yaw)`: not the order the editor shows. Name the arguments.
- Save with `save_loaded_asset(asset, False)`; the default skips assets it thinks are unchanged.
- Never import or save while Play is running. Never call `execute_console_command` with no world.
- `new_level` refuses to replace a map: delete the file first.
- After a forced close the editor opens with a restore question that blocks scripts: move `Saved/Autosaves/PackageRestoreData.json` away, if the owner agrees to lose those autosaves.
