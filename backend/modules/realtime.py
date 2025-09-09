# backend/modules/realtime.py
import pandas as pd
import requests

def fetch_json_to_df(url: str) -> pd.DataFrame:
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    j = r.json()
    # try to normalize
    if isinstance(j, dict) and "data" in j:
        j = j["data"]
    return pd.json_normalize(j)
