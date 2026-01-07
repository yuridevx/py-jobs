"""Version tracking for reload state."""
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
