# py_jobs

Hot-reloadable job system for IDA Pro 9+. Jobs are Python modules that extract data from IDA databases and produce JSON output.

## Installation

```powershell
.\install.ps1            # Create symlink
.\install.ps1 -Uninstall # Remove
```

## Usage

**Hotkey:** `Ctrl+Shift+J`

**Settings:** Edit > Plugins > py_jobs

```python
import sys
jobs = sys.modules['__plugins__py_jobs']

jobs.run_all()                        # Run all jobs
jobs.run_job('imports')               # Run single job
jobs.get_jobs()                       # List job names
jobs.run_and_save()                   # Run + save to file
jobs.set_output_path('C:/out.json')   # Configure output
jobs.set_jobs_dir('C:/my_jobs')       # Configure jobs dir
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
py_jobs.py             # Loader (symlink to IDA plugins dir)
plugin/
├── py_jobs.py         # IDA plugin entry point
├── core/              # Job loading, running, registry
├── api/public.py      # Public API
└── ui/settings.py     # Settings dialog
jobs/                  # User-defined jobs (*.py)
```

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
