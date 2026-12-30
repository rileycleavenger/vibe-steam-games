# Release checklist

Every line, on the exact build that ships. A line that fails stops the release.

**The build**
- [ ] `docs/BUGS.md` has no open [A], and every [B] has been looked at
- [ ] a new, higher version, with its entry in `docs/PATCH_NOTES.md`
- [ ] `py tools/suite.py release` passes on that commit
- [ ] a two-hour run with no crash and no growing memory
- [ ] performance within 10% of the last release, on the slowest PC it promises to run on

**From Steam, on a PC that never had Unreal**
- [ ] installs, starts, and the Visual C++ runtime installs by itself
- [ ] a whole game with real people on different networks: invites, joining from the friends list, someone leaving and coming back
- [ ] the overlay; starting with Steam offline says something sensible
- [ ] alt-tab, window and full screen, 1080p, 4K, Windows scaling at 150%
- [ ] a controller, and a second kind of controller
- [ ] settings and progress still there after an update
- [ ] sound: the right device, volumes, nothing too loud
- [ ] the credits and licence texts, in the game
- [ ] a crash made on purpose arrives in Sentry readable; a bug report arrives on the board

**The page**
- [ ] screenshots, features, languages, players and system needs are true of this build
- [ ] the content survey still fits, the AI question included
- [ ] the live build's id is written down, to go back to

**The owner:** sets it live, presses Release, plays it from the public page.
