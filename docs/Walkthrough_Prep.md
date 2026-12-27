# Walkthrough Prep

## 30-second answer

Night delivery creates demand but not profit. Since launch, night is 16.89% of orders, repeat rate is 85.72%, and on-time performance is better at night. But margin is ₹-21.52 per night order after store cost against ₹97.17 in the day. Free delivery lift was +14.85% overall but faded to about 0% by week 8, so I would not scale the current model.

## Cleaning decision to explain

Duplicates were removed by `order_id`, not by full row. Full-row dedupe finds only 1,133 duplicates because duplicate pairs differ in city spelling and timestamp format. Correct duplicate order rows removed are 3,702. Refunds were also joined back to the original order because refund rows are stamped about 6 hours later.

## Margin explanation

Margin before store cost equals 22% of GMV minus discount, plus delivery fee, minus rider cost by IST hour, minus ₹7 packaging. Night margin before store cost is ₹48.71. Night store cost is 16 stores x 56 nights x ₹2,300 = ₹20,60,800. Spread over 29,343 night orders, that is ₹70.23 per night order. Final night margin is ₹-21.52. Day margin is ₹97.17.

## Experiment explanation

The denominator is assigned users, including users with zero night orders. Free delivery placed 0.7467 night orders per assigned user and control placed 0.6501, a lift of +14.85%. The 95% CI for lift is about +10.1% to +19.8%, and the Welch t-test p-value is very small. But conversion barely moved, margin per assigned user fell, and weekly lift fell from +36.6% in week 1 to about 0% in week 8. So the pooled lift is real in the test window, but it is not a stable steady-state effect.

## Numbers to memorise

- Delivered orders: 316,981
- Night share: 16.89%
- AOV: night ₹475.08, day ₹575.30
- Margin: night ₹-21.52, day ₹97.17
- Worst city: Hyderabad ₹-52.14
- Repeat rate: 85.72%
- Refund rate: night 2.72%, day 1.81%
- Lift: +14.85% overall, about 0% in week 8
