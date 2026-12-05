# Week 8 Assignment — Business Operations Agent

A runnable educational implementation of the four capstone tasks.

## Requirements
- Python 3.12+
- Node.js 18+ (only for the optional React UI)

## Quick start (Windows PowerShell)
```powershell
cd Task1_Agent_Core_Memory
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Run the guarded agent:
```powershell
cd ..\Task2_Guardrails
pip install -r requirements.txt
python main.py
```

Run Task 3 API:
```powershell
cd ..\Task3_Approval_Audit_Cost
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

Run tests in each task folder:
```powershell
pytest -q
```

Run the UI (in a second terminal):
```powershell
cd Task4_Demo_UI\frontend
npm install
npm run dev
```

## Architecture
- Task 1: tool registry, bounded agent loop, safe calculator, SQLite sales, sliding-window memory and persisted semantic-style memory.
- Task 2: input/output checks, PII masking, injection detection, poisoned-document demonstration and blocked-event logging.
- Task 3: FastAPI approval workflow, SQLite audit trail, run limits, token budget and approval-gated send/update actions.
- Task 4: small React interface for goals, steps and pending-action decisions.

The agent is deterministic and uses mock tools; it does not call an external LLM or send real emails. `draft_email` only creates a mock draft. Task 3 demonstrates approval gates using a simulated send action. This keeps the project safe and easy to run offline.
