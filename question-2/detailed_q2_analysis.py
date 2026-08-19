import pandas as pd
import json

# Load data
records = []
with open('ivr_interactions.jsonl', 'r') as f:
    for line in f:
        records.append(json.loads(line))

ivr_df = pd.DataFrame(records)
tickets_df = pd.read_csv('tickets.csv')
service_df = pd.read_csv('service_events.csv')

ivr_df['started_dt'] = pd.to_datetime(ivr_df['started_at'])
ivr_df['started_date'] = ivr_df['started_dt'].dt.date

tickets_df['created_dt'] = pd.to_datetime(tickets_df['created_at'])
tickets_df['created_date'] = tickets_df['created_dt'].dt.date

print("=== 1. EXACT NOVA-S1 LAUNCH DATE ===")
legacy_dates = ivr_df[(ivr_df['region']=='S') & (ivr_df['pilot_version']=='LEGACY')]['started_date']
nova_dates = ivr_df[(ivr_df['region']=='S') & (ivr_df['pilot_version']=='NOVA-S1')]['started_date']

print("Last LEGACY session date in South:", legacy_dates.max())
print("First NOVA-S1 session date in South:", nova_dates.min())

print("\n=== 2. LINKAGE BETWEEN IVR SESSIONS AND TICKETS ===")
print("Total tickets with case_id in tickets.csv:", tickets_df['case_id'].nunique())
print("Total IVR sessions with non-null case_id:", ivr_df['case_id'].notnull().sum())

# Are tickets in tickets.csv 1-to-1 with IVR sessions that created cases?
ivr_cases = set(ivr_df['case_id'].dropna().unique())
ticket_cases = set(tickets_df['case_id'].unique())

print("Cases in IVR but not in tickets.csv:", len(ivr_cases - ticket_cases))
print("Cases in tickets.csv but not in IVR:", len(ticket_cases - ivr_cases))

print("\n=== 3. CASE CREATION RULES IN IVR ===")
print("Outcomes of IVR sessions with case_id:")
print(ivr_df[ivr_df['case_id'].notnull()]['outcome'].value_counts())

print("Terminal stages of IVR sessions with case_id:")
print(ivr_df[ivr_df['case_id'].notnull()]['terminal_stage'].value_counts())

print("\nOutcomes of IVR sessions WITHOUT case_id:")
print(ivr_df[ivr_df['case_id'].isnull()]['outcome'].value_counts())

print("Terminal stages of IVR sessions WITHOUT case_id:")
print(ivr_df[ivr_df['case_id'].isnull()]['terminal_stage'].value_counts())

print("\n=== 4. TICKET CREATION RATE BEFORE VS AFTER NOVA-S1 LAUNCH IN SOUTH ===")
south_pre = ivr_df[(ivr_df['region']=='S') & (ivr_df['pilot_version']=='LEGACY')]
south_post = ivr_df[(ivr_df['region']=='S') & (ivr_df['pilot_version']=='NOVA-S1')]

print(f"Pre-Nova (LEGACY) South IVR sessions: {len(south_pre)}")
print(f"Pre-Nova South tickets created: {south_pre['case_id'].notnull().sum()} ({south_pre['case_id'].notnull().mean()*100:.1f}%)")

print(f"Post-Nova (NOVA-S1) South IVR sessions: {len(south_post)}")
print(f"Post-Nova South tickets created: {south_post['case_id'].notnull().sum()} ({south_post['case_id'].notnull().mean()*100:.1f}%)")

print("\n=== 5. DAILY AVERAGE COMPARISON FOR SOUTH REGION ===")
pre_days = (pd.to_datetime(legacy_dates.max()) - pd.to_datetime(legacy_dates.min())).days + 1
post_days = (pd.to_datetime(nova_dates.max()) - pd.to_datetime(nova_dates.min())).days + 1

print(f"LEGACY period in South: {legacy_dates.min()} to {legacy_dates.max()} ({pre_days} days)")
print(f"  Daily IVR sessions: {len(south_pre) / pre_days:.2f}")
print(f"  Daily cases/tickets: {south_pre['case_id'].notnull().sum() / pre_days:.2f}")

print(f"NOVA-S1 period in South: {nova_dates.min()} to {nova_dates.max()} ({post_days} days)")
print(f"  Daily IVR sessions: {len(south_post) / post_days:.2f}")
print(f"  Daily cases/tickets: {south_post['case_id'].notnull().sum() / post_days:.2f}")

