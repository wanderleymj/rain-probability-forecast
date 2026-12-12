# ML Pipeline & Inference Service

Data processing, model training, and FastAPI inference service for hourly rain probability estimation.

## Local Setup

1. Navigate to the `ml-pipeline` directory:

   ```bash
   cd ml-pipeline

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # Linux / macOS / Git Bash:
   source .venv/Scripts/activate

3. Install dependencies:

   ```bash
   python -m pip install -e ".[dev]"

4. Run the API Locally:

   ```bash
   uvicorn src.main:app --reload

   ```

   Verify the service is running by visiting http://localhost:8000/health (expected response: {"status": "ok"}).