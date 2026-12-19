# SkillCraft

SkillCraft is an RPG-inspired desktop application for tracking personal skill development. Users log practice time, earn experience points (XP), and develop skills and character attributes over time.

Developed as an individual final project for SDEV 220 at Ivy Tech Community College using Python, PySide6, and SQLite.

## Features

- Create, edit, archive, and delete skills.
- Log, edit, and review practice sessions.
- Earn 1 XP per minute of practice and progress from level 1 to 100.
- Assign up to three weighted attributes to each skill.
- Visualize character progression through a dashboard and radar chart.
- Get started with 13 predefined skills.

## Project Structure

| File / Directory | Purpose |
| --- | --- |
| `main.py` | Application entry point |
| `config.py` | Application settings and progression rules |
| `models/` | Data models and validation |
| `database/` | SQLite initialization and repositories |
| `services/` | Application logic and progression calculations |
| `ui/` | Graphical interface and styling |
| `tests/` | Automated tests |
| `docs/` | Project documentation |
| `data/` | Local application data |

## Usage

From the project root, using a Python virtual environment:

```bash
python -m pip install -r requirements.txt
python main.py
```

Select **Skills** to manage skills and record practice sessions. Select **Dashboard** to view overall progression and character attributes.

To run the automated tests:

```bash
python -m unittest discover -s tests -v
```

## Considerations

- SkillCraft is a single-user, offline desktop application.
- Progression uses a quadratic XP curve and diminishing returns for attribute contributions.
- Archived skills retain their practice history and attribute contributions.
- The SQLite database is created automatically at `data/skillcraft.db`. Deleting it removes locally stored progress.

## Author

Bruce Nebergall  
SDEV 220 — Final Project  
Ivy Tech Community College

[Project Trello Board](https://trello.com/b/GxGESiVQ/sdev-220)
