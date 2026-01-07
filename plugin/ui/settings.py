"""Settings management and GUI."""
from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Callable

from ..utils.paths import get_default_output_path, get_default_jobs_dir, get_config_path


@dataclass
class Settings:
    """Plugin settings."""

    output_path: Path = field(default_factory=get_default_output_path)
    jobs_dir: Path = field(default_factory=get_default_jobs_dir)
    hotkey: str = "Ctrl+Shift+J"

    @classmethod
    def load(cls) -> "Settings":
        """Load settings from config file."""
        config_path = get_config_path()
        if config_path.exists():
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                # Use defaults for empty/missing values
                output_path_str = data.get("output_path", "")
                jobs_dir_str = data.get("jobs_dir", "")

                return cls(
                    output_path=Path(output_path_str) if output_path_str else get_default_output_path(),
                    jobs_dir=Path(jobs_dir_str) if jobs_dir_str else get_default_jobs_dir(),
                    hotkey=data.get("hotkey", "Ctrl+Shift+J") or "Ctrl+Shift+J"
                )
            except Exception:
                pass
        return cls()

    def save(self) -> None:
        """Save settings to config file."""
        config_path = get_config_path()
        data = {
            "output_path": str(self.output_path),
            "jobs_dir": str(self.jobs_dir),
            "hotkey": self.hotkey
        }
        try:
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"[Pewo Types] Failed to save settings: {e}")


class SettingsDialog:
    """Settings dialog using IDA Forms API."""

    def __init__(self, settings: Settings, on_save: Callable[[], None] | None = None):
        self.settings = settings
        self.on_save = on_save

    def show(self) -> bool:
        """Show the settings dialog. Returns True if settings were changed."""
        try:
            import ida_kernwin
        except ImportError:
            print("[Pewo Types] IDA not available for settings dialog")
            return False

        # Use IDA's ask_file and ask_str for simple dialogs
        # This is a simplified implementation - could be enhanced with ida_kernwin.Form

        # Show current settings info
        ida_kernwin.msg(f"\n[Pewo Types] Current Settings:\n")
        ida_kernwin.msg(f"  Output path: {self.settings.output_path}\n")
        ida_kernwin.msg(f"  Jobs dir: {self.settings.jobs_dir}\n")
        ida_kernwin.msg(f"  Hotkey: {self.settings.hotkey}\n")

        # Ask for output path
        new_output = ida_kernwin.ask_file(
            1,  # for save
            str(self.settings.output_path),
            "Select output file for results"
        )

        if new_output:
            self.settings.output_path = Path(new_output)

            # Ask for jobs directory
            new_jobs_dir = ida_kernwin.ask_str(
                str(self.settings.jobs_dir),
                0,
                "Jobs directory path:"
            )

            if new_jobs_dir:
                self.settings.jobs_dir = Path(new_jobs_dir)

                # Ask for hotkey
                new_hotkey = ida_kernwin.ask_str(
                    self.settings.hotkey,
                    0,
                    "Hotkey (e.g., Ctrl+Shift+J):"
                )

                if new_hotkey:
                    self.settings.hotkey = new_hotkey

                    # Save settings
                    self.settings.save()

                    if self.on_save:
                        self.on_save()

                    ida_kernwin.msg(f"[Pewo Types] Settings saved.\n")
                    return True

        ida_kernwin.msg(f"[Pewo Types] Settings dialog cancelled.\n")
        return False
