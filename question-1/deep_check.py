import pandas as pd
import numpy as np

recharges = pd.read_csv('recharges.csv')
dealer_log = pd.read_csv('dealer_import_log.csv')

recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['effective_dt'] = pd.to_datetime(recharges['effective_event_date'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date
recharges['effective_date'] = recharges['effective_dt'].dt.date

print("=== 1. DEALER SUMMARY IN RECHARGES ===")
print(recharges['dealer_id'].value_counts(dropna=False))

print("\n=== 2. COMPARE RECHARGES WITH DEALER IMPORT LOG ===")
for idx, row in dealer_log.iterrows():
    file_id = row['file_id']
    dlr = row['dealer_id']
    posted_ts = row['posted_at']
    # Filter recharges matching dealer and posted_at
    match = recharges[(recharges['dealer_id'] == dlr) & (recharges['posted_at'] == posted_ts)]
    
    # Check row count
    row_count_match = len(match) == row['rows_accepted']
    # Check cash total sum
    calc_sum = round(match['amount_usd'].sum(), 2)
    sum_match = abs(calc_sum - row['cash_total_usd']) < 0.01
    
    if not (row_count_match and sum_match):
        print(f"MISMATCH in batch {file_id} ({dlr}): Log rows={row['rows_accepted']}, Recharges rows={len(match)}; Log cash={row['cash_total_usd']}, Calc cash={calc_sum}")

print("Batch-level check complete (if no mismatches printed above, all batch totals match perfectly!).")

print("\n=== 3. CHECK FOR DUPLICATE SOURCE EVENT IDS OR RECHARGE IDS ===")
print("Duplicate recharge_ids in recharges.csv:", recharges['recharge_id'].duplicated().sum())
print("Duplicate source_event_ids in recharges.csv:", recharges['source_event_id'].duplicated().sum())

print("\n=== 4. CHECK FOR DUPLICATE SUBSCRIBER RENEWALS / REVENUE ===")
# Check if any subscriber has multiple recharges with overlapping effective dates or same effective date
dealer_recharges = recharges[recharges['dealer_id'].notnull()].copy()
print(f"Total dealer recharges: {len(dealer_recharges)}")

# Duplicate (subscriber_id, effective_event_date)
sub_eff_dups = dealer_recharges[dealer_recharges.duplicated(subset=['subscriber_id', 'effective_event_date'], keep=False)]
print(f"Dealer recharges with duplicate subscriber_id and effective_event_date: {len(sub_eff_dups)}")

# Check overall recharges duplicate (subscriber_id, effective_event_date)
all_sub_eff_dups = recharges[recharges.duplicated(subset=['subscriber_id', 'effective_event_date'], keep=False)]
print(f"All recharges with duplicate subscriber_id and effective_event_date: {len(all_sub_eff_dups)}")

print("\n=== 5. MAY 31 SPECIFIC ANALYSIS ===")
may_dealer_recharges = dealer_recharges[dealer_recharges['posted_date'] == pd.to_datetime('2026-05-31').date()]
print(f"May 31 dealer recharges count: {len(may_dealer_recharges)}")
print("May 31 dealer recharges details:")
print(may_dealer_recharges[['recharge_id', 'subscriber_id', 'dealer_id', 'effective_event_date', 'posted_at', 'amount_usd', 'plan_id', 'term_days']])

# Check subscriber history for those who renewed via dealer on May 31
may_subscribers = may_dealer_recharges['subscriber_id'].unique()
print(f"\nUnique subscribers in May 31 dealer batch: {len(may_subscribers)}")

may_subs_all_history = recharges[recharges['subscriber_id'].isin(may_subscribers)].sort_values(by=['subscriber_id', 'effective_event_date'])
print("\nSubscriber history for May 31 dealer batch subscribers (first 20 rows):")
print(may_subs_all_history[['subscriber_id', 'recharge_id', 'effective_event_date', 'posted_at', 'amount_usd', 'plan_id', 'term_days', 'dealer_id']].to_string())

