# Pewo Types - IDA MCP Usage

Use this command to interact with the Pewo Types plugin through IDA Pro MCP.

## Initialize Plugin

First, initialize the plugin if not already done:

```python
import sys

loader = sys.modules['__plugins__pewo_types_loader']
plugin = loader.PLUGIN_ENTRY()
plugin.init()

api = sys.modules['plugin.api.public']
pewo = api.pewo
```

## Available Operations

### List Jobs
```python
pewo.get_jobs()  # Returns: ['function_stats', 'imports', 'strings']
```

### Run All Jobs
```python
results = pewo.run_all()  # Returns dict with all job results
```

### Run Single Job
```python
result = pewo.run_job("function_stats")
```

### Run and Save to File
```python
output_path = pewo.run_and_save()  # Saves JSON to configured path
```

### Hot-Reload After Code Changes
```python
import ida_idaapi

ida_idaapi.require("plugin.core.registry")
ida_idaapi.require("plugin.core.loader")
ida_idaapi.require("plugin.core.runner")
ida_idaapi.require("plugin.core.version")
ida_idaapi.require("plugin.api.public")
ida_idaapi.require("plugin.pewo_types")

# Reinitialize
loader = sys.modules['__plugins__pewo_types_loader']
plugin = loader.PLUGIN_ENTRY()
plugin.init()
```

## Job Output Examples

### function_stats
- total_functions, named_functions, auto_named_functions
- library_functions, thunk_functions

### imports
- total_modules, total_imports
- imports_by_module (with function lists per DLL)

### strings
- total_strings, ascii_count, wide_count
- interesting_strings, sample_ascii, sample_wide

## Instructions

When the user asks to run pewo jobs or interact with the plugin:

1. Use `mcp__ida-pro-mcp__py_eval` to execute Python code in IDA
2. Initialize the plugin if `pewo` is None
3. Run the requested operation
4. Display results in a readable format

Always check if the plugin is initialized before running operations.
