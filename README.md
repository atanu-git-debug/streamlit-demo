# Electricity Billing & Consumption Analysis

## Setup

```bash
python -m venv venv
```

Activate the environment:

Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

macOS / Linux:
```bash
source venv/bin/activate
```

Install dependencies and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

- `app.py`: Streamlit user interface.
- `billing.py`: Bill calculation and usage categorization.
- `database.py`: SQLite database operations.
- `data_utils.py`: Pandas data processing, summaries, category distribution and CSV export.
- `electricity.db`: Created automatically on first run.

## Persistence

Billing records are stored in `electricity.db` in the project directory.
They remain available after closing or restarting the Streamlit application.
Back up this file to preserve the records.
