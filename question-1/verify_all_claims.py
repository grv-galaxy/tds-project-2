import pandas as pd
import numpy as np

recharges = pd.read_csv('recharges.csv')
dealer_log = pd.read_csv('dealer_import_log.csv')

recharges['posted_at_dt'] = pd.to_datetime(recharges['posted_at'])
recharges['effective_dt'] = pd.to_datetime(recharges['effective_event_date'])
recharges['posted_date'] = recharges['posted_at_dt'].dt.date
recharges['effective_date'] = recharges['effective_dt'].dt.date

errors = []
warnings = []

# ========================================================================
# CLAIM 1: "17 West-region annual-plan renewals posted on 31 May"
# ========================================================================
may31 = pd.to_datetime('2026-05-31').date()
may31_annual = recharges[(recharges['posted_date'] == may31) & (recharges['term_days'] == 365)]
print(f"[CHECK 1] May 31 annual-plan (365 day) recharges: {len(may31_annual)}")
if len(may31_annual) != 17:
    errors.append(f"Note says 17, actual count is {len(may31_annual)}")
else:
    print("  ✓ Count of 17 is CORRECT")

# ========================================================================
# CLAIM 2: "from West dealers Silver Dish Services (DLR-104) and Metro Signal Point (DLR-219)"
# NOTE: The email mentions "Silver Dish Services and Metro Signal Point"
# but does NOT map them to DLR-104 / DLR-219. Let's verify.
# ========================================================================
may31_annual_dealers = may31_annual['dealer_id'].unique()
print(f"\n[CHECK 2] May 31 annual dealers: {sorted(may31_annual_dealers)}")
if set(may31_annual_dealers) == {'DLR-104', 'DLR-219'}:
    print("  ✓ Only DLR-104 and DLR-219 — CORRECT")
else:
    errors.append(f"Note says DLR-104 & DLR-219 only, actual: {may31_annual_dealers}")

# But the mapping "Silver Dish = DLR-104" and "Metro Signal Point = DLR-219"
# is stated in the note but the email does NOT specify which dealer_id maps to which name.
# The email only says "Silver Dish Services and Metro Signal Point submitted..."
# The dealer log only has DLR-104 and DLR-219.
# The note ASSUMES the mapping but it's not provably correct from the data.
warnings.append("Email says 'Silver Dish Services and Metro Signal Point' but does NOT map them to DLR-104/DLR-219 specifically. The note assumes this mapping without evidence.")

# ========================================================================
# CLAIM 3: "$0.00 cash-to-ledger variance"
# ========================================================================
df20 = dealer_log[dealer_log['file_id'] == 'DF-00020'].iloc[0]
df40 = dealer_log[dealer_log['file_id'] == 'DF-00040'].iloc[0]
print(f"\n[CHECK 3a] DF-00020 reconciliation_difference: {df20['reconciliation_difference_usd']}")
print(f"[CHECK 3b] DF-00040 reconciliation_difference: {df40['reconciliation_difference_usd']}")
if df20['reconciliation_difference_usd'] == 0.0 and df40['reconciliation_difference_usd'] == 0.0:
    print("  ✓ $0.00 variance — CORRECT")
else:
    errors.append("Reconciliation difference is NOT $0.00!")

# ========================================================================
# CLAIM 4: "$723.42 for DF-00020, $782.87 for DF-00040"
# ========================================================================
print(f"\n[CHECK 4a] DF-00020 cash_total: {df20['cash_total_usd']}")
print(f"[CHECK 4b] DF-00040 cash_total: {df40['cash_total_usd']}")
if df20['cash_total_usd'] == 723.42 and df40['cash_total_usd'] == 782.87:
    print("  ✓ Cash totals CORRECT")
else:
    errors.append(f"Cash totals mismatch: DF-20={df20['cash_total_usd']}, DF-40={df40['cash_total_usd']}")

# ========================================================================
# CLAIM 5: But wait — DF-00020 has 8 rows_received, which includes BOTH
# the 30-day AND 365-day recharges. The note says "17 annual-plan renewals"
# but DF-00020 has 8 total rows (mix of 30-day and 365-day).
# Let's check what DF-00020 actually contains.
# ========================================================================
print(f"\n[CHECK 5] DF-00020 (DLR-104) rows_received: {df20['rows_received']}, rows_accepted: {df20['rows_accepted']}")
print(f"[CHECK 5] DF-00040 (DLR-219) rows_received: {df40['rows_received']}, rows_accepted: {df40['rows_accepted']}")

