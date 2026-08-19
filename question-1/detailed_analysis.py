import pandas as pd
import numpy as np

recharges = pd.read_csv('recharges.csv')
dealer_log = pd.read_csv('dealer_import_log.csv')

recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['effective_dt'] = pd.to_datetime(recharges['effective_event_date'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date
recharges['effective_date'] = recharges['effective_dt'].dt.date

print("=== ALL ANNUAL PLAN RENEWALS (term_days = 365) ===")
annual = recharges[recharges['term_days'] == 365]
print(f"Total annual plan recharges: {len(annual)}")
print(annual['dealer_id'].value_counts(dropna=False))
print(annual['posted_date'].value_counts())

print("\n=== ANNUAL PLAN RENEWALS POSTED ON MAY 31 ===")
may31_annual = annual[annual['posted_date'] == pd.to_datetime('2026-05-31').date()]
print(f"Count of May 31 annual plan recharges: {len(may31_annual)}")
print(may31_annual[['recharge_id', 'subscriber_id', 'dealer_id', 'effective_event_date', 'posted_at', 'amount_usd', 'plan_id']])

print("\n=== ANNUAL PLAN RENEWALS ACROSS ALL POSTED DATES BY DEALER ===")
print(pd.crosstab(annual['posted_date'], annual['dealer_id'].fillna('NO_DEALER')))

print("\n=== ALL RECHARGES POSTED ON MAY 31 BY DEALER AND TERM_DAYS ===")
may31_all = recharges[recharges['posted_date'] == pd.to_datetime('2026-05-31').date()]
print(pd.crosstab(may31_all['dealer_id'].fillna('NO_DEALER'), may31_all['term_days']))

print("\n=== ALL DEALER LOG BATCHES FOR MAY 31 ===")
may31_log = dealer_log[dealer_log['posted_at'].str.startswith('2026-05-31')]
print(may31_log.to_string())

print("\n=== ALL DEALER LOG BATCHES summary by dealer ===")
print(dealer_log.groupby('dealer_id').agg(
    total_files=('file_id', 'count'),
    total_rows_received=('rows_received', 'sum'),
    total_rows_accepted=('rows_accepted', 'sum'),
    total_cash=('cash_total_usd', 'sum'),
    total_ledger=('ledger_total_usd', 'sum'),
    min_posted=('posted_at', 'min'),
    max_posted=('posted_at', 'max')
))

