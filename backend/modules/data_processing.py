# backend/modules/data_processing.py
import pandas as pd
import io
from typing import Dict, Any

def read_csv_bytes(b: bytes) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(b))

def data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    return {
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "head": df.head(5).to_dict(orient="records")
    }

def detect_column_types(df: pd.DataFrame):
    types = {}
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            types[c] = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(df[c]):
            types[c] = "datetime"
        else:
            types[c] = "text_or_categorical"
    return types