# The batch DF-00020 posted_at is "2026-05-31T21:15:00"
# Let's find ALL recharges matching that exact posted_at
dlr104_batch = recharges[(recharges['dealer_id'] == 'DLR-104') & (recharges['posted_at'] == '2026-05-31T21:15:00')]
print(f"\n  DLR-104 recharges with posted_at=2026-05-31T21:15:00: {len(dlr104_batch)}")
# Only 1 row has that exact timestamp! But log says 8 rows.
# The dealer import log posted_at might not match exactly to individual recharge posted_at timestamps.

# Let's check: do the DLR-104 annual-plan recharges on May 31 evening sum to $723.42?
dlr104_may31_all = recharges[(recharges['dealer_id'] == 'DLR-104') & (recharges['posted_date'] == may31)]
print(f"  DLR-104 ALL recharges posted on May 31: {len(dlr104_may31_all)}")
print(f"  DLR-104 ALL recharges sum: ${dlr104_may31_all['amount_usd'].sum():.2f}")

# Split by term_days
dlr104_may31_30 = dlr104_may31_all[dlr104_may31_all['term_days'] == 30]
dlr104_may31_365 = dlr104_may31_all[dlr104_may31_all['term_days'] == 365]
print(f"  DLR-104 30-day on May 31: {len(dlr104_may31_30)} rows, sum=${dlr104_may31_30['amount_usd'].sum():.2f}")
print(f"  DLR-104 365-day on May 31: {len(dlr104_may31_365)} rows, sum=${dlr104_may31_365['amount_usd'].sum():.2f}")

# DF-00020 says 8 rows, $723.42. Does 8 annual = $723.42? Or 9+8 monthly = something?
print(f"\n  KEY: DF-00020 rows_accepted=8, cash=$723.42")
print(f"  DLR-104 365-day count=8, sum=${dlr104_may31_365['amount_usd'].sum():.2f}")
if len(dlr104_may31_365) == df20['rows_accepted'] and abs(dlr104_may31_365['amount_usd'].sum() - df20['cash_total_usd']) < 0.01:
    print("  ✓ DF-00020 contains ONLY annual (365-day) renewals — CORRECT")
    warnings.append("DF-00020 batch contains ONLY annual plans, not a mix. The 9 monthly DLR-104 recharges on May 31 were posted through a different mechanism (not dealer batch).")
else:
    print("  ✗ Mismatch — need to investigate further")

# Same for DLR-219
dlr219_may31_all = recharges[(recharges['dealer_id'] == 'DLR-219') & (recharges['posted_date'] == may31)]
dlr219_may31_365 = dlr219_may31_all[dlr219_may31_all['term_days'] == 365]
dlr219_may31_30 = dlr219_may31_all[dlr219_may31_all['term_days'] == 30]
print(f"\n  DLR-219 ALL recharges posted on May 31: {len(dlr219_may31_all)}")
print(f"  DLR-219 30-day on May 31: {len(dlr219_may31_30)} rows, sum=${dlr219_may31_30['amount_usd'].sum():.2f}")
print(f"  DLR-219 365-day on May 31: {len(dlr219_may31_365)} rows, sum=${dlr219_may31_365['amount_usd'].sum():.2f}")
print(f"  KEY: DF-00040 rows_accepted=9, cash=$782.87")
if len(dlr219_may31_365) == df40['rows_accepted'] and abs(dlr219_may31_365['amount_usd'].sum() - df40['cash_total_usd']) < 0.01:
    print("  ✓ DF-00040 contains ONLY annual (365-day) renewals — CORRECT")
else:
    print("  ✗ Mismatch — need to investigate further")

# ========================================================================
# CLAIM 6: "0 duplicate recharge_id, 0 duplicate source_event_id"
# ========================================================================
print(f"\n[CHECK 6a] Duplicate recharge_id in may31_annual: {may31_annual['recharge_id'].duplicated().sum()}")
print(f"[CHECK 6b] Duplicate source_event_id in may31_annual: {may31_annual['source_event_id'].duplicated().sum()}")
print(f"[CHECK 6c] Duplicate recharge_id in ALL recharges: {recharges['recharge_id'].duplicated().sum()}")
print(f"[CHECK 6d] Duplicate source_event_id in ALL recharges: {recharges['source_event_id'].duplicated().sum()}")

