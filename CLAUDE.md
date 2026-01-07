# Jobs Plugin for IDA Pro

Hot-reloadable job system for IDA Pro 9+. Jobs are Python modules that extract data from IDA databases and produce JSON output. Jobs are automatically reloaded before each run.

## Installation

```powershell
.\install.ps1            # Create symlink (requires admin or Developer Mode)
.\install.ps1 -Uninstall # Remove
```

## Usage

**Hotkey:** `Ctrl+Shift+J` - Run all jobs, save results.

**Settings:** Edit > Plugins > Jobs

**Via MCP / Script:**
```python
import sys
jobs = sys.modules['__plugins__pewo_types_loader']

jobs.run_all()              # Run all jobs, return dict
jobs.run_job('imports')     # Run single job
jobs.get_jobs()             # List job names
jobs.run_and_save()         # Run + save to file

# Full API access
jobs.pewo.output_path = "C:/out.json"
jobs.pewo.jobs_dir = "C:/my_jobs"
```

**Direct import (if path configured):**
```python
from plugin.api import pewo
pewo.run_all()
```

## Writing Jobs

Jobs live in the `jobs/` directory. The simplest form is a module with a `run()` function:

```python
# jobs/my_job.py
def run() -> dict:
    """Job name defaults to filename (my_job)."""
    return {"key": "value"}
```

The loader detects jobs in this priority order:
1. Module-level `run()` function
2. Module-level `job` attribute (instance with `run` method)
3. Class with `run()` method (auto-instantiated)
4. Functions named `run_*` or `*_job`

Custom name: add a `name` attribute to the module, function, or class.

## Architecture

```
plugin/
├── pewo_types.py      # IDA plugin entry point (PLUGIN_ENTRY)
├── core/
│   ├── registry.py    # Job storage (JobRegistry, DynamicJob)
│   ├── loader.py      # Module import/reload (JobLoader)
│   ├── runner.py      # Job execution, JSON output (JobRunner)
│   └── version.py     # Reload version counter (VersionTracker)
├── api/
│   └── public.py      # Public API singleton (PewoAPI, pewo)
└── ui/
    └── settings.py    # Settings dialog and persistence

jobs/                  # User-defined jobs (auto-discovered *.py)
```

**Key flow:** Hotkey press → `PewoAPI.run_and_save()` → `JobLoader.reload_all()` → `JobRunner.run_all()` → save JSON

**Reload mechanism:** Modules are removed from `sys.modules` and re-imported on each run, allowing code changes without IDA restart.

## IDAPython Skill

The `/idapython` skill (`.claude/skills/idapython/`) provides comprehensive IDAPython reference. Use modern `ida_*` modules, not legacy `idc`. Key modules:

| Task | Module |
|------|--------|
| Bytes | `ida_bytes` |
| Functions | `ida_funcs` |
| Types | `ida_typeinf` |
| Decompiler | `ida_hexrays` |
| Iteration | `idautils` |
| UI | `ida_kernwin` |

See `.claude/skills/idapython/docs/` for detailed API documentation.
