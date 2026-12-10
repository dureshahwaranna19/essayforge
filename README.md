# EssayForge — Personal CSS/CCE Writing Academy

A Streamlit application for essay practice, AI feedback, study planning, knowledge capture and progress tracking.

## Features included in this starter

- Dashboard and one-hour daily routine
- 7/14/30/60/90-day study-plan generator
- Topic library with built-in prompts and Groq-generated topics
- AI examiner for introductions, thesis statements, outlines, paragraphs and essays
- Writing laboratory with Socratic coaching
- Knowledge/evidence bank
- Current-affairs reading notes
- Examination submission workspace
- Progress analytics
- Personal mistake notebook
- Optional Supabase cloud persistence; SQLite fallback for local development

> AI scores are internal training estimates, not official FPSC/SPSC marks. Verify all statistics and citations independently.

## 1. Requirements

- Python 3.10+
- Git
- Groq API key: https://console.groq.com/keys
- Optional Supabase project: https://supabase.com/

## 2. Run locally

```bash
git clone https://github.com/YOUR-USERNAME/essayforge.git
cd essayforge

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and enter your credentials. Do not commit this file.

Run:

```bash
streamlit run app.py
```

The app runs locally at http://localhost:8501.

## 3. Groq configuration

Create an API key at https://console.groq.com/keys.

Default model in this project: `openai/gpt-oss-120b`. Check the current model catalogue and your account's rate limits at https://console.groq.com/docs/models.

Set:

```toml
GROQ_API_KEY = "your-key"
GROQ_MODEL = "openai/gpt-oss-120b"
```

If the model is unavailable to your account, select an active model shown in your Groq console.

## 4. Optional Supabase persistence

The app uses local SQLite if Supabase credentials are absent. SQLite is suitable for local testing, but cloud app filesystems should not be treated as durable storage.

For persistent cloud records:

1. Create a Supabase project.
2. Open SQL Editor.
3. Run `database_schema.sql`.
4. In Supabase project settings, copy the project URL and a server-side secret/service-role key.
5. Add `SUPABASE_URL` and `SUPABASE_KEY` to local secrets and Streamlit Cloud secrets.

This starter uses a server-side Supabase key. Never expose it in client-side code, commit it to GitHub, or create public access policies for this private personal app. For a public multi-user app, redesign this layer around Supabase Auth and per-user Row Level Security.

## 5. GitHub setup

Create an empty GitHub repository named `essayforge`, then:

```bash
git init
git add .
git commit -m "Initial EssayForge application"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/essayforge.git
git push -u origin main
```

Confirm `.streamlit/secrets.toml` is ignored before pushing:

```bash
git status --ignored
```

Never commit API keys, passwords, `.env`, or local database files.

## 6. Deploy to Streamlit Community Cloud

1. Visit https://share.streamlit.io/
2. Sign in with GitHub and authorize the repository.
3. Select **Create app**.
4. Choose repository `essayforge`, branch `main`, entrypoint `app.py`.
5. Open Advanced settings → Secrets.
6. Paste the TOML secrets (not the example placeholders).
7. Deploy.

If you deploy without Supabase, the SQLite database may not persist reliably across cloud restarts/rebuilds. Configure Supabase for durable records.

Set a strong `APP_PASSWORD` before deployment. The password gate is a basic personal-use barrier, not a substitute for robust authentication. Do not share the app URL publicly.

## 7. Known starter limitations

- The exam simulator's timer is a manual aid; use a separate clock for strict timing.
- Current affairs are entered manually; RSS ingestion and article verification are planned enhancements.
- The evaluator is an AI coach, not an official examiner or a calibrated marking authority.
- Evidence is stored with its source, but automated fact-checking has not yet been implemented.
- This is a personal single-user application. Multi-user accounts and per-user access controls are not included.

## 8. Suggested next engineering improvements

- Add unit tests for storage, scoring and word counting.
- Add a verified past-paper topic dataset with source/year metadata.
- Add source-aware evidence checking using official reports.
- Add revision history and side-by-side comparison.
- Add robust server-side authentication if the app becomes public.
