# IDA Pro Hot-Reload Jobs Plugin - Architecture Design

## Overview

A plugin for IDA Pro 9+ that provides a hot-reloadable job system. Jobs are Python modules that can be modified at runtime and automatically reloaded. Each job produces JSON output, aggregated into a single result object.

---

## Project Structure

```
ida-pewo-types/
├── plugin/
│   ├── __init__.py
│   ├── pewo_types.py          # Main IDA plugin entry point
│   ├── core/
│   │   ├── __init__.py
│   │   ├── registry.py        # Job registry and namespace management
│   │   ├── loader.py          # Module loading and reload logic
│   │   ├── runner.py          # Job execution engine
│   │   └── version.py         # Version tracking for reload state
│   ├── api/
│   │   ├── __init__.py        # Public API exports
│   │   └── public.py          # Public API implementation
│   ├── ui/
│   │   ├── __init__.py
│   │   └── settings.py        # Settings GUI (output path, hotkey config)
│   └── utils/
│       ├── __init__.py
│       └── paths.py           # Path utilities (desktop default, etc.)
├── jobs/                      # User-defined jobs directory
│   ├── __init__.py
│   └── example_job.py         # Example job template
├── config.json                # Plugin configuration
└── design.md
```

---

## Core Components

### 1. Job Interface

Every job must implement the `Job` protocol:

```python
# jobs/base.py (or inline protocol)
from typing import Protocol, Any

class Job(Protocol):
    """Protocol that all jobs must implement."""

    name: str  # Unique identifier, becomes key in result JSON

    def run(self) -> dict[str, Any]:
        """Execute the job and return JSON-serializable result."""
        ...
```

**Example Job:**

```python
# jobs/function_stats.py
from plugin.api import Job

class FunctionStatsJob:
    name = "function_stats"

    def run(self) -> dict:
        import idautils
        import idc

        funcs = list(idautils.Functions())
        return {
            "total_functions": len(funcs),
            "named_functions": sum(1 for f in funcs if not idc.get_func_name(f).startswith("sub_"))
        }

# Required: module-level job instance or factory
job = FunctionStatsJob()
```

---

### 2. Job Registry (`core/registry.py`)

Manages job registration and namespace.

```python
class JobRegistry:
    """Central registry for all loaded jobs."""

    def __init__(self):
        self._jobs: dict[str, Job] = {}
        self._load_order: list[str] = []

    def register(self, job: Job) -> None:
        """Register a job. Overwrites if name exists."""
        ...

    def unregister(self, name: str) -> None:
        """Remove a job from registry."""
        ...

    def get(self, name: str) -> Job | None:
        """Get job by name."""
        ...

    def all_jobs(self) -> list[Job]:
        """Return all registered jobs in load order."""
        ...

    def clear(self) -> None:
        """Remove all jobs."""
        ...
```

---

### 3. Job Loader (`core/loader.py`)

Handles module loading and reloading on demand.

```python
import importlib
import sys
from pathlib import Path

class JobLoader:
    """Loads and reloads job modules on demand."""

    def __init__(self, jobs_dir: Path, registry: JobRegistry, version_tracker: VersionTracker):
        self._jobs_dir = jobs_dir
        self._registry = registry
        self._version = version_tracker
        self._loaded_modules: dict[str, str] = {}  # name -> module path

    def load_module(self, module_path: Path) -> None:
        """
        Load a job module:
        1. Import module
        2. Find job instance (looks for `job` attribute or `Job` class)
        3. Register job in registry
        """
        ...

    def reload_module(self, name: str) -> None:
        """
        Reload a single job module by name:
        1. Remove old job from registry
        2. Invalidate module from sys.modules
        3. Re-import module
        4. Register new job instance
        5. Increment version
        """
        ...

    def reload_all(self) -> None:
        """
        Reload all job modules:
        1. Clear registry
        2. Invalidate all job modules from sys.modules
        3. Re-import all modules from jobs directory
        4. Increment version
        """
        ...

    def discover_jobs(self) -> list[Path]:
        """Find all Python files in jobs directory."""
        return list(self._jobs_dir.glob("*.py"))
```

**Reload Strategy:**

1. Triggered manually via API call (`reload_all()`) or hotkey
2. Clear existing jobs from registry
3. Remove modules from `sys.modules` to force fresh import
4. Re-import all job modules from jobs directory
5. Find and register job instances (looks for `job` attribute or `Job` class)
6. Increment global version counter

---

### 4. Version Tracker (`core/version.py`)

Tracks reload state version.

```python
from threading import Lock

class VersionTracker:
    """Thread-safe version counter for reload state."""

    def __init__(self):
        self._version: int = 0
        self._lock = Lock()

    @property
    def version(self) -> int:
        """Current version number."""
        with self._lock:
            return self._version

    def increment(self) -> int:
        """Increment and return new version."""
        with self._lock:
            self._version += 1
            return self._version

    def reset(self) -> None:
        """Reset version to 0."""
        with self._lock:
            self._version = 0
```

