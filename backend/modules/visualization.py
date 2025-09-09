<<<<<<< HEAD
import io
import matplotlib
matplotlib.use("Agg")  # headless backend
=======
# backend/modules/visualization.py
import io
import matplotlib
matplotlib.use("Agg")  # headless backend for servers/threads
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

sns.set_style("whitegrid")

<<<<<<< HEAD

=======
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
def _fig_to_png_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=144, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()

<<<<<<< HEAD

# --------- Streamlit plotting functions (return fig) ---------

def plot_correlation(df: pd.DataFrame):
    corr = df.corr(numeric_only=True)
=======
def plot_correlation_image_bytes(df: pd.DataFrame) -> bytes:
    # numeric_only avoids errors when non-numeric columns present
    corr = df.corr(numeric_only=True)
    # guard: empty correlation (e.g., no numeric columns)
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
    if corr.size == 0:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.axis("off")
        ax.text(0.5, 0.5, "No numeric columns to correlate.", ha="center", va="center")
<<<<<<< HEAD
        return fig
=======
        return _fig_to_png_bytes(fig)
>>>>>>> 780149116b29897be6a1daee83a65deb93798652

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set_title("Correlation Heatmap")
<<<<<<< HEAD
    return fig


def plot_histogram(df: pd.DataFrame, column: str):
    series = df[column].dropna()
=======
    return _fig_to_png_bytes(fig)

def plot_histogram_image_bytes(df: pd.DataFrame, column: str) -> bytes:
    series = df[column].dropna()
    # Try to coerce to numeric (gracefully ignore non-numeric rows)
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
    coerced = pd.to_numeric(series, errors="coerce").dropna()
    if coerced.empty:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.axis("off")
        ax.text(0.5, 0.5, f"Column '{column}' is not numeric.", ha="center", va="center")
<<<<<<< HEAD
        return fig
=======
        return _fig_to_png_bytes(fig)
>>>>>>> 780149116b29897be6a1daee83a65deb93798652

    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(coerced, kde=True, ax=ax)
    ax.set_title(f"Histogram of {column}")
    ax.set_xlabel(column)
<<<<<<< HEAD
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
=======
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
    return _fig_to_png_bytes(fig)
