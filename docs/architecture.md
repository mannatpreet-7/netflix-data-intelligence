# Architecture

Netflix Data Intelligence separates **analysis** from **presentation** so that
each layer can be tested and reused independently.

```text
Raw CSV
   │
   ▼
netflix_intel.data_loader      read as text, download fallback
   │
   ▼
netflix_intel.preprocessing    clean → parse → engineer → report
   │
   ▼
netflix_intel.analytics        metrics, aggregations, insight engine
   │                    │
   ▼                    ▼
netflix_intel.visuals   netflix_intel.reporting
(Plotly figures)        (Matplotlib / Seaborn PNGs)
   │
   ▼
app/ (Streamlit)        pages, shared components, filters, theme
```

## Design rules

1. **No plotting in the analytics layer.** `analytics.py` returns plain Pandas
   objects so the numbers are unit-testable and can feed a notebook or API.
2. **No hardcoded results.** Every metric is derived from the dataframe passed
   in. The insight engine recomputes from the current filtered selection.
3. **One source of truth for paths and colours.** `config.py` owns the data
   paths, the Netflix-inspired palette and the content rules.
4. **Defensive UI.** Formatting helpers return an em dash for missing values;
   pages render a friendly empty state when filters remove every title.
5. **Measured cleaning.** `preprocessing.CleaningReport` records exactly what
   changed, so the Data Insights page can show real data-quality numbers.

## Streamlit data flow

`app/main.py` configures the page and registers six scripts with
`st.navigation`. Each page calls `components.page.bootstrap()`, which installs
the theme, renders the shared sidebar and returns the globally filtered
catalogue. `app/data.py` caches the cleaned dataset with `st.cache_data` and
applies the sidebar filters.

## Testing strategy

- **Unit tests** exercise parsing, cleaning, analytics and insights directly.
- **Visual smoke tests** instantiate every Plotly builder.
- **Integration tests** run each Streamlit page in `streamlit.testing.v1.AppTest`
  with default, filtered and empty selections.