# StudyFlow AI

An automated lecture and syllabus assistant built with Python, Streamlit, Pydantic, and the Google Gemini API.

## Run locally

```powershell
cd "C:\Users\ajink\OneDrive\Documentos\studyflow-ai"
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace `your_google_ai_studio_api_key_here` with a Gemini API key.

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Main flow

1. Upload a PDF/TXT or paste raw study text.
2. Choose a preparation window and daily study time.
3. Generate the summary, deadlines, flashcards, and study plan.
4. Download the generated schedule as CSV.
