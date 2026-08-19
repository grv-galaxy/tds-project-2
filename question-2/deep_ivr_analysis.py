import pandas as pd
import json

records = []
with open('ivr_interactions.jsonl', 'r') as f:
    for line in f:
        records.append(json.loads(line))

ivr_df = pd.DataFrame(records)
ivr_df['started_dt'] = pd.to_datetime(ivr_df['started_at'])
ivr_df['started_date'] = ivr_df['started_dt'].dt.date

service_df = pd.read_csv('service_events.csv')
service_df['start_dt'] = pd.to_datetime(service_df['start_time'])
service_df['start_date'] = service_df['start_dt'].dt.date

print("=== 1. SERVICE EVENTS BY REGION & DATE ===")
print(service_df.groupby('region').size())

south_service = service_df[service_df['region'] == 'S'].sort_values('start_time')
print("\nSouth Service Events:")
print(south_service[['event_id', 'city', 'start_time', 'end_time', 'severity', 'affected_accounts_est', 'event_type']].to_string())

print("\n=== 2. IVR SESSIONS IN SOUTH REGION UNDER NOVA-S1 BY TERMINAL STAGE & OUTCOME ===")
south_nova = ivr_df[(ivr_df['region']=='S') & (ivr_df['pilot_version']=='NOVA-S1')]
print(pd.crosstab(south_nova['terminal_stage'], south_nova['outcome'], margins=True))

print("\n=== 3. IVR ERROR CODES BY TERMINAL STAGE IN NOVA-S1 ===")
print(pd.crosstab(south_nova['terminal_stage'], south_nova['error_code'].fillna('NONE')))

print("\n=== 4. IVR ABANDONMENT AND ERROR RATES BEFORE VS AFTER NOVA LAUNCH IN SOUTH ===")
south_legacy = ivr_df[(ivr_df['region']=='S') & (ivr_df['pilot_version']=='LEGACY')]

print("LEGACY (South):")
print(south_legacy['outcome'].value_counts(normalize=True).round(3)*100)

print("\nNOVA-S1 (South):")
print(south_nova['outcome'].value_counts(normalize=True).round(3)*100)

print("\n=== 5. SESSIONS ENDING AT OR BEFORE AUTHENTICATE STAGE IN NOVA-S1 ===")
auth_stage_nova = south_nova[south_nova['terminal_stage'] == 'authenticate']
print(f"Total sessions ending at authenticate stage in NOVA-S1: {len(auth_stage_nova)} ({len(auth_stage_nova)/len(south_nova)*100:.1f}%)")
print("Outcomes of sessions ending at authenticate stage:")
print(auth_stage_nova['outcome'].value_counts())
print("Error codes of sessions ending at authenticate stage:")
print(auth_stage_nova['error_code'].value_counts(dropna=False))

print("\n=== 6. RESOLVED OUTCOMES IN NOVA-S1: WHAT STAGES ARE THEY HITTING? ===")
nova_resolved = south_nova[south_nova['outcome'] == 'RESOLVED']
print("Terminal stages for RESOLVED sessions in NOVA-S1:")
print(nova_resolved['terminal_stage'].value_counts())

print("\n=== 7. DURATION OF SESSIONS IN NOVA-S1 BY OUTCOME ===")
print(south_nova.groupby('outcome')['duration_seconds'].describe().round(1))

