"""
Pewo Types - IDA Pro Hot-Reload Jobs Plugin

Main plugin entry point for IDA Pro 9+.
"""
import ida_idaapi
import ida_kernwin

from .api import pewo
from .ui.settings import SettingsDialog

PLUGIN_NAME = "Jobs"
PLUGIN_VERSION = "1.0.0"


class RunAndSaveHandler(ida_kernwin.action_handler_t):
    """Action handler for the run-and-save hotkey."""

    def __init__(self):
        ida_kernwin.action_handler_t.__init__(self)

    def activate(self, ctx):
        """Execute on hotkey press."""
        try:
            output_path = pewo.run_and_save()
            job_count = pewo.get_job_count()
            ida_kernwin.msg(
                f"[{PLUGIN_NAME}] Ran {job_count} job(s), results saved to: {output_path}\n"
            )
        except Exception as e:
            ida_kernwin.msg(f"[{PLUGIN_NAME}] Error: {e}\n")
        return 1

    def update(self, ctx):
        return ida_kernwin.AST_ENABLE_ALWAYS


class PewoTypesPlugin(ida_idaapi.plugin_t):
    """Main IDA plugin class."""

    flags = ida_idaapi.PLUGIN_KEEP
    comment = "Hot-reloadable job system for type extraction"
    help = "Run jobs to extract type information. Use Edit > Plugins > Pewo Types for settings."
    wanted_name = PLUGIN_NAME
    wanted_hotkey = ""

    def init(self):
        """Plugin initialization - just register hotkey."""
        self._register_action()
        job_count = pewo.get_job_count()
        ida_kernwin.msg(
            f"[{PLUGIN_NAME}] v{PLUGIN_VERSION} loaded. "
            f"{job_count} job(s). Hotkey: {pewo.hotkey}\n"
        )
        return ida_idaapi.PLUGIN_KEEP

    def _register_action(self):
        """Register the run-and-save hotkey action."""
        action_name = "pewo:run_and_save"
        ida_kernwin.unregister_action(action_name)

        action_desc = ida_kernwin.action_desc_t(
            action_name,
            f"{PLUGIN_NAME}: Run Jobs && Save",
            RunAndSaveHandler(),
            pewo.hotkey,
            "Reload and run all jobs, save results",
            -1
        )

        if not ida_kernwin.register_action(action_desc):
            ida_kernwin.msg(f"[{PLUGIN_NAME}] Warning: Failed to register action\n")

    def _on_settings_save(self):
        """Called when settings are saved."""
        self._register_action()

    def run(self, arg):
        """Called when plugin is invoked from Edit > Plugins menu."""
        dialog = SettingsDialog(pewo._settings, on_save=self._on_settings_save)
        dialog.show()

    def term(self):
        """Plugin termination."""
        ida_kernwin.unregister_action("pewo:run_and_save")
        ida_kernwin.msg(f"[{PLUGIN_NAME}] Terminated\n")


def PLUGIN_ENTRY():
    """Plugin entry point required by IDA."""
    return PewoTypesPlugin()
