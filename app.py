<<<<<<< HEAD
#app.py
=======
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
import streamlit as st
import pandas as pd
from modules.data_processing import load_data, data_summary, clean_data
from modules.ai_integration import together_ai_query, analyze_sentiment, summarize_text
<<<<<<< HEAD
from backend.modules.visualization import (
    plot_correlation,
    plot_histogram,
    plot_bar,
    plot_line,
    plot_correlation_image_bytes,
    plot_histogram_image_bytes,
    plot_bar_image_bytes,
    plot_line_image_bytes,
)

=======
from backend.modules.visualization import plot_correlation, plot_histogram
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
from backend.modules.report_generator import generate_report
from fastapi import FastAPI

app = FastAPI()

<<<<<<< HEAD
=======

>>>>>>> 780149116b29897be6a1daee83a65deb93798652
st.set_page_config(page_title="Intelligent Data Analysis Assistant", layout="wide")

st.title("📊 Intelligent Data Analysis Assistant")
st.write("AI-powered assistant using TogetherAI + Hugging Face")

uploaded_file = st.file_uploader("Upload CSV File", type="csv")

if uploaded_file:
    df = load_data(uploaded_file)
    st.subheader("Data Preview")
    st.dataframe(df.head())

    summary = data_summary(df)
    st.subheader("Data Summary")
    st.json(summary)

    if st.button("Generate Report"):
        file_path = generate_report(summary)
        st.success(f"Report saved as {file_path}")

    st.subheader("Visualizations")
<<<<<<< HEAD

    # Correlation Heatmap
    if st.button("Show Correlation Heatmap"):
        st.pyplot(plot_correlation(df))

    # Histogram
    col = st.selectbox("Select Column for Histogram", df.columns, key="hist_col")
    if st.button("Show Histogram"):
        st.pyplot(plot_histogram(df, col))

    # Bar Plot (X and Y)
    bar_x = st.selectbox("Select X-axis for Bar Plot", df.columns, key="bar_x")
    bar_y = st.selectbox("Select Y-axis for Bar Plot", df.columns, key="bar_y")
    if st.button("Show Bar Plot"):
        st.pyplot(plot_bar(df, bar_x, bar_y))

    # Line Plot (X and Y)
    line_x = st.selectbox("Select X-axis for Line Plot", df.columns, key="line_x")
    line_y = st.selectbox("Select Y-axis for Line Plot", df.columns, key="line_y")
    if st.button("Show Line Plot"):
        st.pyplot(plot_line(df, line_x, line_y))

=======
    if st.button("Show Correlation Heatmap"):
        st.pyplot(plot_correlation(df))

    col = st.selectbox("Select Column for Histogram", df.columns)
    if st.button("Show Histogram"):
        st.pyplot(plot_histogram(df, col))

>>>>>>> 780149116b29897be6a1daee83a65deb93798652
    st.subheader("Ask AI about your data")
    user_query = st.text_area("Type your question")
    if st.button("Ask TogetherAI"):
        answer = together_ai_query(user_query)
        st.write(answer)

st.sidebar.header("Text Analysis")
user_text = st.sidebar.text_area("Enter text")
if st.sidebar.button("Analyze Sentiment"):
    st.sidebar.write(analyze_sentiment(user_text))

if st.sidebar.button("Summarize Text"):
    st.sidebar.write(summarize_text(user_text))
