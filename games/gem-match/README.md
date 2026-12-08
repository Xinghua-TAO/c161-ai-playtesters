# Gem Match

- Upstream: https://github.com/gamelabz/html5-game-match-3 at commit `54013e77223fa7a2f426a1c08253382899630f0d`
- Files copied: index.html, game.js, style.css, assets/
- License: MIT (LICENSE in each version folder)

## Modification

**Design element: reward mechanism / move budget.** The player gets **30 moves instead of 20** per board. Board size, scoring and visuals are unchanged.

Changed in: `modified/game.js`: `moves = 30` and the initial `movesEl.textContent`; `modified/index.html`: the initial MOVES display.

## Hosting change made to both versions

Both `original/` and `modified/` load one extra script at the top of `index.html`. It puts a
per-version and per-session prefix on `localStorage` keys (the session comes from the `?s=` URL parameter: the
AI trial ID or the participant ID). So no two versions, trials or participants share saved games or
best scores on the shared playtest site, even in a browser that keeps its data between sessions. It changes nothing visible.

Compare the two versions with: `diff -r games/gem-match/original games/gem-match/modified`
