# Retroban (Sokoban)

- Upstream: https://github.com/607011/Retroban at commit `4769498c5a939304983255149391743d5e8b68db`
- Files copied: index.html, js/, themes/, fonts/, images/, sounds/, puzzles/list.txt, puzzles/xsb-concat/
- License: MIT (LICENSE in each version folder)

## Modification

**Design element: interface contrast.** In the original, the title bar (level-set name, move counter, level number) is drawn at 30 % opacity, and the move counter at 30 % of that, so they are hard to read on the dark background. In the modified version both are fully opaque (bright white). The board, tiles, levels and controls are unchanged.

Changed in: `modified/js/game.js`: two `opacity` values in the component stylesheet (0.3 → 1).

## Hosting change made to both versions

Both `original/` and `modified/` load one extra script at the top of `index.html`. It puts a
per-version and per-session prefix on `localStorage` keys (the session comes from the `?s=` URL parameter: the
AI trial ID or the participant ID). So no two versions, trials or participants share saved games or
best scores on the shared playtest site, even in a browser that keeps its data between sessions. It changes nothing visible.

Compare the two versions with: `diff -r games/retroban/original games/retroban/modified`
