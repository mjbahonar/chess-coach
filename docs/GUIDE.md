# Chess Coach guide

A short tour of each page. New here? [Install the app](../README.md#install) first.

- [Add your games](#add-your-games)
- [Review a game](#review-a-game)
- [Try other moves](#try-other-moves)
- [Practise](#practise)
- [Play against Stockfish](#play-against-stockfish)
- [Openings and endgames](#openings-and-endgames)
- [The report card](#the-report-card)
- [Settings and backup](#settings-and-backup)
- [Keyboard shortcuts](#keyboard-shortcuts)

The people and games in the pictures are made up.

## Add your games

![The Games page with small boards for each game](images/games.png)

**From Lichess or chess.com:** enter your username in **Settings**. Then choose how many games you want on the **Games** page and click **Sync now**. Games you already have are skipped.

**From a PGN:** paste it on the Games page, or drop in a `.pgn` file. One file can hold several games. A link to a single Lichess game works too.

Analysis starts by itself. You can stop it at any time and continue later.

## Review a game

![A blunder in a red frame with its reason, the punishment and the better move](images/review.png)

1. Click **Next mistake** to jump through your mistakes. The arrow keys also work.
2. Read the reason, what it cost you, and the better move.
3. Click any move in a suggested line to see it on the board.
4. Add a note, or click **Practise this mistake**.

The frame shows how bad the move was: **yellow** for an inaccuracy, **orange** for a mistake, **red** for a blunder. Small labels such as Pin, Fork or Threat say what each move does.

Drag with the right mouse button to draw arrows. **Share** copies or saves the PGN, a picture of the board or the position.

## Try other moves

![The analysis board explaining a move and listing the three best ones](images/board.png)

In Review, simply move a piece. If it is not the move from the game, the analysis board opens and Stockfish says what it thinks of it. The **Back** button returns you to the same move of your game.

You can also open **Board** from the menu and paste a FEN or a PGN.

## Practise

![A puzzle from your own game](images/practice.png)

- **My own mistakes** shows positions from your games. Any move about as good as the best one counts.
- **Lichess puzzles like your mistakes** gives puzzles on the same themes, near your level.
- **Due for review** holds everything you missed. It comes back after 1, 3, 7, 21 and 60 days.
- **Puzzle modes** has Storm, Streak, Racer, Checkmates and timed runs.

Using a hint or the solution counts as not solved.

## Play against Stockfish

![A game against Stockfish](images/play.png)

Pick a level and a side, then click **New game**. You can start from the normal position, an opening, an endgame or your own position. Three options can be switched on or off: a warning before a bad move, the bar that shows who is ahead, and comments on your moves.

**Play from here** in Review starts a game from the position on the board. When the game is over, **Analyse this game** shows the result right there.

## Openings and endgames

![The opening courses](images/openings.png)

Both are inside **Practice**.

- **Openings:** 15 short courses to begin with, and "All openings" with about 3,800 named lines. The app shows the moves first, then asks you to play them from memory. It also shows where your own games left the lines you chose.
- **Endgames:** 13 lessons, from the two-rook mate to rook and pawn. Exact tables judge every move.

"All openings" and the endgame drills need a one-time download in Settings.

## The report card

![The report card](images/report.png)

Filter by game length, side, opponent and period. **Work on this first** names the theme that costs you the most. With 30 or more games the numbers become much more reliable.

## Settings and backup

**Settings** has the language, dark theme, analysis depth, downloads and the database.

Everything you do is stored in `data/chess.db`. Copy that file to back it up. You can also create or open another database in Settings.

## Keyboard shortcuts

| Key | What it does |
|---|---|
| <kbd>?</kbd> | Show all shortcuts |
| <kbd>1</kbd> – <kbd>9</kbd> | Open a page of the menu |
| <kbd>Alt</kbd> + <kbd>←</kbd> | Back to where you were |
| <kbd>←</kbd> <kbd>→</kbd> | One move back or forward |
| <kbd>↑</kbd> <kbd>↓</kbd> | Previous or next mistake |
| <kbd>Space</kbd> | Play through the game |
| <kbd>F</kbd> | Flip the board |
| <kbd>H</kbd> <kbd>S</kbd> <kbd>N</kbd> | Hint, solution, next puzzle |
