import pandas as pd

recharges = pd.read_csv('recharges.csv')
dealer_log = pd.read_csv('dealer_import_log.csv')

recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date

dlr219_may31 = recharges[(recharges['dealer_id'] == 'DLR-219') & (recharges['posted_date'] == pd.to_datetime('2026-05-31').date())]
print("=== DLR-219 MAY 31 RECHARGES ===")
print(dlr219_may31[['recharge_id', 'posted_at', 'effective_event_date', 'amount_usd', 'term_days', 'plan_id']].to_string())

print(f"\nTotal rows for DLR-219 on May 31: {len(dlr219_may31)}")
evening_219 = dlr219_may31[dlr219_may31['term_days'] == 365]
print(f"Annual plan (365 days) count: {len(evening_219)}")
print(f"Annual plan sum amount: {evening_219['amount_usd'].sum():.2f}")

log_row = dealer_log[dealer_log['file_id'] == 'DF-00040'].iloc[0]
print("\nDealer Log row DF-00040:")
print(log_row.to_dict())

