"""
py_jobs - Hot-reloadable job system for IDA Pro 9+
"""
import ida_idaapi
import ida_kernwin

from .api import pewo
from .ui.settings import SettingsDialog

PLUGIN_NAME = "py_jobs"
PLUGIN_VERSION = "1.0.0"


class RunAndSaveHandler(ida_kernwin.action_handler_t):
    def __init__(self):
        ida_kernwin.action_handler_t.__init__(self)

    def activate(self, ctx):
        try:
            output_path = pewo.run_and_save()
            job_count = pewo.get_job_count()
            ida_kernwin.msg(f"[{PLUGIN_NAME}] {job_count} job(s) -> {output_path}\n")
        except Exception as e:
            ida_kernwin.msg(f"[{PLUGIN_NAME}] Error: {e}\n")
        return 1

    def update(self, ctx):
        return ida_kernwin.AST_ENABLE_ALWAYS


class PyJobsPlugin(ida_idaapi.plugin_t):
    flags = ida_idaapi.PLUGIN_KEEP
    comment = "Hot-reloadable job system"
    help = "Run jobs to extract data. Edit > Plugins > py_jobs for settings."
    wanted_name = PLUGIN_NAME
    wanted_hotkey = ""

    def init(self):
        self._register_action()
        ida_kernwin.msg(f"[{PLUGIN_NAME}] v{PLUGIN_VERSION} - {pewo.get_job_count()} job(s)\n")
        return ida_idaapi.PLUGIN_KEEP

    def _register_action(self):
        action_name = "py_jobs:run"
        ida_kernwin.unregister_action(action_name)
        action_desc = ida_kernwin.action_desc_t(
            action_name,
            f"{PLUGIN_NAME}: Run && Save",
            RunAndSaveHandler(),
            pewo.hotkey,
            "Run all jobs, save results",
            -1
        )
        ida_kernwin.register_action(action_desc)

    def _on_settings_save(self):
        self._register_action()

    def run(self, arg):
        dialog = SettingsDialog(pewo._settings, on_save=self._on_settings_save)
        dialog.show()

    def term(self):
        ida_kernwin.unregister_action("py_jobs:run")


def PLUGIN_ENTRY():
    return PyJobsPlugin()
