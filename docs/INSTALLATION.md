# Installation

## Requirements
- Python 3.11 or newer
- pip

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

Open http://127.0.0.1:8000. Never commit `.env` files or provider credentials.
