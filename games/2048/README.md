# 2048 (Hanazar Games)

- Upstream: https://github.com/Hanazar-Games/2048-Original at commit `d5623620faa81a7f11dc92fa1dca235a64e96063`
- Files copied: everything except tests/ and dev files
- License: MIT (LICENSE.txt in each version folder)

## Modification

**Design element: game instructions.** The one-sentence "How to play" under the board is replaced, in the same place, by a clearer explanation (goal, move, merge, new tile, game over) and a worked example row (2 2 4 _ → press ← → 4 4 _ _). The game itself is unchanged.

Changed in: `modified/index.html`: the `game-explanation` block and its inline styles.

## Hosting change made to both versions

Both `original/` and `modified/` load one extra script at the top of `index.html`. It puts a
per-version and per-session prefix on `localStorage` keys (the session comes from the `?s=` URL parameter: the
AI trial ID or the participant ID). So no two versions, trials or participants share saved games or
best scores on the shared playtest site, even in a browser that keeps its data between sessions. It changes nothing visible.

Compare the two versions with: `diff -r games/2048/original games/2048/modified`
