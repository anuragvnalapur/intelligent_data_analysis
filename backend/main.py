# backend/main.py
from fastapi import FastAPI, UploadFile, Form, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
import pandas as pd
import uuid
from io import BytesIO

<<<<<<< HEAD
from backend.modules.visualization import (
=======
from modules.visualization import (
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
    plot_correlation_image_bytes,
    plot_histogram_image_bytes,
)

app = FastAPI(title="Intelligent Data Analysis Assistant - Backend")

# Allow Streamlit to talk to FastAPI (relax for local dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# In-memory session store (simple & stateless between restarts)
DATAFRAME_STORE: dict[str, pd.DataFrame | None] = {}

# ---- Sessions ----

@app.post("/session/new")
def session_new():
    sid = str(uuid.uuid4())
    DATAFRAME_STORE[sid] = None
    return {"session_id": sid}

# ---- Upload ----

@app.post("/upload-csv")
async def upload_csv(session_id: str = Form(...), file: UploadFile = File(...)):
    if session_id not in DATAFRAME_STORE:
        return JSONResponse({"error": "Invalid session_id"}, status_code=400)
    try:
        # Use pandas to read directly from the uploaded file stream
        df = pd.read_csv(file.file)
        DATAFRAME_STORE[session_id] = df

        # lightweight summary for the UI
        summary = {
            "rows": int(df.shape[0]),
            "cols": int(df.shape[1]),
            "columns": df.columns.tolist(),
        }
        return {"message": "ok", "summary": summary}
    except Exception as e:
        return JSONResponse({"error": f"Failed to read CSV: {e}"}, status_code=500)

# ---- Plots ----

@app.post("/plot/corr")
def plot_corr(session_id: str = Form(...)):
    df = DATAFRAME_STORE.get(session_id)
    if df is None:
        return JSONResponse({"error": "No data for this session. Upload CSV first."}, status_code=400)

    img_bytes = plot_correlation_image_bytes(df)
    return StreamingResponse(BytesIO(img_bytes), media_type="image/png")

@app.post("/plot/hist")
def plot_hist(session_id: str = Form(...), column: str = Form(...)):
    df = DATAFRAME_STORE.get(session_id)
    if df is None:
        return JSONResponse({"error": "No data for this session. Upload CSV first."}, status_code=400)
    if column not in df.columns:
        return JSONResponse({"error": f"Column '{column}' not found."}, status_code=400)

    img_bytes = plot_histogram_image_bytes(df, column)
    return StreamingResponse(BytesIO(img_bytes), media_type="image/png")
