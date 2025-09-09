import io
import matplotlib
matplotlib.use("Agg")  # headless backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

sns.set_style("whitegrid")


def _fig_to_png_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=144, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


# --------- Streamlit plotting functions (return fig) ---------

def plot_correlation(df: pd.DataFrame):
    corr = df.corr(numeric_only=True)
    if corr.size == 0:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.axis("off")
        ax.text(0.5, 0.5, "No numeric columns to correlate.", ha="center", va="center")
        return fig

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set_title("Correlation Heatmap")
    return fig


def plot_histogram(df: pd.DataFrame, column: str):
    series = df[column].dropna()
    coerced = pd.to_numeric(series, errors="coerce").dropna()
    if coerced.empty:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.axis("off")
        ax.text(0.5, 0.5, f"Column '{column}' is not numeric.", ha="center", va="center")
        return fig

    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(coerced, kde=True, ax=ax)
    ax.set_title(f"Histogram of {column}")
    ax.set_xlabel(column)
    return fig


def plot_bar(df: pd.DataFrame, x: str, y: str):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=df, x=x, y=y, ax=ax)
    ax.set_title(f"Bar Plot: {y} vs {x}")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    return fig


def plot_line(df: pd.DataFrame, x: str, y: str):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.lineplot(data=df, x=x, y=y, marker="o", ax=ax)
    ax.set_title(f"Line Plot: {y} vs {x}")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    return fig


# --------- Wrappers for FastAPI (return PNG bytes) ---------

def plot_correlation_image_bytes(df: pd.DataFrame) -> bytes:
    fig = plot_correlation(df)
    return _fig_to_png_bytes(fig)

def plot_histogram_image_bytes(df: pd.DataFrame, column: str) -> bytes:
    fig = plot_histogram(df, column)
    return _fig_to_png_bytes(fig)

def plot_bar_image_bytes(df: pd.DataFrame, x: str, y: str) -> bytes:
    fig = plot_bar(df, x, y)
    return _fig_to_png_bytes(fig)

def plot_line_image_bytes(df: pd.DataFrame, x: str, y: str) -> bytes:
    fig = plot_line(df, x, y)
    return _fig_to_png_bytes(fig)
