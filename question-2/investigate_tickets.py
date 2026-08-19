import pandas as pd
import json

tickets_df = pd.read_csv('tickets.csv')
tickets_df['created_dt'] = pd.to_datetime(tickets_df['created_at'])
tickets_df['created_date'] = tickets_df['created_dt'].dt.date

records = []
with open('ivr_interactions.jsonl', 'r') as f:
    for line in f:
        records.append(json.loads(line))
ivr_df = pd.DataFrame(records)
ivr_df['started_dt'] = pd.to_datetime(ivr_df['started_at'])
ivr_df['started_date'] = ivr_df['started_dt'].dt.date

print("=== TICKETS ORIGIN BREAKDOWN OVERALL ===")
print(tickets_df['origin'].value_counts())

print("\n=== TICKETS BY REGION ===")
print(tickets_df['region'].value_counts())

print("\n=== SOUTH TICKETS BY ORIGIN BEFORE VS AFTER MAY 10 ===")
south_tickets = tickets_df[tickets_df['region'] == 'S'].copy()
south_tickets['period'] = south_tickets['created_date'].apply(lambda d: 'BEFORE_MAY_10' if d < pd.to_datetime('2026-05-10').date() else 'AFTER_MAY_10')

print(pd.crosstab(south_tickets['period'], south_tickets['origin']))

print("\n=== DAILY AVERAGE SOUTH TICKETS BY ORIGIN ===")
pre_days = 129 # Jan 1 - May 9
post_days = 52 # May 10 - Jun 30

pre_tix = south_tickets[south_tickets['period'] == 'BEFORE_MAY_10']
post_tix = south_tickets[south_tickets['period'] == 'AFTER_MAY_10']

print("BEFORE May 10 (129 days):")
print((pre_tix['origin'].value_counts() / pre_days).round(3))
print(f"Total Daily Tickets Before: {len(pre_tix)/pre_days:.2f}")

print("\nAFTER May 10 (52 days):")
print((post_tix['origin'].value_counts() / post_days).round(3))
print(f"Total Daily Tickets After: {len(post_tix)/post_days:.2f}")

print("\n=== SOUTH TICKETS BY ISSUE_TYPE BEFORE VS AFTER MAY 10 ===")
print(pd.crosstab(south_tickets['period'], south_tickets['issue_type']))

print("\n=== ALL REGIONS DAILY TICKETS BEFORE VS AFTER MAY 10 ===")
all_tix = tickets_df.copy()
all_tix['period'] = all_tix['created_date'].apply(lambda d: 'BEFORE_MAY_10' if d < pd.to_datetime('2026-05-10').date() else 'AFTER_MAY_10')

for reg in ['N', 'S', 'E', 'W']:
    reg_pre = len(all_tix[(all_tix['region']==reg) & (all_tix['period']=='BEFORE_MAY_10')]) / pre_days
    reg_post = len(all_tix[(all_tix['region']==reg) & (all_tix['period']=='AFTER_MAY_10')]) / post_days
    print(f"Region {reg}: Before = {reg_pre:.2f}/day, After = {reg_post:.2f}/day")

