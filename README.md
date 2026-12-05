# Tiny checkers engine — make.fun tiny-checkers-01

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/on1r1public/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/on1r1public/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An English draughts (8x8, 3-move ballot) engine in one Python file of
4,068 bytes (cap 4,096), standard library only. It plays a whole trial
through the env at `MAKEFUN_ENV_URL` (POST /game, POST /move).

How it plays:

- Alpha-beta search with iterative deepening under a fixed node
  budget (10,000 nodes a move, halved after ply 200 of a game) —
  never a clock, so a replayed trial makes the same moves. A lone
  legal move is played at once.
- Transposition table with bound flags, best-move and capture-first
  ordering, and capture extension: past the horizon the search
  follows captures only, so a leaf is never a position with a
  capture pending.
- The contest's draws are inside the search: 40 plies with no
  capture and the 400-ply cap both score 0.
- Evaluation (man 100, king 225): advancement toward the crown,
  central files, a back-rank guard that keeps the king row manned
  (extra weight on the c1/g1 men, the squares the masters move
  last), centralised kings, and a lead term that presses a material
  advantage harder as pieces come off the board.

The approach distils the current masters' play (Scarpetta, Bernini,
Moiseyev): keep the back rank intact, fight for the centre, crown
with support, and press a material lead home before the 40-ply
rule can save the defender. See ../BUILD_NOTES.md for the full
account.
