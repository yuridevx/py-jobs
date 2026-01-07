"""Job execution engine."""
from __future__ import annotations
import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .registry import JobRegistry


class JobRunner:
    """Executes jobs and collects results."""

    def __init__(self, registry: "JobRegistry"):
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
                results[job.name] = {
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        return results

    def run_job(self, name: str) -> dict[str, Any]:
        """Run a single job by name."""
        job = self._registry.get(name)
        if job is None:
            raise KeyError(f"Job '{name}' not found")
        try:
            return {job.name: job.run()}
        except Exception as e:
            return {job.name: {"error": str(e), "error_type": type(e).__name__}}

    def save_results(self, results: dict[str, Any], path: Path) -> None:
        """Save results to JSON file, overwriting if exists."""
        # Ensure parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False, default=str)
