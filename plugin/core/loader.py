"""Module loading and reload logic - dynamic job detection."""
from __future__ import annotations
import importlib.util
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from .registry import DynamicJob

if TYPE_CHECKING:
    from .registry import JobRegistry
    from .version import VersionTracker


class JobLoader:
    """Loads and reloads job modules dynamically."""

    def __init__(self, jobs_dir: Path, registry: "JobRegistry", version_tracker: "VersionTracker"):
        self._jobs_dir = jobs_dir
        self._registry = registry
        self._version = version_tracker
        self._loaded_modules: dict[str, str] = {}  # job_name -> module_name

    @property
    def jobs_dir(self) -> Path:
        """Get the jobs directory."""
        return self._jobs_dir

    @jobs_dir.setter
    def jobs_dir(self, value: Path) -> None:
        """Set the jobs directory."""
        self._jobs_dir = value

    def discover_jobs(self) -> list[Path]:
        """Find all Python files in jobs directory (excluding __init__.py)."""
        if not self._jobs_dir.exists():
            return []
        return [
            p for p in self._jobs_dir.glob("*.py")
            if p.name != "__init__.py" and not p.name.startswith("_")
        ]

    def _get_module_name(self, module_path: Path) -> str:
        """Generate a unique module name for the job file."""
        return f"pewo_jobs.{module_path.stem}"

    def _extract_job(self, module, module_path: Path) -> DynamicJob | None:
        """
        Dynamically extract a job from a module.

        Detection order:
        1. Module-level `run()` function
        2. Module-level `job` attribute (instance with run method, or callable)
        3. Class with `run()` method (instantiate it)
        4. Any callable named `run_*` or `*_job`

        Name detection:
        1. `name` attribute on the callable/class/module
        2. `__name__` of the callable
        3. Module filename (stem)
        """
        default_name = module_path.stem

        # 1. Module-level run() function
        if hasattr(module, "run") and callable(module.run):
            name = getattr(module, "name", None) or getattr(module.run, "name", None) or default_name
            return DynamicJob(
                name=name,
                runner=module.run,
                source=f"module.run() in {module_path.name}"
            )

        # 2. Module-level `job` attribute
        if hasattr(module, "job"):
            job_attr = module.job
            name = getattr(job_attr, "name", None) or getattr(module, "name", None) or default_name

            # If it's callable directly
            if callable(job_attr) and not isinstance(job_attr, type):
                # It's a function or instance with __call__
                if hasattr(job_attr, "run") and callable(job_attr.run):
                    return DynamicJob(name=name, runner=job_attr.run, source=f"job.run() in {module_path.name}")
                return DynamicJob(name=name, runner=job_attr, source=f"job() in {module_path.name}")

            # If it's an instance with run method
            if hasattr(job_attr, "run") and callable(job_attr.run):
                return DynamicJob(name=name, runner=job_attr.run, source=f"job.run() in {module_path.name}")

        # 3. Look for a class with run() method
        for attr_name in dir(module):
            if attr_name.startswith("_"):
                continue
            obj = getattr(module, attr_name)
            if isinstance(obj, type) and hasattr(obj, "run"):
                try:
                    instance = obj()
                    if callable(getattr(instance, "run", None)):
                        name = getattr(instance, "name", None) or getattr(obj, "name", None) or default_name
                        return DynamicJob(
                            name=name,
                            runner=instance.run,
                            source=f"{attr_name}.run() in {module_path.name}"
                        )
                except Exception:
                    continue

        # 4. Look for run_* or *_job functions
        for attr_name in dir(module):
            if attr_name.startswith("_"):
                continue
            if attr_name.startswith("run_") or attr_name.endswith("_job"):
                obj = getattr(module, attr_name)
                if callable(obj) and not isinstance(obj, type):
                    name = getattr(obj, "name", None) or attr_name or default_name
                    return DynamicJob(
                        name=name,
                        runner=obj,
                        source=f"{attr_name}() in {module_path.name}"
                    )

        return None

    def load_module(self, module_path: Path) -> bool:
        """
        Load a job module dynamically.
        Returns True if job was successfully loaded.
        """
        module_name = self._get_module_name(module_path)

        try:
            # Load module from file path
            spec = importlib.util.spec_from_file_location(module_name, module_path)
            if spec is None or spec.loader is None:
                return False

            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)

            # Extract job dynamically
            job = self._extract_job(module, module_path)
            if job is None:
                del sys.modules[module_name]
                return False

            self._registry.register(job)
            self._loaded_modules[job.name] = module_name
            return True

        except Exception as e:
            if module_name in sys.modules:
                del sys.modules[module_name]
            print(f"[Pewo Types] Error loading {module_path.name}: {e}")
            return False

    def _unload_module(self, module_name: str) -> None:
        """Remove a module from sys.modules."""
        to_remove = [name for name in sys.modules if name == module_name or name.startswith(f"{module_name}.")]
        for name in to_remove:
            del sys.modules[name]

    def reload_module(self, job_name: str) -> bool:
        """Reload a single job module by job name."""
        if job_name not in self._loaded_modules:
            return False

        module_name = self._loaded_modules[job_name]
        module_path = None
        for path in self.discover_jobs():
            if self._get_module_name(path) == module_name:
                module_path = path
                break

        if module_path is None:
            return False

        self._registry.unregister(job_name)
        self._unload_module(module_name)
        del self._loaded_modules[job_name]

        success = self.load_module(module_path)
        if success:
            self._version.increment()
        return success

    def reload_all(self) -> int:
        """Reload all job modules. Returns the new version number."""
        self._registry.clear()
        for module_name in list(self._loaded_modules.values()):
            self._unload_module(module_name)
        self._loaded_modules.clear()

        for module_path in self.discover_jobs():
            self.load_module(module_path)

        self._version.increment()
        return self._version.version

    def load_initial(self) -> int:
        """Initial load of all jobs. Returns number of jobs loaded."""
        loaded_count = 0
        for module_path in self.discover_jobs():
            if self.load_module(module_path):
                loaded_count += 1
        return loaded_count
