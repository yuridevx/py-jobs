# py_jobs - MCP Usage

```python
import sys
jobs = sys.modules['__plugins__py_jobs']

jobs.run_all()                        # Run all jobs
jobs.run_job('imports')               # Run single job
jobs.get_jobs()                       # List job names
jobs.run_and_save()                   # Run + save to file
jobs.set_output_path('C:/out.json')   # Configure output
jobs.set_jobs_dir('C:/my_jobs')       # Configure jobs dir
```

## Available Jobs

- **function_stats**: Function counts
- **imports**: Import analysis
- **strings**: String statistics
