# Answer Table

| Q | Question | Answer | Method |
| ---: | --- | --- | --- |
| 1 | Delivered orders after cleaning, all 16 weeks | 316,981 | Cleaned delivered table count |
| 2 | Net GMV by city since launch, ranked | Bengaluru: ₹3.21 crore; Mumbai: ₹2.92 crore; Gurugram: ₹1.70 crore; Hyderabad: ₹1.68 crore | SUM(gmv - refund_gmv) by city_clean since launch |
| 3 | Night share of orders since launch | 16.89% | Night orders / since-launch orders |
| 4 | AOV night vs day | Night ₹475.08; Day ₹575.30 | AVG(gmv) by is_night since launch |
| 5 | On-time % night vs day | Night 80.31%; Day 66.58% | AVG(delivered_minutes <= promised_minutes) |
| 6 | Contribution margin per order night vs day | Night ₹-21.52; Day ₹97.17 | 22% of (GMV-discount)+fee-rider-packaging; night also minus store cost per night order |
| 7 | Most negative city margin per night order | Hyderabad: ₹-52.14 | City margin before store minus city store cost / city night orders |
| 8 | Night repeat rate | 85.72% | Customers with 2+ night orders / customers with 1+ night order |
| 9 | Refund rate night vs day | Night 2.72%; Day 1.81% | SUM(refund_gmv) / SUM(gmv) on original order period |
| 10 | Duplicate order rows removed | 3,702 | Raw rows minus unique order_id rows |
| 11 | Raw UTC timestamp rows | 102,224 | COUNT where source_system = legacy_pos |
| 12 | Experiment night orders per assigned user and lift | Free 0.7467; Control 0.6501; Lift +14.85% | Per assigned user denominator, including zero-order users |
