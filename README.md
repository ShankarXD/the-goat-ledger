# The GOAT Ledger
Makes and posts 3D reels and pictures about soccer legends, clubs and records (one in four about US sports) on Facebook and Instagram. Runs by itself on GitHub Actions, no computer needed.

**Times (New York):** Monday to Friday reels at 12:00, 17:00, 21:00 and pictures at 8:00, 14:30. Saturday and Sunday reels at 10:00, 14:00, 18:00, 22:00 and pictures at 8:00, 12:00. Never two posts closer than 115 minutes. Change them in `config.json`.

## Start
Double-click `Connect The GOAT Ledger.command` once. It asks for the voice key and the Page key, and stores both in GitHub's secret store.

## Test without posting
Actions > Post > Run workflow > type `reel` or `card` (or `reel <topic>`, topics: `python3 topics.py list`). The film is attached to the finished run.

## How a reel is made
1. `run.py check` every 20 minutes: is something due in the next 75 minutes?
2. `run.py prepare`: the best waiting topic (`viral.py`, `learn.py`, `scout.py`), live facts (`topics.py`), voice and sound (`say.py`)
3. `render.mjs` on eight machines: the film, 60 pictures a second
4. `run.py finish`: joined, checked, uploaded early, published at its minute. `graph.py` is the only file that talks to Facebook and Instagram.

`state.json` remembers every post. `cards.py` makes the pictures. `learn.json` keeps a mark from 1 to 5 for each reel, `scout.json` which subjects are popular this week; nothing else about viewers or other accounts is stored.

## Check it on a computer
`python3 tests/test_run.py` plays three weeks offline in a few minutes, with crashes, a slow Instagram and lost saves.

## Settings in GitHub (once)
- Settings > Environments > `clock` > Wait timer: 20 minutes, branch `main` only (the connect script sets the timer)
- Settings > Actions > General: workflow permissions "Read repository contents" (the files ask for the little more they need)
- Secrets: `FB_PAGE_ID`, `FB_PAGE_TOKEN`, `GEMINI_API_KEY` (the connect script sets them)