---

### 5. Job Runner (`core/runner.py`)

Executes jobs and aggregates results.

```python
from typing import Any
import json

class JobRunner:
    """Executes jobs and collects results."""

    def __init__(self, registry: JobRegistry):
        self._registry = registry

    def run_all(self) -> dict[str, Any]:
        """
        Run all registered jobs.
        Returns: {
            "job_name_1": { ...job1 result... },
            "job_name_2": { ...job2 result... },
            ...
        }
        """
        results = {}
        for job in self._registry.all_jobs():
            try:
                results[job.name] = job.run()
            except Exception as e:
                results[job.name] = {"error": str(e)}
        return results

    def run_job(self, name: str) -> dict[str, Any]:
        """Run a single job by name."""
        job = self._registry.get(name)
        if job is None:
            raise KeyError(f"Job '{name}' not found")
        return {job.name: job.run()}

    def save_results(self, results: dict, path: Path) -> None:
        """Save results to JSON file, overwriting if exists."""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
```

---

## Public API (`api/public.py`)

Clean, stable interface for external use.

```python
"""
Public API for pewo-types plugin.

Usage:
    from plugin.api import pewo

    # Get current reload version
    print(pewo.version)

    # Run all jobs (always reloads first)
    results = pewo.run_all()

    # Just reload without running
    new_version = pewo.reload()

    # Run and save results to configured path (always reloads first)
    pewo.run_and_save()

    # Run and save to custom path
    pewo.run_and_save(Path("./output.json"))
"""

class PewoAPI:
    """Public API singleton."""

    def __init__(self, registry: JobRegistry, runner: JobRunner,
                 loader: JobLoader, version_tracker: VersionTracker,
                 settings: Settings):
        self._registry = registry
        self._runner = runner
        self._loader = loader
        self._version_tracker = version_tracker
        self._settings = settings

    @property
    def version(self) -> int:
        """Current reload state version. Increments on each reload."""
        return self._version_tracker.version

    def reload(self) -> int:
        """
        Reload all job modules.

        Returns:
            New version number after reload.
        """
        self._loader.reload_all()
        return self._version_tracker.version

    def run_all(self) -> dict[str, Any]:
        """
        Reload and execute all jobs.
        Always reloads before running to pick up any code changes.

        Returns:
            Dict with job names as keys and job results as values.
        """
        self._loader.reload_all()
        return self._runner.run_all()

    def run_and_save(self, path: Path | None = None) -> Path:
        """
        Reload, run all jobs, and save results to file.

        Args:
            path: Output file path. Uses configured default if None.

        Returns:
            Path where results were saved.
        """
        results = self.run_all()  # Already reloads
        output_path = path or self._settings.output_path
        self._runner.save_results(results, output_path)
        return output_path

    def get_jobs(self) -> list[str]:
        """
        List all registered job names.
        Note: Reloads first to ensure up-to-date list.
        """
        self._loader.reload_all()
        return [job.name for job in self._registry.all_jobs()]


# Module-level singleton (initialized by plugin)
pewo: PewoAPI = None  # Set during plugin initialization
```

---

## IDA Plugin Entry Point (`pewo_types.py`)

