# backend/services/realtime_data_service.py
import requests
import pandas as pd

def fetch_json_to_df(url: str, timeout: int = 10) -> pd.DataFrame:
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    j = r.json()
    # try to normalize typical shapes
    if isinstance(j, dict) and ("data" in j and isinstance(j["data"], list)):
        j = j["data"]
    return pd.json_normalize(j)
