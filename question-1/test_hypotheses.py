import pandas as pd

recharges = pd.read_csv('recharges.csv')
dealer_log = pd.read_csv('dealer_import_log.csv')

recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date

# May 31 annual plan records for DLR-104 and DLR-219
may31_annual = recharges[(recharges['posted_date'] == pd.to_datetime('2026-05-31').date()) & (recharges['term_days'] == 365)]

print("=== TEST 1: DUPLICATE REVENUE ===")
print("1a. Duplicate recharge_ids in May 31 annual records:", may31_annual['recharge_id'].duplicated().sum())
print("1b. Duplicate source_event_ids in May 31 annual records:", may31_annual['source_event_id'].duplicated().sum())
print("1c. Checking if any May 31 annual subscriber has another recharge with the same effective date:")
dup_subs = 0
for idx, row in may31_annual.iterrows():
    sub_id = row['subscriber_id']
    eff_date = row['effective_event_date']
    matches = recharges[(recharges['subscriber_id'] == sub_id) & (recharges['effective_event_date'] == eff_date)]
    if len(matches) > 1:
        dup_subs += 1
        print(f"  Subscriber {sub_id} has multiple recharges on {eff_date}:")
        print(matches[['recharge_id', 'posted_at', 'amount_usd', 'plan_id', 'dealer_id']])
print(f"Total subscribers with duplicate effective date recharges: {dup_subs}")

print("\n1d. Checking prior/subsequent annual renewals for these subscribers:")
for idx, row in may31_annual.iterrows():
    sub_id = row['subscriber_id']
    sub_recharges = recharges[recharges['subscriber_id'] == sub_id].sort_values(by='effective_event_date')
    if len(sub_recharges) > 1:
        print(f"Subscriber {sub_id} total recharges count: {len(sub_recharges)}")

print("\n=== TEST 2: MANIPULATED REPORTING ===")
may31_log = dealer_log[dealer_log['file_id'].isin(['DF-00020', 'DF-00040'])]
print("May 31 Log entries:")
print(may31_log[['file_id', 'dealer_id', 'rows_received', 'rows_accepted', 'duplicate_source_event_ids', 'cash_total_usd', 'ledger_total_usd', 'reconciliation_difference_usd', 'status']])

dlr104_recharges_sum = recharges[(recharges['dealer_id'] == 'DLR-104') & (recharges['posted_date'] == pd.to_datetime('2026-05-31').date()) & (recharges['term_days'] == 365)]['amount_usd'].sum()
dlr219_recharges_sum = recharges[(recharges['dealer_id'] == 'DLR-219') & (recharges['posted_date'] == pd.to_datetime('2026-05-31').date()) & (recharges['term_days'] == 365)]['amount_usd'].sum()

print(f"DF-00020 (DLR-104): Log Cash = {may31_log[may31_log['file_id']=='DF-00020']['cash_total_usd'].values[0]}, Recharges Sum = {dlr104_recharges_sum:.2f}")
print(f"DF-00040 (DLR-219): Log Cash = {may31_log[may31_log['file_id']=='DF-00040']['cash_total_usd'].values[0]}, Recharges Sum = {dlr219_recharges_sum:.2f}")

print("\n=== TEST 3: PIPELINE DEFECT ===")
print("Dropped rows in DF-00020:", may31_log[may31_log['file_id']=='DF-00020']['rows_received'].values[0] - may31_log[may31_log['file_id']=='DF-00020']['rows_accepted'].values[0])
print("Dropped rows in DF-00040:", may31_log[may31_log['file_id']=='DF-00040']['rows_received'].values[0] - may31_log[may31_log['file_id']=='DF-00040']['rows_accepted'].values[0])
print("Reconciliation differences in all dealer log files non-zero count:", (dealer_log['reconciliation_difference_usd'] != 0).sum())

print("\n=== TEST 4: NO MATERIAL ISSUE VALIDATION ===")
print(f"Total annual plan records posted May 31: {len(may31_annual)}")
print(f"Effective date min: {may31_annual['effective_event_date'].min()}, max: {may31_annual['effective_event_date'].max()}")
print("Are effective dates within May 2026?", (may31_annual['effective_event_date'] >= '2026-05-01').all() and (may31_annual['effective_event_date'] <= '2026-05-31').all())

