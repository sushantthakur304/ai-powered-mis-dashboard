# Software Test Execution Report

**Project:** AI-Powered MIS Dashboard for Business Decision-Making  
**Student:** Sushant Thakur  
**Execution date:** 09 December 2026  
**Environment:** Linux x86_64; Python 3.13.5; pytest 9.0.2

## Result

**12 passed, 0 failed, 0 skipped.** The backend test suite completed in 0.28 seconds during the local verification run.

## Test cases

| ID | Test | Result |
|---|---|---|
| TC-01 | CSV ingestion | PASS |
| TC-02 | Excel ingestion | PASS |
| TC-03 | Unsupported file extension rejection | PASS |
| TC-04 | Empty CSV detection | PASS |
| TC-05 | Non-destructive cleaning and duplicate removal | PASS |
| TC-06 | KPI formula verification | PASS |
| TC-07 | Missing-column safeguard | PASS |
| TC-08 | Date/category filters | PASS |
| TC-09 | Statistical anomaly detection | PASS |
| TC-10 | SQLite persistence and regional GROUP BY | PASS |
| TC-11 | CSV/XLSX/Markdown exports | PASS |
| TC-12 | Deterministic insight method and output | PASS |

## Important boundary

This run verifies backend functions only. Streamlit is listed in requirements.txt but was not installed in this environment, so the live Streamlit browser interface was not launched or manually tested. The browser-rendered dashboard design preview is not a runtime screenshot of Streamlit.

## Reproduction

    python -m pip install -r requirements.txt
    python -m pytest tests -v
    streamlit run app.py

## Data integrity

The sample dataset is simulated demonstration data, not company data and not questionnaire responses. Primary research remains pending Project Guide approval; no survey results are fabricated.
