<p align="center"><img src="static/logo.svg" width="84" alt="Chess Coach logo"></p>

<h1 align="center">Chess Coach</h1>

<p align="center">
  <b>Free, offline chess game analysis that tells you <i>why</i> a move was a mistake.</b><br>
  Stockfish finds the mistake. Chess Coach explains it in plain words, then turns it into practice.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="docs/GUIDE.md">Guide with pictures</a> ·
  <a href="docs/HOW-IT-WORKS.md">How it works</a> ·
  <a href="README.fa.md">فارسی</a>
</p>

![Chess Coach reviewing a game: the board, the mistake in a red frame, the reason and the better move](docs/images/review.png)

An engine tells you that a move lost 3 points. It does not tell you that you left a knight undefended.
Chess Coach adds the missing sentence, shows how your opponent could punish the move, and gives you the better one.
It runs in your browser on your own computer, with no account and no subscription.

## What you can do

- **Review your games.** Import from Lichess or chess.com by username, or paste a PGN or a game link. Games of other players work too. Every move is graded from brilliant to blunder, and every mistake comes with a reason and a better line.
- **Follow today's practice.** One button with about 15 minutes of reviews, a lesson for your weak spot and puzzles on the same idea.
- **Practise your own mistakes.** The position comes back and you find the better move. What you miss returns after 1, 3, 7, 21 and 60 days.
- **Solve Lichess puzzles** on the themes you get wrong, or play Storm, Racer, Streak and other puzzle modes.
- **Play against Stockfish** at eight levels, with a clock, hints, a warning before a bad move, and comments on your moves.
- **Play with a friend** at the same screen, with names, a clock and hints for both.
- **Set up any position** in the board editor, then analyse it or play it.
- **Try any move** on a free analysis board and see at once what is wrong with it.
- **Learn all three parts of the game.** A cheerful school teacher takes you through 45 guided lessons for the opening, middlegame and endgame, with about 3,800 named opening lines as White or Black, and 18 endgame drills checked by exact tables.
- **Set traps and see them coming.** 23 opening traps for White and Black, from the Scholar's Mate to the Noah's Ark Trap. You learn to spring each one, then to avoid it from the other side; walk into it and the board shows how it ends.
- **See what kind of game it was.** The review names the opening, the kind of middlegame and endgame, and the traps and ideas that came up, each with its lesson.
- **Look it up in your own games.** Lessons, openings and traps can show how often they came up in your games and how those games went.
- **Keep what you learned.** Every lesson, line, trap and endgame comes back in Practice after 1, 3, 7, 21 and 60 days.
- **See the whole picture.** The report card shows accuracy, results, rating, openings and thinking time, and names the one thing to work on first.

| Report card | Practice |
|---|---|
| ![Report card with accuracy, points, rating and recent games](docs/images/report.png) | ![A puzzle made from a mistake in your own game](docs/images/practice.png) |
| **Play Stockfish** | **Analysis board** |
| ![A game against Stockfish with an evaluation bar and a chart](docs/images/play.png) | ![Trying a different move, with an explanation and the three best moves](docs/images/board.png) |

### Pick your coach

| <img src="static/coaches/exact.svg" width="96" alt="Maestro"> | <img src="static/coaches/easy.svg" width="96" alt="Uncle Grumpy"> | <img src="static/coaches/teen.svg" width="96" alt="Nika"> |
|:---:|:---:|:---:|
| **Maestro** | **Uncle Grumpy** | **Nika** |
| A grandmaster: complete and precise, in chess terms | Short and simple, and out of patience | Friendly and chatty |
| "A serious error. The reason is concrete." | "Were you asleep at the board?" | "Okay, that one hurt. Let's fix it together." |

The facts are the same with all three. Only the way of saying them changes.

The app can be light, dark or follow your system. There are four themes (one looks like macOS), four boards and three sets of pieces. The whole app is available in English and Persian (right to left).

## Install

You need Windows and [Python](https://www.python.org/downloads/). Version 3.11 or newer works. If you do not have Python, `start.bat` offers to install it for you.

1. [Download the ZIP](https://github.com/mjbahonar/chess-coach/releases/latest/download/chess-coach.zip) and unpack it, or clone the repository:
   ```
   git clone https://github.com/mjbahonar/chess-coach.git
   ```
2. Double-click `start.bat`. The first start gets the Python packages, then your browser opens with a **set-up window**. It downloads Stockfish, the puzzles, the openings and the endgame tables (about 500 MB together), or uses the ones you already have when you give their address. There you can also put the Chess Coach icon in the Start menu and on the desktop.

After the first start there is also a **Chess Coach** shortcut with an icon in the folder. The icons for the Start menu and the desktop are in the set-up window and in **Settings**, under **Chess Coach icon**. For the taskbar, right-click it in the Start menu and choose **Pin to taskbar**.

To stop the app, close the black window (it may be minimised in the taskbar). To update, get the new files and run `start.bat` again. Your games stay in the `data` folder.

<details>
<summary>macOS and Linux</summary>

The app is plain Python and should run there too, but it has only been tested on Windows. Install Stockfish with your package manager, then:

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```
</details>

## First steps

1. In **Settings**, enter your Lichess or chess.com username.
2. On the **Games** page, click **Sync now**. The games are fetched and analysed.
3. Open a game and click **Next mistake** to go from one mistake to the next.
4. Click **Practise this mistake**, or open **Practice** to work through all of them.

The [guide](docs/GUIDE.md) shows each page with pictures.

## Questions

**Does it work offline?**
Yes. Analysis, practice with your own mistakes and games against Stockfish need no internet. Fetching games does. Puzzles, the opening collection and the endgame tables can be downloaded once in Settings.

**Is my data private?**
Your games, notes and settings are stored in one file on your computer, `data/chess.db`. The app sends a username or a game id to Lichess or chess.com only when you fetch games, and a position only when you open it there.

**Do I need a Lichess or chess.com account?**
No. You can paste any PGN, or play against Stockfish in the app. If you have an account, the username is enough; the app never asks for a password.

**Can I trust the explanations?**
Tactical reasons such as hanging pieces, forks, pins and missed mates come from playing out Stockfish's lines and are usually right. Positional reasons are a good hint, but not always the only cause. When the app finds no clear reason, it says so and shows the better line. No language model is involved.

**Why do the grades differ from chess.com?**
The rules are this project's own. They are listed in [How it works](docs/HOW-IT-WORKS.md#grades).

## Contributing

Bug reports are welcome. If an explanation is wrong, open an issue with the PGN and the move number, so the rule behind it can be fixed. To run the tests:

```
.venv\Scripts\python -m unittest discover tests
```

## Licence

The code is under the [GPL-3.0](LICENSE). Some parts have their own terms:

- **Pieces:** Classic by Colin M.L. Burnett (GPL). Modern was drawn for this program (GPL-3.0). Staunty, the usual set, by sadsnake1, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). They may **not** be used commercially.
- **Persian font:** [Vazirmatn](https://github.com/rastikerdar/vazirmatn), SIL Open Font License 1.1.
- **Not in this repository, installed or downloaded separately:** [python-chess](https://github.com/niklasf/python-chess) and [Stockfish](https://stockfishchess.org/) (GPL-3.0), [Lichess puzzles and games](https://database.lichess.org/) and [opening names](https://github.com/lichess-org/chess-openings) (CC0), and Syzygy endgame tables by Ronald de Man.

Chess Coach is an independent project and is not affiliated with Lichess, chess.com or Stockfish.
