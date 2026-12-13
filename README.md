# 🎬 Netflix Data Intelligence

**A premium, dark-themed analytics dashboard for the Netflix catalogue — built with Python, Pandas, NumPy, Plotly, Matplotlib, Seaborn and Streamlit.**

Every number, chart and insight in this project is computed **live from the real Kaggle dataset**. There is no mock data, no hardcoded metric and no placeholder feature.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.50%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-2.2%2B-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-5.20%2B-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python/)
[![Tests](https://img.shields.io/badge/tests-90%20passing-2ea44f)](#-testing)

---

## 📌 Overview

Netflix Data Intelligence turns the public **Netflix Movies and TV Shows** dataset into an interactive product-style dashboard. It is designed as a university demonstration, a GitHub portfolio piece and an internship-ready data science project.

The app is organised into six focused workspaces:

| Page | What it answers |
| --- | --- |
| **Overview** | How large is the catalogue and how is it composed? |
| **Content Analysis** | When was content released/added, how long are films, how are ratings spread? |
| **Genre Explorer** | Which genres dominate, how do they compare, which combinations are common? |
| **Country Analysis** | Which countries produce the catalogue, and how does output vary by market? |
| **Catalogue Explorer** | Search, filter, inspect and export individual titles. |
| **Data Insights** | What does the data actually say? Auto-generated, data-backed conclusions. |

### Headline numbers (computed from the bundled dataset)

| Metric | Value |
| --- | --- |
| Clean titles | **8,806** (from 8,807 raw rows) |
| Movies | **6,130** (69.6%) |
| TV shows | **2,676** (30.4%) |
| Countries represented | **122** |
| Unique genres | **42** |
| Age ratings | **13** |
| Directors / actors | **4,993 / 36,439** |
| Largest producer | **United States — 3,690 titles (41.9%)** |
| Most common genre | **International Movies — 2,751 titles (31.2%)** |
| Median movie runtime | **98 minutes** |
| Multi-country titles | **14.9%** |
| Snapshot window | **1 Jan 2008 → 25 Sep 2021** |

> These values are produced by the pipeline at runtime, not typed into the UI. Run `python scripts/build_dataset.py` to reproduce them.

---

## ✨ Feature tour

### 1. Overview Dashboard
- Six KPI cards for catalogue size, plus six for growth, runtime, release span and cleaning quality.
- Movie vs TV show donut, age-rating distribution, top-10 production countries and audience mix.
- Monthly additions timeline and annual additions chart.
- A short auto-generated executive summary drawn from the current selection.

### 2. Content Analysis
- Release-year trends with an adjustable focus window.
- Annual additions, year-over-year change, monthly seasonality and release-to-Netflix lag.
- Movie runtime distribution, runtime-by-audience box plot and median runtime by genre.
- 100% stacked rating composition per format and a rating × format heatmap.
- Full runtime statistics and decade summary tables.

### 3. Genre Explorer
- Genre rankings, movie/TV split and a treemap of catalogue share.
- Head-to-head comparison of any two genres (volume, share, runtime, seasons, audience).
- Most common genre pairings and genre momentum over release years.
- Country × genre heatmap and a full genre table.

### 4. Country Analysis
- Interactive world choropleth of titles per country.
- Top producers, format mix, co-production intensity and missing-country transparency.
- Country deep dive: genres, release decades, runtime and season profile.
- Volume vs recency bubble chart and average runtime by market.

### 5. Catalogue Explorer
- Full-text search across title, director, cast, description and tags.
- Filters for genre, rating, format and movie runtime; seven sort modes.
- Title cards, a full-record inspector, benchmark comparison and CSV export.

### 6. Data Insights
- **13 insights** generated programmatically from the current data (catalogue composition, growth, geography, genres, audience, runtime, timing, data quality).
- Insight coverage and category distribution charts.
- Supporting evidence tabs for growth, markets and audience.
- Cleaning-health panel with missing values before/after and a methodology note.

---

### How to read the dashboard

It is designed to be obvious even for a first-time viewer:

- **Start on the Overview page.** It shows the big picture; the other pages add detail.
- **Use the sidebar to filter** by content type, year, country, genre or age rating — every page updates instantly.
- **Look for the blue boxes** (titled *"How to read this page"*). They explain each page in plain language.
- **Hover over any chart** to see the exact numbers behind it.
- **Open the Glossary** at the bottom of the Overview page for plain definitions of *genre*, *age rating*, *runtime*, *snapshot* and more.
- **Technical tables live in "Show …" expanders**, so the default view stays simple.

<details>
<summary><strong>Plain-language glossary</strong></summary>

| Term | Meaning |
| --- | --- |
| Movie / TV Show | Netflix labels every title as one or the other. Movies are measured in minutes; TV shows in seasons. |
| Genre | A tag for the kind of content (e.g. Dramas). A title can have several, so genre totals exceed the number of titles. |
| Age rating | The audience guideline, such as TV-MA (mature) or TV-Y (young children). |
| Country | Where a title was produced. A title can come from more than one country. |
| Runtime | How long a movie lasts, in minutes. The median is the middle value. |
| Added vs released | "Added" is when a title appeared on Netflix; "released" is when it was first made. |
| Snapshot | The dataset is a fixed copy taken on 25 September 2021, not a live feed. |

</details>

---

## 🖥️ Dashboard preview

The screenshots below are captured from the running app (dark theme, Netflix-red accents, interactive Plotly charts, plain-language guidance).

### Overview
![Netflix Data Intelligence — Overview dashboard](assets/report/dashboard_overview.png)

### Data Insights
![Netflix Data Intelligence — Data Insights](assets/report/dashboard_data_insights.png)

### Content Analysis
![Netflix Data Intelligence — Content Analysis](assets/report/dashboard_content_analysis.png)

---

## 🖼️ Static report gallery

The interactive dashboard uses **Plotly**. For portfolio screenshots, slides and the README, the same core metrics are also exported with **Matplotlib + Seaborn**:

```bash
python scripts/generate_static_report.py
```

| Runtime distribution | Rating heatmap |
| --- | --- |
| ![Runtime distribution](assets/report/runtime_distribution.png) | ![Rating heatmap](assets/report/ratings_heatmap.png) |

| Release trend | Top genres |
| --- | --- |
| ![Release trend](assets/report/release_trend.png) | ![Top genres](assets/report/top_genres.png) |

| Audience mix |
| --- |
| ![Audience mix](assets/report/maturity_mix.png) |

---

## 🚀 Quick start

### 1. Clone and enter the project

```bash
git clone <your-repo-url> netflix-data-intelligence
cd netflix-data-intelligence
```

### 2. Create a virtual environment

**Windows**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the dashboard

```bash
streamlit run app/main.py
```

Open <http://localhost:8501> and explore.

> The raw dataset is bundled at `data/raw/netflix_titles.csv`, so the app runs immediately. If that file is missing, the loader tries the Kaggle archive and then a validated direct mirror of the exact same public file.

---

## 🧱 Project structure

```text
netflix-data-intelligence/
├── app/                          # Streamlit application layer
│   ├── main.py                   # Entry point + custom navigation
│   ├── data.py                   # Cached data access + global filters
│   ├── filters.py                # Sidebar brand and filter controls
│   ├── components/               # Reusable UI primitives
│   │   ├── formatting.py         # NaN-safe number formatting
│   │   ├── page.py               # Page bootstrap (paths, theme, sidebar)
│   │   └── ui.py                 # Global CSS, cards, headers, insight panels
│   └── pages/                    # One script per dashboard workspace
│       ├── overview.py
│       ├── content_analysis.py
│       ├── genre_explorer.py
│       ├── country_analysis.py
│       ├── catalogue_explorer.py
│       └── data_insights.py
├── src/netflix_intel/            # Reusable, UI-free analytics package
│   ├── config.py                 # Paths, palette, content rules
│   ├── data_loader.py            # Raw CSV access + download fallback
│   ├── preprocessing.py          # Cleaning, parsing, feature engineering
│   ├── analytics.py              # Metrics, aggregations, insight engine
│   ├── visuals.py                # Plotly chart builders + dark theme
│   └── reporting.py              # Matplotlib/Seaborn static exports
├── scripts/
│   ├── build_dataset.py          # Persist processed CSV + cleaning report
│   └── generate_static_report.py # Export PNG report to assets/report/
├── data/
│   ├── raw/netflix_titles.csv    # Real Kaggle dataset (CC0)
│   └── processed/                # Generated clean CSV + report (git-ignored)
├── assets/report/                # Generated static charts
├── tests/                        # Pytest suite (unit + Streamlit smoke tests)
├── requirements.txt
├── pytest.ini
├── .streamlit/config.toml        # Dark theme + headless server
├── .github/workflows/tests.yml   # CI: pytest on Python 3.11–3.13
├── .gitignore
├── LICENSE
└── README.md
```

The design keeps **numbers** (Pandas, unit-tested) separate from **presentation** (Plotly/Streamlit), so the analytics can be reused in a notebook, a report or an API without touching the UI.

---

## 🧪 Data pipeline

The cleaning logic lives in `src/netflix_intel/preprocessing.py` and records every change it makes.

1. **Load as text** — every raw column is read as `str` so no value is silently coerced.
2. **Normalise whitespace** — strip padding and convert empty strings to real nulls.
3. **De-duplicate** — drop identical rows and duplicate `title + type + release_year` combinations (**1 removed**).
4. **Repair malformed records** — three rows have `rating` and `duration` swapped (e.g. `rating="74 min"`); they are corrected (**3 repaired**).
5. **Canonicalise ratings** — map `UR`/`NR` to `Not Rated` and impute missing ratings.
6. **Parse dates** — `date_added` parsed with `%B %d, %Y` plus a tolerant fallback (0 failures).
7. **Parse duration** — split `"90 min"` into `runtime_minutes` and `"2 Seasons"` into `seasons`.
8. **Explode multi-value fields** — `country`, `cast`, `director` and `listed_in` become clean, de-duplicated lists.
9. **Engineer features** — `is_movie`, `added_year/month/quarter`, `release_decade`, `content_age_years`, `years_to_netflix`, `maturity`, coverage counts and primary country/genre/director.
10. **Report** — a JSON record of raw vs clean rows, duplicates, repairs, missing values and date ranges.

### Cleaning results on the bundled data

| Step | Result |
| --- | --- |
| Raw rows | 8,807 |
| Duplicates removed | 1 |
| Malformed rating/duration rows repaired | 3 |
| Unparsed dates | 0 |
| Final clean rows | 8,806 |
| Movies / TV shows | 6,130 / 2,676 |
| Missing `date_added` (kept, excluded from timelines) | 10 |
| Missing `country` (kept, excluded from geography) | 831 |

---

## 📐 Metric definitions

- **Titles per country / genre** explode multi-value fields: a title tagged with three countries contributes once to each. Totals therefore exceed the number of titles.
- **Catalogue share** is computed against the number of unique titles in the current selection.
- **Runtime statistics** use only movies with a parsed minute duration; the trimmed mean excludes IQR outliers.
- **Release-to-Netflix lag** is `added_year − release_year`. A small number of titles are listed as added before release and are shown in an explicit `Before release` bucket.
- **Audience buckets** group ratings into Kids & Family, Teens, Adults and Unrated.
- **"Latest year"** in the snapshot is partial (data ends 25 Sep 2021), so year-over-year declines for 2021 are a snapshot artefact.

---

## 🔍 Insights engine

`analytics.generate_insights()` builds `Insight` objects from live calculations. Examples include:

- The movie/TV composition of the catalogue.
- The busiest addition year and its year-over-year change.
- The largest content-producing country and top-5 concentration.
- The leading genre and top-3 genre coverage.
- The adult vs kids audience split.
- Median movie runtime and the number of long/short films.
- Seasonality of additions and the longest-running TV show.
- Data-quality repairs performed by the pipeline.

Because insights are computed from the current filtered dataframe, **they change when you change the filters**.

---

## ✅ Testing

The project ships with **90 tests** covering parsing, cleaning, analytics, the insight engine, the filter logic, every chart builder, the static report and the Streamlit pages.

```bash
python -m pytest
```

```text
90 passed
```

What is covered:

- `tests/test_data_loader.py` — raw shape/columns, clean columns, content types.
- `tests/test_preprocessing.py` — duration parsing, de-duplication, swapped-record repair, date parsing, rating imputation, list parsing, engineered features.
- `tests/test_analytics.py` — totals reconcile with the dataframe, country/genre explosion, empty-selection handling, runtime statistics, gap buckets.
- `tests/test_insights.py` — insights are generated, data-backed, filter-reactive and empty-safe.
- `tests/test_visuals.py` — every Plotly builder returns a populated figure.
- `tests/test_reporting.py` — Matplotlib/Seaborn report generates real PNGs.
- `tests/test_app_smoke.py` — all six pages and the entry point run without exceptions, including TV-only and empty selections.
- `tests/test_filters.py` — the default filter view keeps every title and narrowing filters behave correctly.

A GitHub Actions workflow (`.github/workflows/tests.yml`) runs the full suite on Python 3.11, 3.12 and 3.13 for every push and pull request.

---

## 🛠️ Reproducible artefacts

```bash
# Persist the cleaned dataset and cleaning report
python scripts/build_dataset.py

# Export the Matplotlib/Seaborn report to assets/report/
python scripts/generate_static_report.py
```

`data/processed/netflix_clean.csv` and `data/processed/cleaning_report.json` are generated and git-ignored; the raw Kaggle CSV is committed so the app is reproducible out of the box.

---

## 🧰 Tech stack

| Layer | Tools |
| --- | --- |
| Data wrangling | Python, Pandas, NumPy |
| Interactive charts | Plotly (Express + Graph Objects) |
| Static report | Matplotlib, Seaborn |
| Dashboard | Streamlit (`st.navigation`, cached data, custom dark CSS) |
| Testing | Pytest, Streamlit `AppTest` |
| Tooling | Git, venv, `.streamlit/config.toml` |

---

## 📚 Dataset

- **Name:** Netflix Movies and TV Shows
- **Author:** Shivam Bansal (Kaggle)
- **Source:** <https://www.kaggle.com/datasets/shivamb/netflix-shows>
- **Licence:** CC0: Public Domain
- **Snapshot:** 25 September 2021 · 8,807 rows · 12 columns

The bundled CSV is the exact public Kaggle file. Column descriptions are in [`docs/data_dictionary.md`](docs/data_dictionary.md).

---

## ⚠️ Limitations

- The dataset is a **historical snapshot**, not a live Netflix feed. Additions for 2021 are partial.
- Multi-country and multi-genre counting means exploded totals exceed the title count.
- Missing `country`, `cast` and `director` values are retained and surfaced as `Not listed` / excluded from aggregations rather than imputed with fabricated data.
- Runtime analysis applies to movies only; TV shows are measured in seasons.

---

## 📄 License

The **code** in this repository is released under the MIT License — see [`LICENSE`](LICENSE). The **dataset** is published by Kaggle under CC0 and remains the property of its original author.

---

## 🙏 Acknowledgements

- Shivam Bansal for the public Netflix dataset.
- The Streamlit, Pandas, Plotly, Matplotlib and Seaborn communities.
- Netflix for the visual language that inspired the dark-red theme.

<p align="center"><strong>Built with ❤️ and real data.</strong></p>