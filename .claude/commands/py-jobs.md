# py_jobs - MCP Usage

Hot-reloadable job system for extracting data from IDA databases.

## API

```python
import sys
jobs = sys.modules['__plugins__py_jobs']

jobs.run_all()                        # Run all jobs, returns dict
jobs.run_job('imports')               # Run single job by name
jobs.get_jobs()                       # List available job names
jobs.run_and_save()                   # Run all + save to file
jobs.set_output_path('C:/out.json')   # Set output file path
jobs.set_jobs_dir('C:/custom_jobs')   # Set jobs directory
```

## Execution Flow

```
run_all() / run_job()
        |
        v
JobLoader.reload_all()
  - Clears registry
  - Discovers *.py in jobs_dir (excludes _*.py, __init__.py)
  - Loads each module, extracts job callable
  - Registers DynamicJob(name, runner)
        |
        v
JobRunner.run_all()
  - Executes job.run() for each job
  - Returns {job_name: result_dict, ...}
```

## Writing Jobs

Jobs live in `jobs/` directory. Detection priority:

### 1. Module-level `run()` function
```python
# jobs/my_job.py
def run() -> dict:
    """Name defaults to filename: 'my_job'"""
    return {"key": "value"}
```

### 2. Custom name via attribute
```python
name = "imports"  # Override job name

def run() -> dict:
    return {"total": 100}
```

### 3. Class with `run()` method
```python
class StatsJob:
    name = "stats"
    def run(self) -> dict:
        return {"stats": [1, 2, 3]}
```

### 4. Functions named `run_*` or `*_job`
```python
def run_analysis() -> dict:
    return {"type": "analysis"}
```

## Result Format

```python
# run_all() returns:
{
    "function_stats": {
        "total_functions": 212595,
        "named_functions": 18288,
        "library_functions": 18909
    },
    "imports": {
        "total_modules": 33,
        "total_imports": 627,
        "imports_by_module": {"KERNEL32": {"count": 196, "functions": [...]}}
    },
    "strings": {
        "total_strings": 40098,
        "interesting_strings": [...]
    }
}

# Errors captured as:
{
    "failing_job": {
        "error": "division by zero",
        "error_type": "ZeroDivisionError"
    }
}
```