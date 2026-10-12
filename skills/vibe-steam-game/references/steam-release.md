# Steam: integration and release

Facts in this file were checked in October 2026. Valve changes details often, so re-check the linked Steamworks pages before every deadline.

## Timeline (work backwards from launch day L)
| When | Task |
|---|---|
| As soon as the core loop is fun (phase 2) | Join Steamworks (identity, tax and bank info), then pay the **$100 Steam Direct fee**. It's recouped after $1,000 revenue. **A 30-day wait** starts at payment. |
| L − 3 to 6 months ideally | Store page with a capsule, ≥ 5 screenshots and a short trailer. Submit it for review ≥ 7 business days before you want it live (reviews take 3–5 business days). Publish it as **Coming Soon** to collect wishlists. |
| Optional | Run a free demo and enter **Steam Next Fest**, the biggest free wishlist boost. Check partner.steamgames.com for the next fest's registration deadline. |
| L − 4 weeks | Upload a release-candidate build and submit it for build review. The store page must be approved first. |
| ≥ L − 2 weeks | The Coming Soon page must have been live for **at least 2 weeks**. Once inside 14 days, the date is locked unless you contact Valve. |
| L | Click Release. Post a launch announcement through Steamworks events. |

## Store assets (current sizes; verify on the Steamworks "Graphical Assets" page)
- Header capsule 920×430, small capsule 462×174, main capsule 1232×706, vertical capsule 748×896
- Library capsule 600×900, library hero 3840×1240, library logo 1280×720 (transparent PNG)
- Page background 1438×810 (optional)
- Screenshots: ≥ 5, 1920×1080, actual gameplay. Use `Capture` to grab them at 1920×1080 and keep the HUD readable.
- Trailer: 30–90 s, with gameplay in the first 5 seconds.
- **AI disclosure (Content Survey):** declare any AI-generated art, audio, text or marketing material that ships, and any live AI generation. Using Claude Code to write code is a dev tool and is exempt. Copy the "AI-generated content" list from `docs/CREDITS.md`.

## GodotSteam integration
1. Install **GodotSteam GDExtension** for your Godot minor version into `addons/godotsteam/` (from the Godot Asset Library or Asset Store, or from godotsteam.com). Use the matching export templates from Godot. A custom engine build isn't needed.
2. During development, put a `steam_appid.txt` file at the project root containing your App ID. Use `480` (Spacewar) before you have one. **Don't ship this file**: exclude it in the export preset.
3. Use the `SteamService` autoload (`templates/scripts/steam_service.gd`). It reaches GodotSteam through `Engine.get_singleton("Steam")`, so the project parses, tests and runs without the addon or without the Steam client. Check the `steamInitEx` signature against the docs for the installed GodotSteam version (godotsteam.com → Functions → Main), because its arguments have changed between releases.
4. **Achievements:** create them in Steamworks (App Admin → Stats & Achievements) and **publish** the changes. Then `setAchievement("ACH_ID")` + `storeStats()`. To test, use a Steam account that owns the app, with Steam running. `resetAllStats(true)` resets everything during development.
5. **Steam Cloud:** use **Auto-Cloud** (App Admin → Cloud) without writing any code. Set the root to the OS user-data path of your custom user dir:
   - Windows: `WinAppDataRoaming` + `<custom_user_dir_name>/`
   - Linux: `LinuxXdgDataHome` + `<custom_user_dir_name>/`
   - Pattern `*.json` (or your save extension), recursive. Set a byte quota and file count.
   Turn on `application/config/use_custom_user_dir` so the path doesn't include "Godot/app_userdata".
6. **Overlay:** connect `overlay_toggled` → pause the game. The overlay needs the game to render through Vulkan/D3D12/OpenGL in a normal window. Test it in an exported build launched from Steam, not from the editor.
7. **Rich presence and input glyphs** are optional, but Deck reviewers like correct glyphs. Use Steam Input glyph APIs or ship both Xbox and PlayStation glyph sets, switching on the last device used.

