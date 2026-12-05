# Netflix Titles: Data Cleaning Project

Cleaning the raw Netflix Movies & TV Shows dataset with Python and pandas, turning it into an analysis-ready file.

## Problem
The raw dataset has missing values, text dates, values in the wrong column, a `duration` column that mixes minutes and seasons, and several values packed into single cells. These issues make analysis unreliable.

## Dataset
[Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) on Kaggle (~8,800 rows, 12 columns).

## What the script does
| Issue | Fix |
|---|---|
| Duplicate rows | Detected and dropped |
| Hidden leading/trailing spaces | Stripped in all text columns |
| `duration` stored in `rating` for some rows | Moved to the correct column |
| `date_added` stored as text | Converted to datetime, added `year_added` and `month_added` |
| `duration` mixes "90 min" and "2 Seasons" | Split into `duration_value` and `duration_unit` |
| Missing `director`, `cast`, `country`, `rating` | Filled with "Unknown" |
| Missing `date_added` | Left empty on purpose (no invented dates) |
| Multiple countries/genres in one cell | Created `primary_country`, `primary_genre`, `n_genres` |
| Many rating labels | Grouped into `audience` (Kids, Older Kids, Teens, Adults) |
| No safety net | Assertion checks validate the result |

## Results
- **8,807 rows** and 12 columns in, **8,807 rows** and 20 columns out (no duplicates found, no rows lost).
- **Missing values handled:** 2,634 `director`, 831 `country`, 825 `cast`, 4 `rating`, 3 `duration`.
- **3 rows fixed** where the duration (for example "74 min") had been entered in the `rating` column.
- **89 text cells** with stray spaces cleaned (88 of them were in `date_added`, which blocked date parsing).
- **10 rows** keep an empty `date_added` on purpose, rather than inventing dates.
- **8 new columns** added for analysis.
- All validation checks pass.

![Overview](reports/overview.png)

Note: the dataset ends in 2021, so the drop in 2021 reflects a partial year, not a real decline.

## Project structure
```
netflix-data-cleaning/
├── data/
│   ├── raw/          # put netflix_titles.csv here
│   └── cleaned/      # cleaned output is saved here
├── reports/          # before/after summary and charts
├── src/
│   └── clean_data.py
├── requirements.txt
└── README.md
```

## How to run
1. Download `netflix_titles.csv` from Kaggle and place it in `data/raw/`.
2. Install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run the script from the project root:
   ```bash
   python src/clean_data.py
   ```

Outputs: `data/cleaned/netflix_titles_cleaned.csv`, `reports/cleaning_summary.csv`, `reports/overview.png`.

## Key takeaways
- Each cleaning step is its own small function, so it is easy to read, test and reuse.
- The raw data is never modified; everything happens on a copy.
- Assertions catch errors immediately.

## Tools
Python, pandas, NumPy, matplotlib
#� �n�e�t�f�l�i�x�-�d�a�t�a�-�c�l�e�a�n�i�n�g�
�
�

## Kaggle Notebook Link: (https://www.kaggle.com/code/sugam001/netflix-titles-step-by-step-data-cleaning-with-pd)
