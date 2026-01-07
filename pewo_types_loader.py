"""
Pewo Types Plugin Loader for IDA Pro

Copy this file to your IDA plugins directory:
  - Windows: %APPDATA%/Hex-Rays/IDA Pro/plugins/
  - Linux: ~/.idapro/plugins/
  - macOS: ~/Library/Application Support/IDA Pro/plugins/

Then edit PLUGIN_PATH below to point to your ida-pewo-types directory.
"""
import sys
from pathlib import Path

# ============================================================================
# CONFIGURATION: Auto-configured by install.ps1, or set manually
# ============================================================================
PLUGIN_PATH = Path(r"S:\ida\ida-pewo-types")  # Updated by install.ps1
# ============================================================================


def PLUGIN_ENTRY():
    """Plugin entry point - loads the actual plugin."""
    # Add plugin directory to path if not already there
    plugin_str = str(PLUGIN_PATH)
    if plugin_str not in sys.path:
        sys.path.insert(0, plugin_str)

    # Import and return the actual plugin
    from plugin.pewo_types import PLUGIN_ENTRY as _PLUGIN_ENTRY
    return _PLUGIN_ENTRY()
