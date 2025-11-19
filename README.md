# University Backend

This repository now includes a FastAPI backend service that follows the "Ubuntu 后端技术规格" requirements.

## Project layout

```
backend/
  app/
    __init__.py
    auth.py
    config.py
    file_routes.py
    main.py
    shell_executor.py
    workspace.py
    ws_handler.py
  requirements.txt
```

## Running locally (root)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
sudo uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Using `sudo` makes the uvicorn process run as `root`, matching the requirements. In production you can create a `systemd` service that starts uvicorn with `User=root`.
