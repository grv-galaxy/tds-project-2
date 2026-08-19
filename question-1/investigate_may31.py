import pandas as pd

recharges = pd.read_csv('recharges.csv')
recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date

may31_recharges = recharges[recharges['posted_date'] == pd.to_datetime('2026-05-31').date()]

print("=== MAY 31 RECHARGES BY DEALER & POSTED_AT TIMESTAMP ===")
print(may31_recharges.groupby(['dealer_id', 'posted_at', 'term_days']).size())

print("\n=== RECHARGES WITH POSTED_AT = 2026-05-31T21:15:00 ===")
batch_2115 = recharges[recharges['posted_at'] == '2026-05-31T21:15:00']
print(batch_2115[['recharge_id', 'subscriber_id', 'dealer_id', 'effective_event_date', 'posted_at', 'amount_usd', 'plan_id', 'term_days']])

print(f"\nTotal rows posted at 2026-05-31T21:15:00: {len(batch_2115)}")
print(batch_2115['dealer_id'].value_counts())

print("\n=== OTHER POSTED_AT TIMESTAMPS FOR DLR-104 ON MAY 31 ===")
dlr104_may31 = may31_recharges[may31_recharges['dealer_id'] == 'DLR-104']
print(dlr104_may31[['recharge_id', 'posted_at', 'effective_event_date', 'amount_usd', 'term_days']])

