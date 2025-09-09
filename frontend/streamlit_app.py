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
