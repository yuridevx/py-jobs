# Jobs Plugin - MCP Usage

Access the plugin via the loader module:

```python
import sys
jobs = sys.modules['__plugins__pewo_types_loader']

jobs.run_all()              # Run all jobs, return dict
jobs.run_job('imports')     # Run single job
jobs.get_jobs()             # List job names
jobs.run_and_save()         # Run + save to configured path

# Full API
jobs.pewo.output_path       # Get/set output path
jobs.pewo.jobs_dir          # Get/set jobs directory
jobs.pewo.hotkey            # Get current hotkey
```

## Available Jobs

- **function_stats**: Function counts (total, named, library, thunks)
- **imports**: Import analysis by module
- **strings**: String statistics

## Instructions

When user asks to run jobs:
1. Use `mcp__ida-pro-mcp__py_eval` to execute Python
2. Access via `sys.modules['__plugins__pewo_types_loader']`
3. Call the appropriate function
4. Display results
