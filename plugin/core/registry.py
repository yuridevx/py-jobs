"""Job registry - stores dynamic job wrappers."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class DynamicJob:
    """Wrapper for any callable that can be run as a job."""
    name: str
    runner: Callable[[], Any]  # Any callable, result wrapped to dict
    source: str  # Description of where this job came from

    def run(self) -> dict[str, Any]:
        """Execute the job."""
        result = self.runner()
        # Ensure we return a dict
        if not isinstance(result, dict):
            return {"result": result}
        return result


class JobRegistry:
    """Central registry for all loaded jobs."""

    def __init__(self):
        self._jobs: dict[str, DynamicJob] = {}
        self._load_order: list[str] = []

    def register(self, job: DynamicJob) -> None:
        """Register a job. Overwrites if name exists."""
        name = job.name
        if name in self._jobs:
            if name in self._load_order:
                self._load_order.remove(name)
        self._jobs[name] = job
        self._load_order.append(name)

    def unregister(self, name: str) -> None:
        """Remove a job from registry."""
        if name in self._jobs:
            del self._jobs[name]
        if name in self._load_order:
            self._load_order.remove(name)

    def get(self, name: str) -> DynamicJob | None:
        """Get job by name."""
        return self._jobs.get(name)

    def all_jobs(self) -> list[DynamicJob]:
        """Return all registered jobs in load order."""
        return [self._jobs[name] for name in self._load_order if name in self._jobs]

    def clear(self) -> None:
        """Remove all jobs."""
        self._jobs.clear()
        self._load_order.clear()

    def job_names(self) -> list[str]:
        """Return all job names in load order."""
        return list(self._load_order)

    def __len__(self) -> int:
        return len(self._jobs)

    def __contains__(self, name: str) -> bool:
        return name in self._jobs