## Steam Deck readiness (build in from day one)
- Full controller support, including menus, rebinding and text entry. For text fields, call `showGamepadTextInput` or `showFloatingGamepadTextInput` on Deck.
- Default resolution 1280×800 (16:10) support with no letterboxing problems. Check `Capture` at `--resolution 1280x800`.
- Text readable at 1280×800. Aim for UI text ≥ 12 px at that resolution, offer a UI scale setting, and keep the HUD out of the corners.
- No launcher, no external browser for login, and the game must not require a keyboard.
- A Linux export runs natively. Also test the Windows build through Proton when possible.
- 30+ fps in the busiest scene at 1280×800 is the target. Offer a "Deck" preset (lower shadows, FSR 1/2 scaling via `scaling_3d_mode`).

## Exports
- Create `export_presets.cfg` in the editor once (Windows Desktop, Linux) and commit it. **Don't commit any credentials**: export credentials go in `.godot/export_credentials.cfg`, which is ignored.
- Embed the PCK (`binary_format/embed_pck=true`) for a single-file build, or ship `.pck` next to the binary. Either way works on Steam.
- Exclude `tests/*`, `addons/gut/*`, `shots/*`, `steam_appid.txt` and `docs/*` with the preset's exclude filter.
- CLI export: `godot --headless --export-release "Windows Desktop" build/windows/Game.exe` and `godot --headless --export-release "Linux" build/linux/Game.x86_64`.
- GodotSteam's `.gdextension` file makes the export copy `steam_api64.dll` / `libsteam_api.so`. After exporting, verify they're next to the binary (`ls build/*/`).
- macOS needs signing and notarization (Apple Developer account). Skip it for v1 unless the GDD requires it, and say so on the store page.
- Windows code signing is optional for Steam, but it reduces SmartScreen prompts for builds outside Steam.

## SteamPipe upload
1. In Steamworks, create depots: one per OS (e.g. `<appid>+1` Windows, `<appid>+2` Linux). Set each depot's OS in "Installation → Depots", then set the launch options per OS (`Game.exe`, `Game.x86_64`).
2. Fill in `steam/app_build.vdf` and the `steam/depot_build_*.vdf` files from `templates/steam/`.
3. Use a dedicated build account with only "Edit App Metadata" and "Publish App Changes" rights, and Steam Guard enabled.
4. Upload: `steamcmd +login <builder> +run_app_build "$(pwd)/steam/app_build.vdf" +quit`. The build lands on the **beta** branch only if `setlive` names it. Set it live on the default branch from the Steamworks web UI, never automatically.
5. CI option: `templates/.github/workflows/release.yml` exports on tag push and uploads with `game-ci/steam-deploy`. Secrets come from GitHub Actions secrets (`STEAM_USERNAME`, `STEAM_CONFIG_VDF`). Ask the user to add these themselves and never echo them.

## Pre-release checklist
- [ ] Full playthrough on an exported build (not the editor): start → win, start → lose, restart from both, quit from the pause menu.
- [ ] A save made in the previous build version still loads.
- [ ] Settings persist: volume, fullscreen, keybinds, UI scale.
- [ ] Every achievement unlocks once in a real Steam session, and none unlock in the wrong place.
- [ ] Cloud: save on machine A, load on machine B (or delete the local save and relaunch).
- [ ] Controller-only playthrough at 1280×800.
- [ ] The overlay opens (Shift+Tab) and pauses the game.
- [ ] Alt-tab, minimize and display change don't crash the game. Exiting from Steam stops it cleanly.
- [ ] Output log is clean after a full run (`--verbose` build or `user://logs/godot.log`).
- [ ] Credits list Godot (MIT notice), GodotSteam (MIT), every asset licence and the AI-generated content list.
- [ ] Store page: price, tags, languages that are actually supported, the AI disclosure, system requirements measured on real hardware.
