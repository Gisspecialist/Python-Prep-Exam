# Python Professional Exam Centre

Cloud-deployable Streamlit conversion of the supplied Tkinter quiz application, populated with 500 source-based multiple-choice questions from the supplied Tutorials Point 2017 Python book.

## Included features
- 500 A/B/C/D multiple-choice questions with explanations
- Previous and Next navigation
- All-question overview showing answered/unanswered status
- Change A/B/C/D selections directly from the overview table
- Direct go-to any question
- Candidate progress and final scoring
- Post-submit answer review with explanations
- PDF and CSV result downloads
- Study/answer-key view
- Updated desktop Tkinter version with Previous, Next and Overview/Go-To
- Dockerfile and Procfile for cloud hosting

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Streamlit Community Cloud
1. Upload this folder to a GitHub repository.
2. Create a new Streamlit app from the repository.
3. Set the main file to `streamlit_app.py`.
4. Deploy. No secrets are required.

## Other cloud hosts
Use the included Dockerfile (port 8501) or the Procfile on hosts that provide `$PORT`.

## Source note
The bank follows the attached 2017 Tutorials Point text. The book contains Python 2-era syntax, functions, and libraries in several chapters; the exam intentionally reflects the source instead of silently modernizing it.
