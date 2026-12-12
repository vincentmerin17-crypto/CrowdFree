# Crowd-Free

A beginner-friendly queue management and waiting-time prediction prototype.

## Requirements
- Python 3
- VS Code

## Run
Open this folder in VS Code, then open Terminal and run:

```bash
py -m pip install -r requirements.txt
py app.py
```

If `py` is not recognized, use `python` instead. Open http://127.0.0.1:5000.

The prototype uses manually generated queue data in SQLite. Waiting-time estimates and counter recommendations are rule-based, not a trained AI model or live sensor system.
