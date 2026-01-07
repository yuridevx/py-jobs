# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

IDA Pro 9+ plugin providing a hot-reloadable job system. Jobs are Python modules that extract data from IDA databases and produce JSON output. Jobs are automatically reloaded before each run, enabling rapid iteration without restarting IDA.

## Installation

```powershell
# Install (requires admin or Developer Mode for symlink)
.\install.ps1

# Uninstall
.\install.ps1 -Uninstall
```

The script creates a symlink from IDA's plugins directory to `pewo_types_loader.py`.

## Usage

**Hotkey:** `Ctrl+Shift+J` - Reloads all jobs, runs them, saves JSON to configured output path.

**Settings:** Edit > Plugins > Pewo Types

**Python API:**
```python
from plugin.api import pewo

pewo.run_all()                    # Reload + run all jobs, return dict
pewo.run_and_save()               # Reload + run + save to file
pewo.run_job("function_stats")    # Run single job
pewo.reload()                     # Just reload, no run
pewo.get_jobs()                   # List job names
pewo.output_path = "C:/out.json"  # Change output path
pewo.jobs_dir = "C:/my_jobs"      # Change jobs directory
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

## Loading via IDA MCP

When testing the plugin through IDA Pro MCP tools (py_eval), use this pattern:

```python
import sys

# Access the loader and initialize plugin
loader = sys.modules['__plugins__pewo_types_loader']
plugin = loader.PLUGIN_ENTRY()
plugin.init()

# Access the API
api = sys.modules['plugin.api.public']
pewo = api.pewo
pewo.get_jobs()   # ['function_stats', 'imports', 'strings']
pewo.run_all()    # Run all jobs
```

**Hot-reload after code changes:**
```python
import ida_idaapi
import sys

# Reload all modules
ida_idaapi.require("plugin.core.registry")
ida_idaapi.require("plugin.core.loader")
ida_idaapi.require("plugin.core.runner")
ida_idaapi.require("plugin.core.version")
ida_idaapi.require("plugin.api.public")
ida_idaapi.require("plugin.pewo_types")

# Reinitialize
loader = sys.modules['__plugins__pewo_types_loader']
plugin = loader.PLUGIN_ENTRY()
plugin.init()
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
