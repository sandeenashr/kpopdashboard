# K-Pop Sales Dashboard

This workspace includes an interactive Streamlit dashboard for visualizing K-pop artist record sales over the past decade.

## Features

- **Overview Tab**: Key metrics and basic charts with descriptions
- **Charts Tab**: Detailed visualizations with explanations
- **Dataset Tab**: Raw data tables with context

## Run the dashboard

1. Activate your virtual environment:
   ```bash
   source .venv/bin/activate
   ```
2. Install requirements if needed:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the app:
   ```bash
   streamlit run app.py
   ```

## Data

The sample data file is `kpop_sales_sample.csv`.

To use your own dataset, replace `kpop_sales_sample.csv` with a file that has these columns:
- `artist`
- `album`
- `year`
- `sales_millions`
- `region`
