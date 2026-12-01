# How AI affects your Job Prospects

A small Streamlit app: pick your college major from a dropdown, press **Submit**, and see how
layoffs have hit the industries that typically hire people with that degree since ChatGPT
launched (Nov 30, 2022), and how much of that came from AI / data-focused companies.

Built for the Information Visualization final project.

## What you get for each major

- **Headline statistic:** the share of layoffs in your major's industries that came from
  AI / data-focused companies since ChatGPT launched, compared with the all-industry average.
- **Totals:** people laid off, number of layoff events, and your field's share of all tracked layoffs.
- **Chart:** layoffs per quarter (2020 to present), split into AI / data-focused vs other companies.
- **Biggest layoffs:** the five companies with the largest cuts in your field since Nov 2022.
- **US employment trend** (for majors linked to the Information or Financial sectors), from FRED.

## Data

[Global AI Layoffs & Job Market (2020-Present)](https://www.kaggle.com/datasets/belbino/global-ai-layoffs-and-job-market-2020-present)
by belbino on Kaggle, licensed CC0 (public domain). The app uses:

- `layoffs_events.csv`: about 2,470 company layoff events (layoffs.fyi), with industry and an `is_ai_company` flag
- `us_labor_indicators.csv`: US labor series from FRED

The dataset has no "college major" field, so `majors.py` maps each major to the industries its
graduates usually work in. Edit that file to add majors or change the mapping.

A snapshot of the data is bundled in `data/` so the app always runs. If Kaggle credentials are
set, the app downloads the latest version instead (cached for 24 hours).

### Caveats

- `is_ai_company` marks companies whose *business* is AI, ML, data, security or crypto (including
  Big Tech firms such as Amazon, Google, Meta, Microsoft and Intel). It does **not** mean the layoff
  was caused by AI.
- layoffs.fyi mainly tracks tech and startup companies, so hospitals, schools and government
  employers are under-represented.
- In this version of the dataset, the `computer_math_emp_k` column uses FRED series LNS12032194, which
  is actually "part-time for economic reasons," not computer and math employment. The app doesn't use it.

## Run it locally (Windows)

```powershell
git clone https://github.com/Dhruvedd/How-AI-affects-your-Job-Prospects.git
cd How-AI-affects-your-Job-Prospects

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Optional: let the app download the latest data from Kaggle
copy .env.example .env
# then open .env and fill in KAGGLE_USERNAME and KAGGLE_KEY

streamlit run app.py
```

On macOS/Linux, use `python3 -m venv venv`, `source venv/bin/activate`, and `cp .env.example .env` instead.

## API keys

The only key is the **Kaggle API key**. It is read from environment variables, never from code:

| Variable | Where to get it |
|---|---|
| `KAGGLE_USERNAME` | your Kaggle username |
| `KAGGLE_KEY` | kaggle.com → Settings → API → *Create New Token* (copy `key` from `kaggle.json`) |

Set them in a local `.env` file (git-ignored), as system environment variables, or in Streamlit
Cloud secrets. Without them, the app uses the bundled snapshot.

## Deploy free on Streamlit Community Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. Click **Create app**, choose this repo, branch `main`, main file `app.py`.
3. Under **Advanced settings → Secrets**, paste the contents of `.streamlit/secrets.toml.example`
   with your real values.
4. Click **Deploy**. You'll get a public `*.streamlit.app` link.

## Project structure

```
app.py                         Streamlit UI and statistics
data_loader.py                 Kaggle download (via env vars) with fallback to data/
majors.py                      Major -> industry mapping
data/                          Bundled dataset snapshot (CC0)
requirements.txt
.env.example                   Template for local API keys
.streamlit/config.toml         Theme
.streamlit/secrets.toml.example  Template for Streamlit Cloud secrets
```
