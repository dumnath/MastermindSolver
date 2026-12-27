# Mastermind Solver

A desktop application to **play Mastermind**, **benchmark solving algorithms** and **analyse your own games**, built with Python and PySide6.

Play against the computer, ask for hints, then see how good each of your guesses really was. Or let seven different solvers play thousands of games and compare their results.

## Features

- **Play** – Crack a random secret code with colored pegs. Black pegs mean "right color, right place", white pegs mean "right color, wrong place". Hints are computed with the entropy solver.
- **Game analysis** – After a game, see for each guess its entropy, the entropy of the best possible guess, a quality score, and how many combinations were still possible. The highest the entropy is, the best the guess is. To know more about Shannon Entropy : [Shannon Entropy, Wikipedia](https://en.wikipedia.org/wiki/Entropy_(information_theory))
- **Simulate** – Run one solver for any number of games and get detailed statistics.
- **Compare** – Run several solvers one after the other on the same settings and compare their distributions on a single graph.
- **History** – Every game, simulation and comparison is saved automatically. Re-open or delete any entry later.
- **Export** – Save simulation and comparison results as **JSON** or **CSV**.
- **Reproducible runs** – Set a seed to get exactly the same results every time.
- **Customizable** – Code length, number of colors (up to 8), repetitions, number of attempts, hints, difficulty presets, light/dark theme, accent color, font and font size.

## Solvers

| Solver | Strategy |
|---|---|
| **Random** | Draws random combinations until it finds the secret code. A simple and fast baseline. |
| **Excluding Random** | Same as Random, but never plays the same combination twice. |
| **Six Colors** | Tests each color on its own to find which colors are in the code, then shuffles them until the code is found. |
| **Excluding Six Colors** | Six Colors without repeating a tried combination. |
| **Excluding** | Keeps the list of combinations still consistent with all feedback received, and plays one of them. |
| **Knuth Algorithm** | Minimax strategy: picks the guess that minimizes the worst-case number of remaining combinations. Very few guesses, but slow. |
| **Entropy** | Picks the guess that maximizes the expected information gain (Shannon entropy of the possible feedback). |

## Getting started

### Requirements

- Python **3.12** or newer
- [uv](https://docs.astral.sh/uv/) (recommended)

### Run from source

```powershell
git clone <repository-url>
cd "Mastermind solver"
uv sync
uv run mastermind-solver
```

You can also start it as a module:

```powershell
uv run python -m mastermind_solver.main
```

#### Without uv

If you prefer `pip`, install the pinned dependencies and make the `src` folder importable:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m mastermind_solver.main
```

> `requirements.txt` lists `PySide6-Essentials` only. Do **not** install the `PySide6` meta-package: it also installs `PySide6-Addons` (a download of more than 150 MB) with modules this application does not use.

### Build a standalone executable

The project uses [PyInstaller](https://pyinstaller.org/) with the provided `main.spec`:

```powershell
uv run pyinstaller main.spec --noconfirm --clean
```

The executable is created in `dist/` (`main_noupx.exe`). UPX compression is off by default; to enable it, install [UPX](https://upx.github.io/) and run:

```powershell
$env:USE_UPX = "1"
uv run pyinstaller main.spec --noconfirm --clean --upx-dir <path-to-upx>
```

The spec file excludes the Qt modules, plugins and translations the application does not use, in order to keep the executable small.

### Regenerate the Qt resources

Icons and themes (QSS) are compiled into `resources_rc.py`. After changing them:

```powershell
uv run pyside6-rcc <resources-file>.qrc -o src/mastermind_solver/resources_rc.py
```

## Usage

| Page | What it does |
|---|---|
| **Home** | Overview and quick access to the main features. |
| **Play** | Play a game. Click the colors to build a guess, validate it, and use the hint button if hints are enabled. |
| **Simulate** | Choose a solver and a number of games, run the simulation and pick which statistics to display. |
| **Compare** | Select two or more solvers and compare them. |
| **History** | Re-open or delete previous games, simulations and comparisons. |
| **Settings** | Game, simulation and appearance settings. |
| **Information** | Description of each solver and of the game rules. |

### Statistics

For simulations and comparisons you can display: total time, average time per game, average number of guesses, minimum, maximum, median, quartiles, interquartile range, standard deviation, variance, and the distribution graph of the number of guesses.

### Export format

Exported files contain the general information of the run (date, number of games, code length, number of colors, repetitions, seed) and the statistics of each solver. They can be **JSON** or **CSV** files only.

## Configuration and data

On first launch, the application creates a `.mastermind` folder in your home directory:

```
~/.mastermind/
├── config.toml      # your settings
└── history/         # one JSON file per game, simulation or comparison
```

`config.toml` has three sections:

| Section | Keys |
|---|---|
| `[game]` | `length`, `nb_colors`, `repetitions`, `max_attempts`, `max_hints`, `difficulty` |
| `[simulation]` | `length`, `nb_colors`, `repetitions`, `seed_bool`, `seed`, `decimal`, `save_format` |
| `[app]` | `font-family`, `font-size`, `primary-color`, `style` (light or dark) |

Missing keys are filled in from the default configuration at startup, so a configuration file from an older version keeps working. Deleting the `.mastermind` folder resets everything.

## Project structure

```
src/mastermind_solver/
├── main.py              # entry point
├── config.py            # paths and first-launch setup
├── workers.py           # background workers (QThread): simulations, hints, analysis
├── resources_rc.py      # compiled Qt resources (icons, themes)
├── Configurations/      # default config.toml and texts.json
├── core/                # game logic, no Qt
│   ├── colors.py        # color names and numeric equivalences
│   ├── rules.py         # feedback, code generation, filtering
│   ├── entropy.py       # entropy and best-guess computation
│   ├── game.py          # MastermindGame
│   ├── analysis.py      # analysis of a finished game
│   ├── stats.py         # statistics helpers
│   ├── history_store.py # history read/write
│   ├── export.py        # JSON and CSV export
│   └── difficulties.py  # difficulty presets
├── solvers/             # the seven solvers, no Qt
│   ├── __init__.py      # solver registry
│   ├── runner.py        # simulation loop shared by all solvers
│   ├── filtering.py     # game loop shared by Excluding, Knuth and Entropy
│   └── ...              # one module per strategy
├── Themes/              # QSS stylesheets and icons (compiled into resources_rc.py)
└── ui/
    ├── main_window.py
    ├── sidebar.py
    ├── pages/           # Home, Play, Simulate, Compare, History, Settings, Information
    ├── dialogs/         # results windows and game analysis
    └── widgets/         # reusable widgets (pegs, statistic options, history entry)
```

### Architecture rules

The code is layered so that the logic can be tested without a graphical interface:

```
ui  ->  workers  ->  core  <-  solvers
```

- `core/` and `solvers/` never import Qt.
- Heavy computations run in worker threads (`workers.py`) so the interface stays responsive.
- Pages never import each other: only `MainWindow` connects them.

## Tech stack

- [PySide6](https://doc.qt.io/qtforpython-6/) (`PySide6-Essentials`) – user interface
- [pyqtgraph](https://www.pyqtgraph.org/) – charts
- [tomlkit](https://github.com/python-poetry/tomlkit) – configuration, with comments preserved
- [PyInstaller](https://pyinstaller.org/) – packaging (development dependency)

### Dependencies

`pyproject.toml` and `uv.lock` are the source of truth. `requirements.txt` is generated from them for `pip` users:

```powershell
uv export --no-dev --no-hashes --no-emit-project -o requirements.txt
```

## License

MIT License

Copyright (c) 2026 dumnath

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

Icons license :
All icons by icons8

## Author

Created and developed by [@dumnath](https://github.com/dumnath).
