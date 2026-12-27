# Zippto Night Owl

## Decision

Do not scale midnight to 4 AM delivery in its current form. Night delivery adds orders, but it loses **₹21.52 per night order** after night store cost, against **₹97.17 profit per day order**. Keep a smaller paid pilot only where density is close to break-even, mainly Bengaluru and Mumbai. Pause or sharply reduce Hyderabad and Gurugram night stores until orders per store-night rise.

## Headline numbers

| Metric | Result |
| --- | ---: |
| Delivered orders after cleaning | 316,981 |
| Night share since launch | 16.89% |
| AOV night vs day | ₹475.08 vs ₹575.30 |
| Margin per order night vs day | ₹-21.52 vs ₹97.17 |
| Worst city | Hyderabad at ₹-52.14 per night order |
| Night repeat rate | 85.72% |
| Refund rate night vs day | 2.72% vs 1.81% |
| Experiment lift | +14.85% overall, about 0% by week 8 |

## Links to add before submission

- GitHub repo: https://github.com/naik-rakesh/zippto-night-owl
- Streamlit dashboard: https://zippto-night-owl-rakesh-naik.streamlit.app/
- Public report: https://drive.google.com/file/d/1SvMK_sO0ejnVv7-bX_jhugDIvM8cxA1R/view?usp=sharing

These three links must be created from your own accounts. The code and documents in this project are ready to upload and deploy.

## Project structure

```text
zippto_night_owl_project/
  app.py
  requirements.txt
  Zippto_Night_Owl.ipynb
  README.md
  analysis/zippto_analysis.py
  sql/queries.sql
  data/dashboard_cube.csv
  data/lift_by_week.csv
  data/repeat_by_city.csv
  tables/answer_table.csv
  tables/data_quality.csv
  tables/hour_band.csv
  tables/city_economics.csv
  tables/experiment_summary.csv
  tables/scenarios.csv
  charts/
  report/Zippto_Night_Owl_Report.pdf
  report/CFO_Memo.pdf
  docs/AI_Judgment.md
  docs/Submission_Checklist.md
  docs/Walkthrough_Prep.md
```

## Definitions

- Night = 00:00 to 04:00 IST. Everything else is day.
- Since launch = on or after 28 September 2026, 00:00 IST.
- Cleaned data = delivered orders only, duplicates and test orders removed, city spellings fixed, timestamps converted to IST, refunds joined back to the original order.
- Margin before store cost = 22% of (GMV - discount) + delivery fee - rider cost by IST hour - ₹7 packaging.
- Night store cost = 16 night-enabled stores x 56 nights x ₹2,300 = ₹20,60,800, spread over night orders.

## Run the dashboard locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Upload this project contents to a public GitHub repo.
2. Confirm `app.py`, `requirements.txt`, and `data/` are in the repo root.
3. Open Streamlit Community Cloud, sign in with GitHub, click New app.
4. Select the repo, branch `main`, main file path `app.py`, then Deploy.
5. Copy the public Streamlit link into this README and the report.

## Reproduce the analysis

Put the raw dataset files in `data/raw/`, then run:

```bash
python analysis/zippto_analysis.py --data-dir data/raw --out-dir tables
```

Or open `Zippto_Night_Owl.ipynb` in Google Colab and run all cells. The notebook searches common Drive and local data paths.

## Validation checkpoints

- Raw rows: 340,249
- Duplicate order rows removed: 3,702
- Raw UTC rows: 102,224
- Delivered orders after cleaning: 316,981
- Since-launch orders: 173,726
- Night orders: 29,343