```python
import ida_idaapi
import ida_kernwin
from pathlib import Path

from .core.registry import JobRegistry
from .core.loader import JobLoader
from .core.runner import JobRunner
from .core.version import VersionTracker
from .api.public import PewoAPI
from .ui.settings import Settings, SettingsDialog

PLUGIN_NAME = "Pewo Types"
PLUGIN_HOTKEY = "Ctrl+Shift+J"  # Default, configurable
PLUGIN_VERSION = "1.0.0"


class PewoTypesPlugin(ida_idaapi.plugin_t):
    flags = ida_idaapi.PLUGIN_KEEP
    comment = "Hot-reloadable job system for type extraction"
    help = "Run jobs to extract type information"
    wanted_name = PLUGIN_NAME
    wanted_hotkey = ""  # We register our own action

    def init(self):
        """Plugin initialization."""
        # Initialize core components
        self.settings = Settings.load()
        self.registry = JobRegistry()
        self.version_tracker = VersionTracker()
        self.loader = JobLoader(
            jobs_dir=self.settings.jobs_dir,
            registry=self.registry,
            version_tracker=self.version_tracker
        )
        self.runner = JobRunner(self.registry)

        # Initialize public API
        import plugin.api as api_module
        api_module.pewo = PewoAPI(
            registry=self.registry,
            runner=self.runner,
            loader=self.loader,
            version_tracker=self.version_tracker,
            settings=self.settings
        )

        # Register hotkey action
        self._register_action()

        print(f"[{PLUGIN_NAME}] Initialized (v{PLUGIN_VERSION})")
        return ida_idaapi.PLUGIN_KEEP

    def _register_action(self):
        """Register the run-and-save hotkey action."""
        action_name = "pewo:run_and_save"

        if ida_kernwin.unregister_action(action_name):
            pass  # Action existed, now removed

        action_desc = ida_kernwin.action_desc_t(
            action_name,
            f"{PLUGIN_NAME}: Run Jobs & Save",
            RunAndSaveHandler(self),
            self.settings.hotkey,
            "Run all jobs and save results to file",
            -1
        )
        ida_kernwin.register_action(action_desc)

    def run(self, arg):
        """Called when plugin is invoked from menu."""
        # Show settings dialog
        dialog = SettingsDialog(self.settings)
        dialog.show()

    def term(self):
        """Plugin termination."""
        print(f"[{PLUGIN_NAME}] Terminated")


class RunAndSaveHandler(ida_kernwin.action_handler_t):
    """Action handler for hotkey."""

    def __init__(self, plugin: PewoTypesPlugin):
        ida_kernwin.action_handler_t.__init__(self)
        self.plugin = plugin

    def activate(self, ctx):
        """Execute on hotkey press."""
        from .api import pewo

        try:
            output_path = pewo.run_and_save()  # Reloads automatically before running
            print(f"[{PLUGIN_NAME}] Results saved to: {output_path}")
        except Exception as e:
            print(f"[{PLUGIN_NAME}] Error: {e}")

        return 1

    def update(self, ctx):
        return ida_kernwin.AST_ENABLE_ALWAYS


def PLUGIN_ENTRY():
    return PewoTypesPlugin()
```

---

## Settings (`ui/settings.py`)

```python
import json
from pathlib import Path
from dataclasses import dataclass, field

def _default_output_path() -> Path:
    """Get default output path (Desktop)."""
    import os
    desktop = Path(os.path.expanduser("~/Desktop"))
    return desktop / "pewo_types_results.json"

def _default_jobs_dir() -> Path:
    """Get default jobs directory."""
    return Path(__file__).parent.parent.parent / "jobs"


@dataclass
class Settings:
    """Plugin settings."""

    output_path: Path = field(default_factory=_default_output_path)
    jobs_dir: Path = field(default_factory=_default_jobs_dir)
    hotkey: str = "Ctrl+Shift+J"

    _config_path: Path = field(
        default_factory=lambda: Path(__file__).parent.parent.parent / "config.json",
        repr=False
    )

    @classmethod
    def load(cls) -> "Settings":
        """Load settings from config file."""
        config_path = Path(__file__).parent.parent.parent / "config.json"
        if config_path.exists():
            with open(config_path, 'r') as f:
                data = json.load(f)
            return cls(
                output_path=Path(data.get("output_path", _default_output_path())),
                jobs_dir=Path(data.get("jobs_dir", _default_jobs_dir())),
                hotkey=data.get("hotkey", "Ctrl+Shift+J")
            )
        return cls()

    def save(self) -> None:
        """Save settings to config file."""
        data = {
            "output_path": str(self.output_path),
            "jobs_dir": str(self.jobs_dir),
            "hotkey": self.hotkey
        }
        with open(self._config_path, 'w') as f:
            json.dump(data, f, indent=2)
```

---

## Output Format

When jobs are run, the output JSON has this structure:

```json
{
  "function_stats": {
    "total_functions": 1234,
    "named_functions": 567
  },
  "struct_info": {
    "total_structs": 89,
    "structs": [...]
  },
  "imports_analysis": {
    "dll_count": 12,
    "imports": [...]
  }
}
```

Each top-level key is a job name, value is that job's result.

---

## API Summary

| Method | Description |
|--------|-------------|
| `pewo.version` | Current reload state version (int) |
| `pewo.reload()` | Reload all jobs, return new version |
| `pewo.run_all()` | Reload + run all jobs, return results dict |
| `pewo.run_and_save(path?)` | Reload + run + save to file |
| `pewo.get_jobs()` | Reload + list registered job names |

**Note:** All run operations automatically reload jobs first to pick up code changes.

---

## Hotkey Behavior

**Default: `Ctrl+Shift+J`**

When pressed:
1. Reload all job modules (pick up any code changes)
2. Execute all jobs
3. Save aggregated JSON to configured output path (overwrites if exists)
4. Print confirmation message to IDA output window

---

## Dependencies

- IDA Pro 9+ Python API (`ida_idaapi`, `ida_kernwin`, etc.)
- Python 3.10+ (for type hints)

---

## Future Considerations

- Job dependencies/ordering
- Async job execution
- Job result caching
- CLI interface for headless operation
- Job filtering (run subset of jobs)
- Result diffing between runs
- File watcher for automatic reload (optional)
