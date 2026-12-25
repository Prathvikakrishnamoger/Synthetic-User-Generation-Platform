# SLURP: Synthetic User Generation for Product Feedback

Test a feature or offer on synthetic customers before launching it.

**Presented by:** Prathvika Krishna Moger · **Mentor:** Amrita A.

![SLURP report screen](docs/report.png)

## What it does
1. You enter a feature
2. Synthetic users are created (student, professional, business owner, homemaker, retiree)
3. Each user recalls their past replies
4. The interaction is simulated
5. Feedback is generated (Google Gemini)
6. Replies are rated and analysed
7. User memory is updated
8. You view the report and download CSV or JSON

**Tools:** Python, Streamlit, Google Gemini API, Pandas, SQLite, JSON

## Run it (VS Code)
You need Python 3.10 or newer. Open this folder in VS Code, then open a terminal.

Windows:

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m streamlit run app.py

macOS / Linux:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python -m streamlit run app.py

The app opens at http://localhost:8501.

## Demo mode and AI mode
- **Without a key:** demo mode. Replies come from simple keyword rules, not AI.
- **With a key:** create one in Google AI Studio, copy `.env.example` to `.env`, and set
  `GEMINI_API_KEY`. Never commit `.env`.

## Put it online (Streamlit Community Cloud)
1. Sign in at https://share.streamlit.io with GitHub.
2. Create an app, choose this repository and `app.py`.
3. For AI mode, add `GEMINI_API_KEY = "your-key"` under the app's Secrets.
   Anyone who can open the app then uses your quota.

On the hosted app, saved users and history are shared by all visitors and can be lost on restart.

## Project layout
    app.py               Streamlit UI
    slurp/personas.py    Persona generator
    slurp/engine.py      Simulation engine
    slurp/responders.py  Gemini and demo replies
    slurp/storage.py     SQLite storage and user memory
    slurp/analysis.py    Ratings and patterns
    tests/               Automated tests (run: python -m pytest)

## Limitations
Synthetic feedback supports real-user research; it does not replace it.
Answers have not yet been validated against real survey responses.
