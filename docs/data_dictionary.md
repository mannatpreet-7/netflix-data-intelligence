# Data Dictionary

Source: **Netflix Movies and TV Shows** (Kaggle, Shivam Bansal) — CC0 Public Domain.
Snapshot: **25 September 2021** · 8,807 raw rows · 12 raw columns.

## Raw columns

| Column | Type | Description |
| --- | --- | --- |
| `show_id` | string | Unique identifier for the title (e.g. `s1`). |
| `type` | category | `Movie` or `TV Show`. |
| `title` | string | Title name. |
| `director` | string (comma-separated) | Director(s), missing for many titles. |
| `cast` | string (comma-separated) | Principal actors. |
| `country` | string (comma-separated) | Production country or countries. |
| `date_added` | date (`%B %d, %Y`) | Date the title joined Netflix. |
| `release_year` | integer | Original release year. |
| `rating` | category | TV/movie age rating (e.g. `TV-MA`, `PG-13`). |
| `duration` | string | `"90 min"` for movies, `"2 Seasons"` for TV shows. |
| `listed_in` | string (comma-separated) | Genre tags. |
| `description` | text | Short synopsis. |

## Engineered columns

| Column | Type | Derivation |
| --- | --- | --- |
| `runtime_minutes` | float | Parsed from `duration` for movies. |
| `seasons` | float | Parsed from `duration` for TV shows. |
| `is_movie` | bool | `type == "Movie"`. |
| `country_list` | list[str] | Clean, de-duplicated split of `country`. |
| `cast_list` | list[str] | Clean split of `cast`. |
| `director_list` | list[str] | Clean split of `director`. |
| `genre_list` | list[str] | Clean split of `listed_in`. |
| `primary_country` | string | First country, else `Unknown`. |
| `primary_genre` | string | First genre, else `Unknown`. |
| `primary_director` | string | First director, else `Unknown`. |
| `country_count` | int | Number of countries on the title. |
| `genre_count` | int | Number of genre tags. |
| `cast_count` | int | Number of credited actors. |
| `has_director` | bool | Whether a director is listed. |
| `added_year` | Int64 | Year from `date_added`. |
| `added_month` | Int64 | Month number from `date_added`. |
| `added_month_name` | string | Month name from `date_added`. |
| `added_quarter` | Int64 | Calendar quarter from `date_added`. |
| `added_day_of_week` | string | Weekday from `date_added`. |
| `added_year_month` | string | `YYYY-MM` period for monthly timelines. |
| `release_decade` | string | Decade label such as `2010s`. |
| `content_age_years` | Int64 | `2021 − release_year`. |
| `years_to_netflix` | float | `added_year − release_year`. |
| `maturity` | category | Kids & Family / Teens / Adults / Unrated. |
| `duration` (clean) | string | Canonical `"NN min"` or `"N Season(s)"`. |

## Rating → audience mapping

| Bucket | Ratings |
| --- | --- |
| Kids & Family | `TV-Y`, `TV-Y7`, `TV-Y7-FV`, `TV-G`, `G`, `PG`, `TV-PG` |
| Teens | `PG-13`, `TV-14` |
| Adults | `TV-MA`, `R`, `NC-17` |
| Unrated | `Not Rated` (imputed from `UR` / `NR`) |

## Known data quirks handled by the pipeline

- **1 exact duplicate** row removed.
- **3 rows** have `rating` and `duration` swapped; repaired.
- **88 `date_added` values** carry leading spaces; stripped before parsing.
- **10 missing `date_added`** values remain null and are excluded from timelines.
- **831 missing `country`** values remain null and are excluded from geography.
- A handful of titles are recorded as added **before** their release year; they are kept in a `Before release` lag bucket rather than dropped.