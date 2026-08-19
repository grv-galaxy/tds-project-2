import pandas as pd

recharges = pd.read_csv('recharges.csv')
dealer_log = pd.read_csv('dealer_import_log.csv')

recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date

may31_annual = recharges[(recharges['posted_date'] == pd.to_datetime('2026-05-31').date()) & (recharges['term_days'] == 365)]

print("=== DETAILED HISTORY OF ALL 17 MAY 31 ANNUAL SUBSCRIBERS ===")
for idx, row in may31_annual.iterrows():
    sub_id = row['subscriber_id']
    sub_history = recharges[recharges['subscriber_id'] == sub_id].sort_values(by='effective_event_date')
    print(f"\nSubscriber: {sub_id} (Dealer: {row['dealer_id']}, Amount: ${row['amount_usd']}, Eff Date: {row['effective_event_date']})")
    print(sub_history[['recharge_id', 'effective_event_date', 'posted_at', 'amount_usd', 'plan_id', 'term_days', 'dealer_id']].to_string())

