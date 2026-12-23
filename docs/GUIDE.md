# Chess Coach guide

A short tour of each page. New here? [Install the app](../README.md#install) first.

- [Add your games](#add-your-games)
- [Review a game](#review-a-game)
- [Try other moves](#try-other-moves)
- [Practise](#practise)
- [Play against Stockfish](#play-against-stockfish)
- [Opening, middlegame and endgame](#opening-middlegame-and-endgame)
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

Your coach explains each move: Maestro, the grandmaster, in full, Uncle Grumpy in few and angry words, Nika like a friend. Click the face to choose another one.

The frame shows how bad the move was: **yellow** for an inaccuracy, **orange** for a mistake, **red** for a blunder. Small labels such as Pin, Fork or Threat say what each move does.

- **Jump to a kind of move:** click a number in the summary, such as your blunders, to go to the first one. Click again for the next. The time used leads to the longest think.
- **Parts of the game:** two dashed lines on both charts show where the middlegame and the endgame begin. The first ten moves count as the opening; with six or fewer pieces besides kings and pawns it is an endgame.
- **Time chart:** the bars under the evaluation chart show how long each move took, White above and Black below. Click a bar to go to that move. It appears when the game has clock times.

The arrows under **What happens next** and **How it continues** walk through that line only, and **Back to the game** returns to the move you were looking at. The arrow keys do the same while you are in a line; the buttons under the board always move through the real game.

Drag with the right mouse button to draw arrows; click with it to circle a square. Hold <kbd>Ctrl</kbd> for green, <kbd>Alt</kbd> for blue, or both for yellow. <kbd>Shift</kbd> with the left button draws in yellow too. **Share** copies or saves the PGN, a picture of the board or the position.

**Stockfish's arrows:** the chip button under the board switches them on or off, and 1, 2 or 3 sets how many of the best moves you see. They work in Review and on the analysis board.

## Try other moves

![The analysis board explaining a move and listing the three best ones](images/board.png)

In Review, simply move a piece. If it is not the move from the game, the analysis board opens and Stockfish says what it thinks of it. The **Back** button returns you to the same move of your game.

You can also open **Board** from the menu and paste a FEN or a PGN. Stockfish starts at once, without a move from you, and **Whose move is it?** switches the side to move.

**Edit this position** opens the board editor: drag pieces on and off the board, choose whose move it is, and then analyse the position or play it. It tells you why a position is not possible.

## Practise

![A puzzle from your own game](images/practice.png)

- **Today's practice** is a plan of about 15 minutes: what is due for review, one lesson for the thing that costs you the most, then a few of your own positions and five puzzles on the same idea. Every day brings a new plan.
- **My own mistakes** shows positions from your games. Any move about as good as the best one counts.
- **Lichess puzzles like your mistakes** gives puzzles on the same themes, near your level.
- **Due for review** holds everything you missed. It comes back after 1, 3, 7, 21 and 60 days.
- **Puzzle modes** has Storm, Streak, Racer, Checkmates and timed runs.

Using a hint or the solution counts as not solved.

## Play against Stockfish

![A game against Stockfish](images/play.png)

Pick a level and a side, then click **New game**. You can start from the normal position, an opening, an endgame or your own position. Three options can be switched on or off: a warning before a bad move, the bar that shows who is ahead, and comments on your moves.

**Play from here** in Review starts a game from the position on the board. When the game is over, **Analyse this game** shows the result right there.

### Two players

Choose **Two players** at the top of the Play page to play with a friend at the same screen. Enter your names if you like. The board can turn to the player to move, and the clock, hints and comments work for both sides. The game is kept in History and can be analysed for both players.

## Opening, middlegame and endgame

Most mistakes in Review, Mistakes and Practice have a **Lesson** button. It opens the lesson about that kind of mistake.

![A middlegame lesson about an outpost for the knight](images/lesson.png)

![The opening lessons and courses](images/openings.png)

All three are inside **Practice**. Each has guided lessons: 7 for the opening, 15 for the middlegame and 7 for the endgame. A lesson shows an idea on the board step by step, asks you about it, and comes back after a few days. At the end you can solve Lichess puzzles on the same idea. **My own mistakes here** gives you positions from that part of your own games.

- **Openings:** 15 short courses to begin with, and "All openings" with about 3,800 named lines. The app shows the moves first, then asks you to play them from memory. It also shows where your own games left the lines you chose. Each course says what to aim for after the opening.
- **Middlegame:** first tactics such as double attacks and pins, then attack on the king, open files, outposts, pawn breaks, weak pawns and making a plan.
- **Endgames:** the lessons explain the key positions, and 18 drills go from the two-rook mate to holding a draw with a bishop against a rook. Exact tables judge every move.

"All openings" and the endgame drills need a one-time download in Settings.

## The report card

![The report card](images/report.png)

Filter by game length, side, opponent and period. **Work on this first** names the theme that costs you the most. With 30 or more games the numbers become much more reliable.

## Settings and backup

**Settings** has the language, your coach, dark theme, analysis depth, downloads and the database.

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
