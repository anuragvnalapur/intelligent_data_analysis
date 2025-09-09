<<<<<<< HEAD
import sys
import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Add project root to Python path so "backend" can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from backend.modules.query_processing import run_nl_query

st.set_page_config(page_title="Data Query Assistant", layout="wide")
st.title("📊 Data Query Assistant")

# --- File upload ---
uploaded = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])
df = None
if uploaded:
    try:
        if uploaded.name.endswith(".csv"):
            df = pd.read_csv(uploaded)
        else:
            df = pd.read_excel(uploaded)
    except Exception as e:
        st.error(f"❌ Error loading file: {e}")

# --- Display preview + NL interface ---
if df is not None:
    st.subheader("Data Preview")
    st.dataframe(df.head())
    st.caption(f"{df.shape[0]} rows × {df.shape[1]} columns")

    st.subheader("Ask a question about your data")
    user_query = st.text_input("e.g., 'average sales by region', 'top 5 by revenue', 'deaths in June 2020', 'value counts for city'")

    if user_query:
        res = run_nl_query(df, user_query)
        st.caption(res.message)

        # --- Display results ---
        if res.scalar is not None:
            st.metric("Result", f"{res.scalar:,.4g}")

        if res.series is not None:
            # If it's a histogram series, display summary too
            st.dataframe(res.series.to_frame(res.series.name or "value"))

        if res.dataframe is not None:
            st.dataframe(res.dataframe)

        # --- Auto plotting ---
        if res.plot_suggestion:
            st.subheader("📈 Suggested Visualization")
            fig, ax = plt.subplots(figsize=(8, 4))

            # bar/line/hist/heatmap
            if res.plot_suggestion == "bar":
                if res.dataframe is not None and res.dataframe.shape[1] in (2, 3):
                    # Use first column as x (if categorical), second as y
                    df_plot = res.dataframe.copy()
                    x_col = df_plot.columns[0]
                    y_col = df_plot.columns[1]
                    df_plot.set_index(x_col)[y_col].plot(kind="bar", ax=ax)
                    ax.set_xlabel(x_col)
                    ax.set_ylabel(y_col)
                elif res.series is not None:
                    res.series.plot(kind="bar", ax=ax)
                    ax.set_ylabel(res.series.name or "Value")

            elif res.plot_suggestion == "line":
                if res.series is not None:
                    res.series.plot(kind="line", ax=ax)
                    ax.set_ylabel(res.series.name or "Value")
                elif res.dataframe is not None and res.dataframe.shape[1] >= 2:
                    df_plot = res.dataframe.copy()
                    df_plot.set_index(df_plot.columns[0])[df_plot.columns[1]].plot(kind="line", ax=ax)

            elif res.plot_suggestion == "hist" and res.series is not None:
                res.series.plot(kind="hist", ax=ax, bins=20)

            elif res.plot_suggestion == "heatmap" and res.dataframe is not None:
                # If it's already a correlation, just plot it
                mat = res.dataframe
                # Ensure numeric
                try:
                    sns.heatmap(mat, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
                except Exception:
                    sns.heatmap(pd.DataFrame(mat), annot=False, cmap="coolwarm", ax=ax)

            st.pyplot(fig)

else:
    st.info("⬆️ Upload a CSV or Excel file to get started.")
=======
# frontend/streamlit_app.py
import streamlit as st
import requests
import pandas as pd
import io

BACKEND_URL = "http://localhost:8000"  # change if backend hosted elsewhere

st.set_page_config(page_title="Intelligent Data Analysis Assistant", layout="wide")
st.title("Intelligent Data Analysis Assistant")

# ---- Session bootstrap ----
if "session_id" not in st.session_state:
    r = requests.post(f"{BACKEND_URL}/session/new")
    r.raise_for_status()
    st.session_state.session_id = r.json()["session_id"]

st.sidebar.subheader("Session")
st.sidebar.code(st.session_state.session_id)
if st.sidebar.button("New Session"):
    r = requests.post(f"{BACKEND_URL}/session/new")
    st.session_state.session_id = r.json()["session_id"]
    st.experimental_rerun()

# ---- Upload ----
uploaded = st.file_uploader("Upload a CSV", type=["csv"])
df = None
if uploaded is not None:
    files = {"file": (uploaded.name, uploaded.getvalue(), "text/csv")}
    data = {"session_id": st.session_state.session_id}
    r = requests.post(f"{BACKEND_URL}/upload-csv", files=files, data=data)
    if r.ok:
        info = r.json()["summary"]
        st.success(f"Loaded {info['rows']} rows × {info['cols']} cols")
        # Show a small preview locally (no need to fetch from backend)
        df = pd.read_csv(io.BytesIO(uploaded.getvalue()))
        st.dataframe(df.head(20), use_container_width=True)
    else:
        st.error(r.json().get("error", "Upload failed"))

st.markdown("---")
st.header("Quick Actions")

c1, c2 = st.columns(2)

with c1:
    st.subheader("Correlation heatmap")
    if st.button("Show correlation heatmap", disabled=uploaded is None):
        r = requests.post(f"{BACKEND_URL}/plot/corr", data={"session_id": st.session_state.session_id})
        if r.ok:
            st.image(r.content, caption="Correlation heatmap", use_container_width=True)
        else:
            st.error(r.json().get("error", "Plot failed"))

with c2:
    st.subheader("Histogram")
    hist_col = st.text_input("Column name (numeric preferred)")
    if st.button("Show histogram", disabled=uploaded is None or not hist_col):
        r = requests.post(
            f"{BACKEND_URL}/plot/hist",
            data={"session_id": st.session_state.session_id, "column": hist_col},
        )
        if r.ok:
            st.image(r.content, caption=f"Histogram of {hist_col}", use_container_width=True)
        else:
            try:
                st.error(r.json().get("error", "Plot failed"))
            except Exception:
                st.error("Plot failed")

st.markdown("---")
st.header("Map (auto-detect lat/lon)")

# Basic map if the uploaded CSV has latitude/longitude columns
def find_lat_lon_columns(columns):
    cols_lower = {c.lower(): c for c in columns}
    lat_candidates = ["lat", "latitude", "y"]
    lon_candidates = ["lon", "lng", "longitude", "x"]
    lat = next((cols_lower[c] for c in lat_candidates if c in cols_lower), None)
    lon = next((cols_lower[c] for c in lon_candidates if c in cols_lower), None)
    return lat, lon

if df is not None:
    lat_col, lon_col = find_lat_lon_columns(df.columns)
    if lat_col and lon_col:
        st.success(f"Detected coordinates: lat='{lat_col}', lon='{lon_col}'")
        map_df = df[[lat_col, lon_col]].dropna().copy()
        # Coerce to numeric to avoid PyDeck issues
        map_df[lat_col] = pd.to_numeric(map_df[lat_col], errors="coerce")
        map_df[lon_col] = pd.to_numeric(map_df[lon_col], errors="coerce")
        map_df = map_df.dropna()
        if not map_df.empty:
            st.map(map_df.rename(columns={lat_col: "lat", lon_col: "lon"}))
        else:
            st.info("No valid numeric coordinates to plot.")
    else:
        st.info("No latitude/longitude columns detected. (Looking for lat/latitude & lon/lng/longitude)")
else:
    st.caption("Upload a CSV to enable plots and the map.")
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
