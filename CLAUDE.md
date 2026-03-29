# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MyTodolist is a Python-based desktop task management application using Tkinter (via customtkinter). It features daily/weekly/monthly views, recurring tasks, and YAML-based data storage.

## Project Structure

```
src/
├── main.py              # Application entry point
├── config/              # Configuration management
│   ├── settings.py      # Config class with TOML support
│   └── constants.py     # Constants for statuses, priorities, etc.
├── models/              # Data models
│   ├── task.py          # Task model with recurring support
│   ├── tag.py           # Tag model
│   ├── project.py       # Project model
│   └── enums.py         # Enum definitions
├── data/                # Data layer
│   ├── data_manager.py  # Core data manager (singleton)
│   ├── file_store.py    # YAML file I/O
│   └── cache.py         # In-memory cache (singleton)
├── services/            # Business logic
│   ├── task_service.py  # Task operations
│   ├── recurring.py     # Recurring task generation
│   └── backup.py        # Backup/export/import
└── ui/                  # UI layer
    ├── main_window.py   # Main application window
    ├── sidebar.py       # Navigation sidebar
    ├── components/      # Reusable UI components
    │   ├── task_card.py     # Task display card
    │   └── task_dialog.py   # Task edit/create dialog
    └── views/           # View implementations
        ├── daily_view.py
        ├── weekly_view.py
        ├── monthly_view.py
        └── list_view.py
```

## Data Storage

Data is stored as YAML files (not database):
- Location: `~/.mytodolist/data/` (user home directory)
- Files: `tasks.yaml`, `tags.yaml`, `projects.yaml`
- Loading: On app startup, all YAML files are loaded into memory cache
- Saving: On app close, cache is written back to YAML files

**Important**: Data modifications only affect the in-memory cache. Saving happens on app close or explicitly.

## Commands

### Running the Application

```bash
# Activate virtual environment (recommended)
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Run the app
python src/main.py
```

### Development Setup

```bash
# Install dependencies
pip install -r requirements.txt
```

## Key Architecture Patterns

### Singleton Pattern

`DataManager` and `DataCache` use the singleton pattern to ensure a single instance throughout the application.

### Data Flow

1. App starts → `DataManager.load()` reads YAML files → `DataCache` populated
2. User actions → `DataManager.add/update/remove_task()` → operations on `DataCache` → `_dirty` flag set
3. App closes → `DataManager.save()` writes cache back to YAML if `_dirty`

### Event System

`DataManager` has a listener system. UI components can register callbacks for data changes:
```python
data_manager.add_listener(callback)
```

### Recurring Tasks

Recurring tasks have a `recurring` dict with:
- `frequency`: "daily", "weekly", or "monthly"
- `interval`: repeat interval (default 1)
- `next_run`: next date to generate task
- `weekday`: for weekly (0-6, Monday-Sunday)
- `month_day`: for monthly (1-31)

`RecurringService.process_recurring_tasks()` checks and generates new task instances on startup.

## Configuration

Config stored in `~/.mytodolist/config/settings.toml`:
- Window size and position
- Display theme (light/dark/system)
- Default view
- Backup settings
- Reminder settings

## Adding New Features

When adding a new feature:

1. **Model changes**: Update `models/` (e.g., new fields in Task model)
2. **Data layer**: Update `file_store.py` YAML read/write if needed
3. **Service layer**: Add business logic in `services/`
4. **UI**: Add components in `ui/components/` or views in `ui/views/`
5. **Wiring**: Connect in `main_window.py`

## Important Notes

- All data modifications use the `DataManager` - never directly access the cache
- The app uses YAML for human-readable data storage (no SQL database)
- Virtual environment is located at `.venv/`
- On Windows, use `.venv\Scripts\python.exe` for running scripts
