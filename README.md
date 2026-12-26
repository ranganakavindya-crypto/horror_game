# The Sixth Guest

A first-person horror detective game for phones and PC. Five rooms, five logic cases, one ghost. Puzzles change every time you play.

It is plain HTML, CSS and JavaScript. There is nothing to install or build.

## Publish on GitHub Pages

1. Create a new **public** repository on GitHub, for example `the-sixth-guest`.
2. Choose **Add file > Upload files** and drag in everything from this folder, including the `a` folder. `index.html` must be at the top level of the repository.
3. Press **Commit changes**.
4. Open **Settings > Pages**. Under **Source** choose **Deploy from a branch**, pick `main` and `/ (root)`, then **Save**.
5. After a minute or two the game is live at `https://YOUR-USERNAME.github.io/the-sixth-guest/`.

## Run it on your own computer

In this folder run `python -m http.server 8000`, then open `http://localhost:8000`. Opening `index.html` by double-click does not work, because browsers block the room images for WebGL that way.

## Controls

| | Phone | PC |
|---|---|---|
| Look around | drag | drag, arrow keys or WASD |
| Touch things | tap a bright point | click a bright point |
| Torch | torch button | F |
| Violet lamp | eye button | E |
| Casebook | book button | J |
| Hint | ? button | H |

## Files

| File | What it does |
|---|---|
| `index.html` | page, layout and styles |
| `game.js` | graphics, torch, ghost, controls, scoring and endings |
| `cases.js` | the five puzzles, clues, hidden writing and hints |
| `data.js` | guest names, level names and intro texts, room light data |
| `audio.js` | all sounds, made live in the browser |
| `a/` | rooms, ghost and portrait images |
| `art-source/` | Python and Blender scripts that made the images. Not needed to play. They contain folder paths from the machine they were written on, so change those before running them. |

Keep `CREDITS.txt` in the repository: some props use the CC BY 4.0 licence, which requires credit.
