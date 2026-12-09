import pandas as pd
import numpy as np

TEXT_NULLS = {'', 'na', 'n/a', 'null', 'none', 'nan'}

def profile_data(df: pd.DataFrame) -> dict:
    return {
        'rows': int(len(df)), 'columns': int(len(df.columns)),
        'missing_cells': int(df.isna().sum().sum()),
        'duplicate_rows': int(df.duplicated().sum()),
        'column_types': {str(k): str(v) for k, v in df.dtypes.items()},
        'missing_by_column': {str(k): int(v) for k, v in df.isna().sum().items()},
    }

def clean_dataset(raw_df: pd.DataFrame, numeric_strategy='median', text_strategy='mode'):
    """Return a cleaned copy and an audit log; raw_df is never modified."""
    df = raw_df.copy(deep=True)
    before = profile_data(df)
    actions = []
    for col in df.select_dtypes(include=['object']).columns:
        s = df[col].astype('string').str.strip()
        s = s.mask(s.str.lower().isin(TEXT_NULLS))
        changed = int((s.fillna('') != df[col].astype('string').fillna('')).sum())
        df[col] = s
        if changed: actions.append(f"Trimmed/normalized {changed} text values in '{col}'.")
    for col in df.columns:
        if 'date' in col.lower():
            parsed = pd.to_datetime(df[col], errors='coerce')
            newly_invalid = int(parsed.isna().sum() - df[col].isna().sum())
            df[col] = parsed
            if newly_invalid: actions.append(f"Marked {newly_invalid} invalid date values as missing in '{col}'.")
    for col in df.columns:
        if any(token in col.lower() for token in ['revenue','sales','quantity','profit','amount','price']):
            if df[col].dtype == object or str(df[col].dtype).startswith('string'):
                cleaned = df[col].astype('string').str.replace(r'[^0-9.\-]', '', regex=True)
                numeric = pd.to_numeric(cleaned, errors='coerce')
                if numeric.notna().any(): df[col] = numeric
    dupes = int(df.duplicated().sum())
    if dupes:
        df = df.drop_duplicates().reset_index(drop=True)
        actions.append(f'Removed {dupes} exact duplicate rows.')
    for col in df.columns:
        if not df[col].isna().any(): continue
        if pd.api.types.is_numeric_dtype(df[col]):
            fill = df[col].median() if numeric_strategy == 'median' else df[col].mean()
            if pd.notna(fill):
                n = int(df[col].isna().sum()); df[col] = df[col].fillna(fill)
                actions.append(f"Imputed {n} missing values in '{col}' using {numeric_strategy}.")
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            actions.append(f"Left {int(df[col].isna().sum())} missing date values in '{col}' unchanged.")
        else:
            mode = df[col].mode(dropna=True)
            if len(mode):
                n = int(df[col].isna().sum()); df[col] = df[col].fillna(mode.iloc[0])
                actions.append(f"Imputed {n} missing values in '{col}' using mode.")
    after = profile_data(df)
    return df, {'before': before, 'after': after, 'actions': actions}
