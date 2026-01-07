"""
py_jobs - Hot-reloadable job system for IDA Pro

Symlink or copy this file to your IDA plugins directory:
  - Windows: %APPDATA%/Hex-Rays/IDA Pro/plugins/
  - Linux: ~/.idapro/plugins/
  - macOS: ~/Library/Application Support/IDA Pro/plugins/

Usage:
    import sys
    jobs = sys.modules['__plugins__py_jobs']

    jobs.run_all()                        # Run all jobs
    jobs.run_job('imports')               # Run single job
    jobs.get_jobs()                       # List jobs
    jobs.set_output_path('C:/out.json')   # Configure output
    jobs.set_jobs_dir('C:/my_jobs')       # Configure jobs dir
"""
import sys
from pathlib import Path

# Auto-detect plugin path (resolves symlinks)
PLUGIN_PATH = Path(__file__).resolve().parent

# Add plugin directory to path
_plugin_str = str(PLUGIN_PATH)
if _plugin_str not in sys.path:
    sys.path.insert(0, _plugin_str)

# Import and expose API
from plugin.api import pewo

# Convenience exports
run_all = pewo.run_all
run_job = pewo.run_job
run_and_save = pewo.run_and_save
get_jobs = pewo.get_jobs
reload = pewo.reload
set_output_path = pewo.set_output_path
set_jobs_dir = pewo.set_jobs_dir


def PLUGIN_ENTRY():
    """Plugin entry point for IDA."""
    from plugin.py_jobs import PLUGIN_ENTRY as _PLUGIN_ENTRY
    return _PLUGIN_ENTRY()
