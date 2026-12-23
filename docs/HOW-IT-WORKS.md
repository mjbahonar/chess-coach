# How Chess Coach works

## Explanations

Stockfish gives numbers and moves, not reasons. For each mistake Chess Coach compares two lines: what happens after the move you played, and what would have happened after the best move.

1. `coach/explain.py` plays both lines out and looks for hanging pieces, forks, pins, skewers, discovered attacks, trapped pieces, removed defenders and mates.
2. If no material is lost, `coach/features.py` compares where the lines lead: king safety, development, piece activity, pawn structure and centre.
3. If there is still no clear difference, the move is labelled "Positional" and the better line is shown without a guess.

The labels on ordinary moves (threat, trade, defence and so on) come from the board itself, in `coach/motifs.py`.

## Grades

A move is graded by how much winning chance it gives away.

| Grade | Rule |
|---|---|
| Brilliant `!!` | A sound sacrifice that is clearly better than any other move |
| Great `!` | At least 15 points better than every other move |
| Best | Stockfish's first choice |
| Excellent | Loses less than 2 points |
| Good | Loses less than 5 points |
| Book | Part of a named opening |
| Inaccuracy `?!` | Loses 5 points or more |
| Mistake `?` | Loses 10 points or more |
| Blunder `??` | Loses 15 points or more |

A **miss** is a mistake or blunder that lets the opponent's own slip go unused. Accuracy is the plain average over all moves, so it differs a little from Lichess and chess.com.

## Where things are

| Path | What it holds |
|---|---|
| `app.py` | The local web server, reachable only from your computer |
| `coach/` | Engine, explanations, practice, openings, endgames, report and storage |
| `static/` | The page, in plain HTML, CSS and JavaScript with no build step |
| `tests/` | The tests |
| `data/` | Your database and settings (never part of the repository) |
| `downloads/` | Stockfish, puzzles, openings and endgame tables |

## Good to know

- Stockfish is looked for in `STOCKFISH_PATH`, `downloads/stockfish`, `PATH` and `C:\Program Files\stockfish`.
- If port 8765 is busy, the app opens on another free port. A copy that is still running is replaced by the newer one.
- Downloading the puzzle file and the opening collection needs Python 3.14 or newer, which can unpack them by itself. With older versions, puzzles come from Lichess over the internet, and a few tests for these downloads fail.