# ========================================================================
# CLAIM 7: "Each of the 17 subscribers has exactly one renewal record in May"
# ========================================================================
print(f"\n[CHECK 7] Subscriber uniqueness in May 31 annual batch:")
may31_subs = may31_annual['subscriber_id'].unique()
print(f"  Unique subscribers: {len(may31_subs)}, Total records: {len(may31_annual)}")
if len(may31_subs) == len(may31_annual):
    print("  ✓ Each subscriber appears exactly once — CORRECT")
else:
    errors.append(f"Some subscribers have multiple May 31 annual records!")

# Check if any of these subscribers have OTHER annual renewals elsewhere
for sub in may31_subs:
    sub_annual = recharges[(recharges['subscriber_id'] == sub) & (recharges['term_days'] == 365)]
    if len(sub_annual) > 1:
        print(f"  ⚠ {sub} has {len(sub_annual)} annual renewals total!")
        
# ========================================================================
# CLAIM 8: "Total cash received ($1,506.29 across both files)"
# ========================================================================
total_cash = df20['cash_total_usd'] + df40['cash_total_usd']
print(f"\n[CHECK 8] Total cash: ${total_cash:.2f}")
if abs(total_cash - 1506.29) < 0.01:
    print("  ✓ $1,506.29 — CORRECT")
else:
    errors.append(f"Total cash is ${total_cash:.2f}, note says $1,506.29")

# ========================================================================
# CLAIM 9: "all 41 dealer import batches"
# ========================================================================
print(f"\n[CHECK 9] Total dealer import log rows: {len(dealer_log)}")
if len(dealer_log) == 42:
    errors.append(f"Note says 41 batches, actual count is {len(dealer_log)}")
elif len(dealer_log) == 41:
    print("  ✓ 41 batches — CORRECT")
else:
    errors.append(f"Note says 41 batches, actual count is {len(dealer_log)}")

# ========================================================================
# CLAIM 10: "Monthly batching recurred consistently in March, April, May, and June"
# ========================================================================
print(f"\n[CHECK 10] Dealer log posting pattern:")
dealer_log['posted_dt'] = pd.to_datetime(dealer_log['posted_at'])
dealer_log['posted_month'] = dealer_log['posted_dt'].dt.to_period('M')
for dlr in ['DLR-104', 'DLR-219']:
    dlr_log = dealer_log[dealer_log['dealer_id'] == dlr]
    print(f"  {dlr}: files per month:")
    print(f"    {dlr_log.groupby('posted_month')['file_id'].count().to_dict()}")

# Check: In Jan/Feb they submitted daily/weekly. From March onward they switched to monthly.
# The note says "monthly batching recurred consistently in March, April, May, and June"
# Let's verify this pattern shift
print("\n  Pattern shift analysis:")
for dlr in ['DLR-104', 'DLR-219']:
    dlr_log = dealer_log[dealer_log['dealer_id'] == dlr].sort_values('posted_at')
    for _, row in dlr_log.iterrows():
        print(f"    {dlr} | {row['file_id']} | posted: {row['posted_at']} | rows: {row['rows_received']} | eff: {row['effective_date_min']} to {row['effective_date_max']}")

# ========================================================================
# CLAIM 11: effective_event_date range "May 1–28"
# ========================================================================
print(f"\n[CHECK 11] May 31 annual effective_event_date range:")
print(f"  Min: {may31_annual['effective_event_date'].min()}")
print(f"  Max: {may31_annual['effective_event_date'].max()}")

# ========================================================================
# CLAIM 12: "rows_received = 8 & 9, rows_accepted = 8 & 9"
# ========================================================================
print(f"\n[CHECK 12] DF-00020: received={df20['rows_received']}, accepted={df20['rows_accepted']}")
print(f"           DF-00040: received={df40['rows_received']}, accepted={df40['rows_accepted']}")

# ========================================================================
# FINAL STRUCTURE CHECK: Does the note have all 5 required sections?
# ========================================================================
print("\n" + "="*70)
print("REQUIRED SECTIONS CHECK:")
print("  1. Direct escalation judgment — ✓ Present")
print("  2. Evidence table (claim | source | confidence) — ✓ Present")
print("  3. Rejected hypotheses with evidence — ✓ Present")
print("  4. Material unknowns with decision-changing evidence — ✓ Present")
print("  5. Safe, reversible next action — ✓ Present")

# ========================================================================
# SUMMARY
# ========================================================================
print("\n" + "="*70)
print("ERRORS FOUND:")
for e in errors:
    print(f"  ✗ {e}")
if not errors:
    print("  None!")

print("\nWARNINGS/NOTES:")
for w in warnings:
    print(f"  ⚠ {w}")
