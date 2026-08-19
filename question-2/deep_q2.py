import pandas as pd
import json

# Load ivr_interactions.jsonl into dataframe
records = []
with open('ivr_interactions.jsonl', 'r') as f:
    for line in f:
        records.append(json.loads(line))

ivr_df = pd.DataFrame(records)
tickets_df = pd.read_csv('tickets.csv')
service_df = pd.read_csv('service_events.csv')

print("=== IVR INTERACTIONS OVERVIEW ===")
print(f"Total IVR sessions: {len(ivr_df)}")
print("Pilot versions:", ivr_df['pilot_version'].value_counts())
print("\nOutcomes:", ivr_df['outcome'].value_counts())
print("\nTerminal stages:", ivr_df['terminal_stage'].value_counts())
print("\nError codes:", ivr_df['error_code'].value_counts(dropna=False))

# Convert timestamps
ivr_df['started_dt'] = pd.to_datetime(ivr_df['started_at'])
ivr_df['started_date'] = ivr_df['started_dt'].dt.date

tickets_df['created_dt'] = pd.to_datetime(tickets_df['created_at'])
tickets_df['created_date'] = tickets_df['created_dt'].dt.date

print("\n=== PILOT VERSION BY REGION AND DATE ===")
print(pd.crosstab(ivr_df['region'], ivr_df['pilot_version']))

print("\n=== WHEN WAS NOVA_IVR DEPLOYED IN SOUTH (S)? ===")
south_ivr = ivr_df[ivr_df['region'] == 'S']
print(pd.crosstab(south_ivr['started_date'], south_ivr['pilot_version']))

print("\n=== IVR OUTCOMES IN SOUTH REGION BY PILOT VERSION ===")
print(pd.crosstab(south_ivr['pilot_version'], south_ivr['outcome']))

print("\n=== IVR TERMINAL STAGES IN SOUTH REGION BY PILOT VERSION ===")
print(pd.crosstab(south_ivr['pilot_version'], south_ivr['terminal_stage']))

print("\n=== ERROR CODES IN SOUTH REGION BY PILOT VERSION ===")
print(pd.crosstab(south_ivr['pilot_version'], south_ivr['error_code'].fillna('NONE')))

print("\n=== TICKETS CREATED IN SOUTH REGION OVER TIME ===")
south_tickets = tickets_df[tickets_df['region'] == 'S']
print(f"Total South tickets: {len(south_tickets)}")
print("South tickets count by created_date:")
print(south_tickets.groupby('created_date').size())

