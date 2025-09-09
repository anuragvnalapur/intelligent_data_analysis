<<<<<<< HEAD
=======
# modules/data_processing.py
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
import pandas as pd
import numpy as np

def load_data(file):
    return pd.read_csv(file)

def data_summary(df):
    return {
        "shape": df.shape,
        "columns": list(df.columns),
        "missing_values": df.isnull().sum().to_dict(),
        "data_types": df.dtypes.to_dict()
    }

def clean_data(df):
    return df.dropna()

def correlation_matrix(df):
    return df.corr(numeric_only=True)
