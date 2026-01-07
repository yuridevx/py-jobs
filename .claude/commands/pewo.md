# Jobs Plugin - MCP Usage

```python
import sys
jobs = sys.modules['__plugins__pewo_types_loader']

jobs.run_all()                        # Run all jobs, return dict
jobs.run_job('imports')               # Run single job
jobs.get_jobs()                       # List job names
jobs.run_and_save()                   # Run + save to file
jobs.set_output_path('C:/out.json')   # Configure output path
jobs.set_jobs_dir('C:/my_jobs')       # Configure jobs directory
```

## Available Jobs

- **function_stats**: Function counts (total, named, library, thunks)
- **imports**: Import analysis by module
- **strings**: String statistics
