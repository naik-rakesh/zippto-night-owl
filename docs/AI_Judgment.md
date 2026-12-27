# AI Judgment

AI was used for code drafting, dashboard layout, chart wording, and report structure. Every headline number was checked against the cleaned data and validation checkpoints.

| Task | AI suggestion or draft | How it was checked | Result |
| --- | --- | --- | --- |
| Duplicate removal | A common first approach is full-row `drop_duplicates()` | Compared full-row duplicates with `order_id` duplicates | AI-style shortcut was wrong. Full-row dedupe finds 1,133 rows, but correct duplicate order rows are 3,702. Duplicate pairs differ in city spelling and timestamp format. |
| Refund handling | Classify refunds by refund timestamp | Checked refund rows against original orders | Wrong if done by refund time. Refund rows are stamped about 6 hours after the original order, so night refunds can look like morning refunds. Refund GMV was joined back to the original order. |
| Missing values | Fill missing promo code with mode and delivered minutes with median | Checked missing values by status | Rejected. Missing promo means no promo used. Delivered orders have 0 missing delivered minutes; missing minutes are in cancelled/refunded rows. |
| Experiment denominator | Compare night customers only | Rebuilt one row per assigned user including zero-order users | Corrected. Q12 uses assigned users, so free delivery is 0.7467 and control is 0.6501 night orders per assigned user. |
| Forecast | Fit a trend through all 8 launch weeks | Compared launch spike with last 4 weeks | Rejected trend forecast. Used last 4 week average of 3,570 night orders per week. |
| Dashboard margin | Put raw orders in dashboard | Built aggregated cube and checked KPI values against answer table | Accepted after validation. Night filter gives 29,343 orders, AOV ₹475.08, margin ₹-21.52, on-time 80.31%. |

## Judgment rule used

AI output was treated as a draft, not as evidence. A number entered the report only after it matched a direct calculation, a validation check, or a second method such as SQL logic, pandas groupby, or dashboard filter totals.
