import pandas as pd
import numpy as np

# Load datasets
recharges = pd.read_csv('recharges.csv')
dealer_log = pd.read_csv('dealer_import_log.csv')

print("=== RECHARGES DATA SUMMARY ===")
print(f"Total rows in recharges: {len(recharges)}")
print("Columns:", list(recharges.columns))
print("\nUnique event types:", recharges['event_type'].unique())
print("Unique payment methods:", recharges['payment_method'].unique())
print("Unique term_days:", recharges['term_days'].unique())
print("Unique plan_id:", recharges['plan_id'].unique())
print("Unique dealer_id:", recharges['dealer_id'].dropna().unique())

# Convert dates
recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['effective_dt'] = pd.to_datetime(recharges['effective_event_date'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date
recharges['effective_date'] = recharges['effective_dt'].dt.date

# Examine 31 May posting
may31_recharges = recharges[recharges['posted_date'] == pd.to_datetime('2026-05-31').date()]
print(f"\nTotal recharges posted on 2026-05-31: {len(may31_recharges)}")

print("\n--- 31 May Recharges Breakdown by Dealer ---")
print(may31_recharges['dealer_id'].value_counts(dropna=False))

print("\n--- 31 May Recharges Breakdown by Plan & Term Days ---")
print(may31_recharges[['plan_id', 'term_days', 'amount_usd']].value_counts())

print("\n--- 31 May Recharges Effective Date Range ---")
print(f"Min effective date: {may31_recharges['effective_date'].min()}")
print(f"Max effective date: {may31_recharges['effective_date'].max()}")

print("\n=== DEALER LOG SUMMARY ===")
print(dealer_log.to_string())

