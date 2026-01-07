"""
Public API for jobs plugin.

Usage:
    from plugin.api import pewo

    pewo.run_all()                       # Run all jobs
    pewo.run_job('imports')              # Run single job
    pewo.get_jobs()                      # List job names
    pewo.run_and_save()                  # Run + save to file
    pewo.set_output_path('C:/out.json')  # Configure output
    pewo.set_jobs_dir('C:/my_jobs')      # Configure jobs dir
"""
from __future__ import annotations
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..core.registry import JobRegistry
    from ..core.loader import JobLoader
    from ..core.runner import JobRunner
    from ..core.version import VersionTracker
    from ..ui.settings import Settings


class PewoAPI:
    """Public API singleton."""

    def __init__(
        self,
        registry: "JobRegistry",
        runner: "JobRunner",
        loader: "JobLoader",
        version_tracker: "VersionTracker",
        settings: "Settings"
    ):
        self._registry = registry
        self._runner = runner
        self._loader = loader
        self._version_tracker = version_tracker
        self._settings = settings

    @property
    def version(self) -> int:
        """Current reload state version. Increments on each reload."""
        return self._version_tracker.version

    def set_output_path(self, path: str) -> None:
        """Set the output file path for results."""
        self._settings.output_path = Path(path)
        self._settings.save()

    def set_jobs_dir(self, path: str) -> None:
        """Set the jobs directory path."""
        new_path = Path(path)
        self._settings.jobs_dir = new_path
        self._loader.jobs_dir = new_path
        self._settings.save()

    @property
    def hotkey(self) -> str:
        """Current hotkey."""
        return self._settings.hotkey

    def reload(self) -> int:
        """
        Reload all job modules.

        Returns:
            New version number after reload.
        """
        return self._loader.reload_all()

    def run_all(self) -> dict[str, Any]:
        """
        Reload and execute all jobs.
        Always reloads before running to pick up any code changes.

        Returns:
            Dict with job names as keys and job results as values.
        """
        self._loader.reload_all()
        return self._runner.run_all()

    def run_job(self, name: str) -> dict[str, Any]:
        """
        Reload and run a single job by name.

        Args:
            name: The job name to run.

        Returns:
            Dict with job name as key and result as value.
        """
        self._loader.reload_all()
        return self._runner.run_job(name)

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
        return self._registry.job_names()

    def get_job_count(self) -> int:
        """Get number of registered jobs without reloading."""
        return len(self._registry)


def _create_api() -> PewoAPI:
    """Create and initialize the API singleton."""
    from ..core.registry import JobRegistry
    from ..core.loader import JobLoader
    from ..core.runner import JobRunner
    from ..core.version import VersionTracker
    from ..ui.settings import Settings
    from ..utils.paths import ensure_jobs_dir

    settings = Settings.load()
    ensure_jobs_dir(settings.jobs_dir)

    registry = JobRegistry()
    version_tracker = VersionTracker()
    loader = JobLoader(
        jobs_dir=settings.jobs_dir,
        registry=registry,
        version_tracker=version_tracker
    )
    runner = JobRunner(registry)

    api = PewoAPI(
        registry=registry,
        runner=runner,
        loader=loader,
        version_tracker=version_tracker,
        settings=settings
    )

    loader.load_initial()
    return api


# Initialize immediately on import
pewo: PewoAPI = _create_api()
