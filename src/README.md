# Bangkok Airbnb — Data Engineering Assignment
**Expernetic Talent Assessment | Data Engineer Intern**

## Project Structure
```
airbnb_bangkok/
├── data/
│   ├── raw/               ← Put downloaded files HERE
│   └── processed/         ← Auto-generated cleaned files
├── reports/
│   └── figures/           ← Auto-generated charts (.png)
└── src/
    ├── ingest.py          ← Step 1: Load & profile data
    ├── clean.py           ← Step 2: Clean & standardize
    ├── eda.py             ← Step 3: Charts & EDA
    ├── model.py           ← Step 4: Star schema (DuckDB)
    └── stats.py           ← Step 5: Hypothesis testing
```

## Setup
```bash
pip install pandas matplotlib seaborn scipy duckdb
```

## Step-by-Step

### 1. Download the data
Go to https://insideairbnb.com/get-the-data/ → find Bangkok
Download all 7 files and place them in `data/raw/`

### 2. Run the pipeline
```bash
# Run all steps at once:
bash run_all.sh

# OR run individually:
python src/ingest.py    # Profile the raw data
python src/clean.py    # Clean & build master table
python src/eda.py      # Generate charts
python src/model.py    # Build DuckDB star schema
python src/stats.py    # Run hypothesis tests
```

### 3. Check outputs
- Charts → `reports/figures/*.png`
- Cleaned data → `data/processed/*.csv`
- Database → `data/bangkok_airbnb.duckdb`

## City
Bangkok, Thailand (2024 snapshot — Inside Airbnb)

## AI Disclosure
Code structure and comments were assisted by Claude (Anthropic).
All logic, business interpretations, and decisions were reviewed and validated by the candidate.
