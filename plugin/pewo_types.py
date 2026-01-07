"""
Pewo Types - IDA Pro Hot-Reload Jobs Plugin

Main plugin entry point for IDA Pro 9+.
"""
import ida_idaapi
import ida_kernwin

from .core.registry import JobRegistry
from .core.loader import JobLoader
from .core.runner import JobRunner
from .core.version import VersionTracker
from .api.public import PewoAPI
from .ui.settings import Settings, SettingsDialog
from .utils.paths import ensure_jobs_dir

PLUGIN_NAME = "Pewo Types"
PLUGIN_HOTKEY = "Ctrl+Shift+J"
PLUGIN_VERSION = "1.0.0"


class RunAndSaveHandler(ida_kernwin.action_handler_t):
    """Action handler for the run-and-save hotkey."""

    def __init__(self, plugin: "PewoTypesPlugin"):
        ida_kernwin.action_handler_t.__init__(self)
        self.plugin = plugin

    def activate(self, ctx):
        """Execute on hotkey press."""
        try:
            # Access pewo through module to get current value (not import-time binding)
            from .api import public as api_module

            if api_module.pewo is None:
                ida_kernwin.msg(f"[{PLUGIN_NAME}] Error: Plugin not initialized\n")
                return 0

            output_path = api_module.pewo.run_and_save()
            job_count = api_module.pewo.get_job_count()
            ida_kernwin.msg(
                f"[{PLUGIN_NAME}] Ran {job_count} job(s), results saved to: {output_path}\n"
            )
        except Exception as e:
            ida_kernwin.msg(f"[{PLUGIN_NAME}] Error: {e}\n")

        return 1  # Refresh IDA windows

    def update(self, ctx):
        """Check if action should be enabled."""
        return ida_kernwin.AST_ENABLE_ALWAYS


class PewoTypesPlugin(ida_idaapi.plugin_t):
    """Main IDA plugin class."""

    flags = ida_idaapi.PLUGIN_KEEP
    comment = "Hot-reloadable job system for type extraction"
    help = "Run jobs to extract type information. Use Edit > Plugins > Pewo Types for settings."
    wanted_name = PLUGIN_NAME
    wanted_hotkey = ""  # We register our own action for hotkey

    def init(self):
        """Plugin initialization."""
        # Load settings
        self.settings = Settings.load()

        # Ensure jobs directory exists
        ensure_jobs_dir(self.settings.jobs_dir)

        # Initialize core components
        self.registry = JobRegistry()
        self.version_tracker = VersionTracker()
        self.loader = JobLoader(
            jobs_dir=self.settings.jobs_dir,
            registry=self.registry,
            version_tracker=self.version_tracker
        )
        self.runner = JobRunner(self.registry)

        # Initialize public API
        from .api import public as api_module
        api_module.pewo = PewoAPI(
            registry=self.registry,
            runner=self.runner,
            loader=self.loader,
            version_tracker=self.version_tracker,
            settings=self.settings
        )

        # Load initial jobs
        job_count = self.loader.load_initial()

        # Register hotkey action
        self._register_action()

        ida_kernwin.msg(
            f"[{PLUGIN_NAME}] v{PLUGIN_VERSION} initialized. "
            f"Loaded {job_count} job(s). Hotkey: {self.settings.hotkey}\n"
        )

        return ida_idaapi.PLUGIN_KEEP

    def _register_action(self):
        """Register the run-and-save hotkey action."""
        action_name = "pewo:run_and_save"

        # Unregister if already exists
        ida_kernwin.unregister_action(action_name)

        # Create action descriptor
        action_desc = ida_kernwin.action_desc_t(
            action_name,                              # Internal name
            f"{PLUGIN_NAME}: Run Jobs && Save",       # Label (&& escapes &)
            RunAndSaveHandler(self),                  # Handler
            self.settings.hotkey,                     # Shortcut
            "Reload and run all jobs, save results",  # Tooltip
            -1                                        # Icon (-1 = none)
        )

        # Register the action
        if not ida_kernwin.register_action(action_desc):
            ida_kernwin.msg(f"[{PLUGIN_NAME}] Warning: Failed to register action\n")

    def _on_settings_save(self):
        """Called when settings are saved."""
        # Update loader's jobs directory
        self.loader.jobs_dir = self.settings.jobs_dir
        ensure_jobs_dir(self.settings.jobs_dir)

        # Re-register action with new hotkey
        self._register_action()

        # Reload jobs from new directory
        self.loader.reload_all()

    def run(self, arg):
        """Called when plugin is invoked from Edit > Plugins menu."""
        dialog = SettingsDialog(self.settings, on_save=self._on_settings_save)
        dialog.show()

    def term(self):
        """Plugin termination."""
        # Unregister action
        ida_kernwin.unregister_action("pewo:run_and_save")

        # Clear API singleton
        from .api import public as api_module
        api_module.pewo = None

        ida_kernwin.msg(f"[{PLUGIN_NAME}] Terminated\n")


def PLUGIN_ENTRY():
    """Plugin entry point required by IDA."""
    return PewoTypesPlugin()
