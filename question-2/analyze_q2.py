import pandas as pd
import json

# Load service_events.csv
service_events = pd.read_csv('service_events.csv')
print("=== SERVICE EVENTS INFO ===")
print(service_events.info())
print(service_events.head(10))

# Load tickets.csv
tickets = pd.read_csv('tickets.csv')
print("\n=== TICKETS INFO ===")
print(tickets.info())
print(tickets.head(10))

# Inspect ivr_interactions.jsonl
print("\n=== IVR INTERACTIONS SAMPLE ===")
with open('ivr_interactions.jsonl', 'r') as f:
    for i in range(10):
        line = f.readline()
        if not line:
            break
        data = json.loads(line)
        print(data)

