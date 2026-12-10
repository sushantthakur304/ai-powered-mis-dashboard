# AI-Powered MIS Dashboard for Business Decision-Making

**BCA Major Project | Amity University Online | Student: Sushant Thakur**

A locally runnable Streamlit prototype for structured sales MIS reporting. It supports CSV/Excel ingestion, schema inspection, non-destructive data cleaning, schema-aware KPIs, interactive Plotly visualizations, date/category/region filters, deterministic statistical anomaly flags, natural-language summaries grounded in calculated metrics, SQLite persistence, and data exports.

> **Academic integrity:** `data/sample_sales.csv` is simulated demonstration data only. It is not company data or survey data. Primary questionnaire fieldwork remains pending Project Guide approval; no respondent responses are fabricated.

## Run on Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python generate_sample.py
python -m pytest tests -v
streamlit run app.py
```

Open `http://localhost:8501`.

## Main workflow

1. Click **Load Simulated Demo Dataset** (the app generates the CSV if it is not present) or upload CSV/XLSX.
2. Inspect columns, missing values and duplicates.
3. Clean a working copy while preserving the raw input.
4. Calculate available KPIs (revenue, orders, quantity, AOV, monthly trends).
5. Filter by date, category and region.
6. Review statistical anomaly flags and grounded explanatory notes.
7. Persist dataset metadata, cleaning audit, records and KPI snapshots in SQLite.
8. Export cleaned data and summaries.

## Architecture

- `app.py`: Streamlit interface and workflow orchestration
- `modules/data_upload.py`: CSV/XLSX ingestion and validation
- `modules/data_cleaning.py`: non-destructive cleaning and audit
- `modules/analytics.py`: KPI computation, filters and trend analysis
- `modules/ai_assistant.py`: deterministic, data-grounded statistical observations
- `modules/database.py` + `database/schema.sql`: SQLite persistence
- `modules/exports.py`: export helpers
- `tests/`: automated backend tests

## AI transparency and limitations

The assistant uses deterministic statistical methods (including z-score/IQR anomaly detection and calculated KPI comparisons); it is not a general-purpose generative LLM and does not infer causality. An optional LLM integration is not enabled in this baseline. Human verification is required before acting on any observation.

Authentication, role-based access, production hosting, live ERP integration and enterprise security hardening are outside this academic prototype. Survey fieldwork is not implemented until guide approval.

## Testing and evidence

Run `python -m pytest tests -v`. Backend test output and the test execution report are in `reports/`. UI screenshots must be captured from an actual running app before being treated as runtime evidence; any static preview is labelled accordingly.
 Here is the public link : https://ai-powered-mis-dashboard-nzgdalwraw2rnjurpr9uva.streamlit.app/