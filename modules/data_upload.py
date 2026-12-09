from pathlib import Path
import pandas as pd

class DataUploadError(ValueError):
    """Raised when a dataset cannot be safely loaded."""

SUPPORTED = {'.csv', '.xlsx', '.xls'}

def load_dataset(source, filename: str | None = None) -> pd.DataFrame:
    name = filename or getattr(source, 'name', 'upload.csv')
    suffix = Path(name).suffix.lower()
    if suffix not in SUPPORTED:
        raise DataUploadError(f"Unsupported file type: {suffix or 'unknown'}")
    try:
        if suffix == '.csv':
            try:
                df = pd.read_csv(source, encoding='utf-8-sig')
            except UnicodeDecodeError:
                if hasattr(source, 'seek'): source.seek(0)
                df = pd.read_csv(source, encoding='latin-1')
        else:
            df = pd.read_excel(source)
    except Exception as exc:
        raise DataUploadError(f"Could not read {name}: {exc}") from exc
    if df.empty or len(df.columns) == 0:
        raise DataUploadError('The uploaded file contains no tabular data.')
    df.columns = [str(c).strip() for c in df.columns]
    if any(not c for c in df.columns):
        raise DataUploadError('Column names must not be blank.')
    return df
