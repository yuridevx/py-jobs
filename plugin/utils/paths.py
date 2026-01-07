"""Path utilities for the plugin."""
from pathlib import Path
import os


def get_plugin_dir() -> Path:
    """Get the plugin's root directory."""
    return Path(__file__).parent.parent.parent


def get_default_jobs_dir() -> Path:
    """Get the default jobs directory."""
    return get_plugin_dir() / "jobs"


def get_default_output_path() -> Path:
    """Get default output path (Desktop/pewo_types_results.json)."""
    desktop = Path(os.path.expanduser("~/Desktop"))
    if not desktop.exists():
        # Fallback to user home if Desktop doesn't exist
        desktop = Path(os.path.expanduser("~"))
    return desktop / "pewo_types_results.json"


def get_config_path() -> Path:
    """Get the config.json path."""
    return get_plugin_dir() / "config.json"


def ensure_jobs_dir(jobs_dir: Path) -> None:
    """Ensure the jobs directory exists."""
    jobs_dir.mkdir(parents=True, exist_ok=True)
    init_file = jobs_dir / "__init__.py"
    if not init_file.exists():
        init_file.write_text("# User-defined jobs directory\n")
