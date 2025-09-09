# Intelligent Data Analysis Assistant

An **AI-powered data assistant** that allows you to:

- Upload and analyze CSV datasets.
- Generate descriptive statistics and summaries.
- Plot correlation heatmaps and histograms.
- Perform NLP analysis (sentiment, summarization) on text.
- Interact with AI (TogetherAI & Hugging Face) to ask questions about your data.
- Train basic ML models automatically and explain feature importance.
- Generate PDF reports summarizing data, analysis, and models.

---

## 🏗️ Project Structure

project_root/
│
├─ backend/
│ ├─ main.py # FastAPI backend app
│ ├─ config/
│ │ └─ settings.py # Environment config
│ ├─ modules/ # Core backend modules
│ └─ services/ # AI, realtime, HuggingFace, TogetherAI services
│
├─ frontend/
│ └─ streamlit_app.py # Streamlit frontend UI
│
├─ models/ # Saved ML models
├─ .env # API keys & secrets
├─ requirements.txt # Python dependencies
└─ README.md # This file

yaml
Copy
Edit

---

## ⚡ Features

### Backend (FastAPI)

- Upload CSV files and maintain session-based storage.
- Generate correlation heatmaps and histograms.
- Integrate with TogetherAI and HuggingFace for NLP and data queries.
- Automatic ML model training (RandomForest) for classification/regression.
- Feature importance explanation for trained models.
- PDF report generation for analysis summaries.

### Frontend (Streamlit)

- Interactive CSV upload and data preview.
- Quick visualizations (correlation, histogram).
- Map plotting for latitude/longitude data.
- Ask AI about your dataset directly via TogetherAI.
- Text sentiment analysis and summarization using Hugging Face.
- Downloadable PDF reports.

---

## 💻 Setup

### 1. Clone repository

```bash
git clone https://github.com/yourusername/intelligent-data-assistant.git
cd intelligent-data-assistant
2. Create a virtual environment
bash
Copy
Edit
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
3. Install dependencies
bash
Copy
Edit
pip install -r requirements.txt
4. Configure environment variables
Create a .env file in the project root:

env
Copy
Edit
TOGETHER_API_KEY=your_togetherai_api_key
HF_API_KEY=your_huggingface_api_key
SECRET_KEY=dev-secret
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
🚀 Running the Application
Start Backend (FastAPI)
bash
Copy
Edit
uvicorn backend.main:app --reload
Backend runs on http://localhost:8000 by default.

Handles data processing, AI calls, ML, visualizations, and reports.

Start Frontend (Streamlit)
bash
Copy
Edit
streamlit run frontend/streamlit_app.py
Frontend runs on http://localhost:8501.

Provides UI for data upload, visualizations, AI questions, and reports.

📊 Usage
Open Streamlit UI.

Upload a CSV dataset.

Explore:

Data Summary → preview rows, columns, missing values.

Visualizations → correlation heatmap, histograms.

Map → automatic latitude/longitude plotting.

AI Queries → ask questions about your data via TogetherAI.

Text Analysis → sentiment and summarization.

Report Generation → generate and download PDF summaries.

🔧 Notes
Backend keeps in-memory sessions; restart clears uploaded data.

ML models are stored in models/ directory.

HuggingFace pipelines and TogetherAI require valid API keys.

Streamlit frontend communicates with FastAPI backend via HTTP requests.

📦 Dependencies
fastapi, uvicorn, pydantic, python-multipart

pandas, numpy, matplotlib, seaborn

streamlit, nltk, requests, reportlab

transformers, torch, scikit-learn, joblib

python-dotenv