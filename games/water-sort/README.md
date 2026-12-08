# Water Sort

- Upstream: https://github.com/mashukui/web-games at commit `b718ed3c2b92aea243023a7cd07668481584027f`
- Files copied: water-sort/index.html (+ shared i18n.js)
- License: MIT (LICENSE in games/water-sort/)

## Modification

**Design element: visual feedback for the selected tube.** In the original, a tapped tube rises 10 px and its border turns light grey, which is easy to miss. In the modified version the selected tube rises 16 px, grows 6 %, gets a yellow border and a yellow glow. Everything else (levels, rules, sounds, layout) is unchanged.

Changed in: `modified/index.html`: the `.tube.sel` CSS rule (plus `box-shadow` in the `.tube` transition).

## Hosting change made to both versions

Both `original/` and `modified/` load one extra script at the top of `index.html`. It puts a
per-version and per-session prefix on `localStorage` keys (the session comes from the `?s=` URL parameter: the
AI trial ID or the participant ID). So no two versions, trials or participants share saved games or
best scores on the shared playtest site, even in a browser that keeps its data between sessions. It changes nothing visible.

Compare the two versions with: `diff -r games/water-sort/original games/water-sort/modified`
