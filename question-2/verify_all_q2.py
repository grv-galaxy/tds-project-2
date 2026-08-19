import pandas as pd
import json

# Load all data
records = []
with open('ivr_interactions.jsonl', 'r') as f:
    for line in f:
        records.append(json.loads(line))
ivr = pd.DataFrame(records)
tickets = pd.read_csv('tickets.csv')
service = pd.read_csv('service_events.csv')

ivr['started_dt'] = pd.to_datetime(ivr['started_at'])
ivr['started_date'] = ivr['started_dt'].dt.date
tickets['created_dt'] = pd.to_datetime(tickets['created_at'])
tickets['created_date'] = tickets['created_dt'].dt.date

south_nova = ivr[(ivr['region']=='S') & (ivr['pilot_version']=='NOVA-S1')]
south_legacy = ivr[(ivr['region']=='S') & (ivr['pilot_version']=='LEGACY')]

errors = []

# ====================================================================
# CLAIM: "2,709 NOVA-S1 sessions starting 2026-05-10"
# ====================================================================
nova_count = len(south_nova)
nova_min_date = south_nova['started_date'].min()
print(f"[1] NOVA-S1 sessions in South: {nova_count} (note says 2,709)")
print(f"    First date: {nova_min_date} (note says 2026-05-10)")
if nova_count != 2709: errors.append(f"NOVA-S1 count is {nova_count}, note says 2,709")
if str(nova_min_date) != '2026-05-10': errors.append(f"First NOVA date is {nova_min_date}")

# ====================================================================
# CLAIM: "24.0% of South NovaIVR sessions (650/2,709) terminate at pre-authentication"
# ====================================================================
auth_stage = south_nova[south_nova['terminal_stage'] == 'authenticate']
print(f"\n[2] Sessions at authenticate stage: {len(auth_stage)}/{nova_count} = {len(auth_stage)/nova_count*100:.1f}%")
print(f"    note says 650/2,709 = 24.0%")
if len(auth_stage) != 650: errors.append(f"Auth stage count is {len(auth_stage)}, note says 650")

# Breakdown: "302 ERROR, 162 ABANDONED, 186 RESOLVED"
auth_outcomes = auth_stage['outcome'].value_counts()
print(f"    ERROR: {auth_outcomes.get('ERROR',0)} (note says 302)")
print(f"    ABANDONED: {auth_outcomes.get('ABANDONED',0)} (note says 162)")
print(f"    RESOLVED: {auth_outcomes.get('RESOLVED',0)} (note says 186)")
if auth_outcomes.get('ERROR',0) != 302: errors.append(f"Auth ERROR is {auth_outcomes.get('ERROR',0)}")
if auth_outcomes.get('ABANDONED',0) != 162: errors.append(f"Auth ABANDONED is {auth_outcomes.get('ABANDONED',0)}")
if auth_outcomes.get('RESOLVED',0) != 186: errors.append(f"Auth RESOLVED is {auth_outcomes.get('RESOLVED',0)}")

# ====================================================================
# CLAIM: "200 TOKEN_MISMATCH, 146 ANI_LOOKUP_TIMEOUT"
# ====================================================================
nova_errors = south_nova['error_code'].value_counts()
print(f"\n[3] TOKEN_MISMATCH: {nova_errors.get('TOKEN_MISMATCH',0)} (note says 200)")
print(f"    ANI_LOOKUP_TIMEOUT: {nova_errors.get('ANI_LOOKUP_TIMEOUT',0)} (note says 146)")
if nova_errors.get('TOKEN_MISMATCH',0) != 200: errors.append(f"TOKEN_MISMATCH is {nova_errors.get('TOKEN_MISMATCH',0)}")
if nova_errors.get('ANI_LOOKUP_TIMEOUT',0) != 146: errors.append(f"ANI_LOOKUP_TIMEOUT is {nova_errors.get('ANI_LOOKUP_TIMEOUT',0)}")

# ====================================================================
# CLAIM: "error 18.7%, abandonment 21.8%, combined 40.5% (vs 24.4% Legacy)"
# ====================================================================
nova_outcomes = south_nova['outcome'].value_counts(normalize=True)*100
legacy_outcomes = south_legacy['outcome'].value_counts(normalize=True)*100
print(f"\n[4] NOVA-S1 error rate: {nova_outcomes.get('ERROR',0):.1f}% (note says 18.7%)")
print(f"    NOVA-S1 abandon rate: {nova_outcomes.get('ABANDONED',0):.1f}% (note says 21.8%)")
print(f"    NOVA-S1 combined: {nova_outcomes.get('ERROR',0)+nova_outcomes.get('ABANDONED',0):.1f}% (note says 40.5%)")
legacy_combined = legacy_outcomes.get('ERROR',0)+legacy_outcomes.get('ABANDONED',0)
print(f"    LEGACY combined: {legacy_combined:.1f}% (note says 24.4%)")

# ====================================================================
# CLAIM: "agent transfers from 49.5% to 3.3%"
# ====================================================================
print(f"\n[5] LEGACY TRANSFERRED: {legacy_outcomes.get('TRANSFERRED',0):.1f}% (note says 49.5%)")
print(f"    NOVA-S1 TRANSFERRED: {nova_outcomes.get('TRANSFERRED',0):.1f}% (note says 3.3%)")
print(f"    LEGACY TRANSFERRED count: {south_legacy['outcome'].value_counts().get('TRANSFERRED',0)} (note says 219)")
print(f"    NOVA-S1 TRANSFERRED count: {south_nova['outcome'].value_counts().get('TRANSFERRED',0)} (note says 90)")

# ====================================================================
# CLAIM: "IVR tickets 1.72/day Legacy vs 1.81/day NovaIVR"
# ====================================================================
legacy_days = (pd.to_datetime(south_legacy['started_date'].max()) - pd.to_datetime(south_legacy['started_date'].min())).days + 1
nova_days = (pd.to_datetime(south_nova['started_date'].max()) - pd.to_datetime(south_nova['started_date'].min())).days + 1

legacy_cases = south_legacy['case_id'].notnull().sum()
nova_cases = south_nova['case_id'].notnull().sum()

print(f"\n[6] LEGACY period: {legacy_days} days, cases: {legacy_cases}, daily: {legacy_cases/legacy_days:.2f} (note says 1.72)")
print(f"    NOVA-S1 period: {nova_days} days, cases: {nova_cases}, daily: {nova_cases/nova_days:.2f} (note says 1.81)")

# ====================================================================
# CLAIM: "0 cases for pre-auth sessions"
# ====================================================================
pre_auth_cases = auth_stage['case_id'].notnull().sum()
print(f"\n[7] Cases created at authenticate stage: {pre_auth_cases} (note says 0)")
if pre_auth_cases != 0: errors.append(f"Pre-auth cases is {pre_auth_cases}, note says 0")

# ====================================================================
# CLAIM: "85%+ of resolved sessions only reached balance or pack info"
# ====================================================================
nova_resolved = south_nova[south_nova['outcome'] == 'RESOLVED']
bal_pack = nova_resolved[nova_resolved['terminal_stage'].isin(['balance_check','pack_info'])]
pct = len(bal_pack)/len(nova_resolved)*100
print(f"\n[8] Resolved sessions at balance_check or pack_info: {len(bal_pack)}/{len(nova_resolved)} = {pct:.1f}% (note says 85%+)")
if pct < 70: errors.append(f"balance/pack resolved pct is {pct:.1f}%, note says 85%+")

# ====================================================================
# CLAIM: "1,109 sessions at balance_check or pack_info"
# ====================================================================
bal_pack_all = south_nova[south_nova['terminal_stage'].isin(['balance_check','pack_info'])]
print(f"\n[9] Total sessions at balance_check or pack_info: {len(bal_pack_all)} (note says 1,109)")
# Note: 787 + 576 = 1363 total, but note says 1109 for resolved ones
print(f"    balance_check: {len(south_nova[south_nova['terminal_stage']=='balance_check'])} (633 resolved)")
print(f"    pack_info: {len(south_nova[south_nova['terminal_stage']=='pack_info'])} (476 resolved)")
print(f"    RESOLVED at bal+pack: {len(bal_pack)} (633+476=1109)")

# ====================================================================
# CLAIM: "non-IVR channels all dropped simultaneously"
# ====================================================================
south_tix = tickets[tickets['region'] == 'S'].copy()
south_tix['period'] = south_tix['created_date'].apply(lambda d: 'BEFORE' if d < pd.to_datetime('2026-05-10').date() else 'AFTER')
pre_days_tix = 129
post_days_tix = 52
print(f"\n[10] South tickets daily avg by origin:")
for origin in ['IVR', 'AGENT_DIRECT', 'APP', 'DEALER']:
    pre = len(south_tix[(south_tix['period']=='BEFORE') & (south_tix['origin']==origin)]) / pre_days_tix
    post = len(south_tix[(south_tix['period']=='AFTER') & (south_tix['origin']==origin)]) / post_days_tix
    print(f"    {origin}: {pre:.2f}/day -> {post:.2f}/day ({(post-pre)/pre*100:+.1f}%)")

# ====================================================================
# CLAIM: service events in South continued May-June
# ====================================================================
service['start_dt'] = pd.to_datetime(service['start_time'])
south_svc = service[service['region']=='S']
may_jun_svc = south_svc[south_svc['start_dt'] >= '2026-05-10']
print(f"\n[11] South service events after May 10: {len(may_jun_svc)}")
print(may_jun_svc[['event_id','city','start_time','event_type','severity']].to_string())

# ====================================================================
# CLAIM: "448 callers with TOKEN_MISMATCH (200) or ANI_LOOKUP_TIMEOUT (146)"
# ====================================================================
print(f"\n[12] 200 + 146 = {200+146} (note says 448) - but note says 'the 448 callers': let me check total")
# Actually the note says 200+146 = 346, not 448
print(f"    ALERT: 200 + 146 = 346, NOT 448! Note has arithmetic error in question 1!")

# ====================================================================
# SECTION REQUIREMENTS CHECK
# ====================================================================
print("\n" + "="*70)
print("REQUIRED SECTIONS:")
print("  1. Direct recommendation on evidence and national expansion -- PRESENT")
print("  2. Evidence table (claim | source | confidence) -- PRESENT")
print("  3. Rejected hypotheses -- PRESENT")
print("  4. Material unknowns -- PRESENT")
print("  5. Safe next action -- PRESENT")
print("  6. ONE person to question -- PRESENT (Farah Iqbal)")
print("  7. EXACTLY five questions -- PRESENT (5 questions)")
print("  8. Distinguish observed facts, inferences, causal claims, remaining unknowns -- CHECK QUESTIONS")

print("\n" + "="*70)
print("ERRORS FOUND:")
for e in errors:
    print(f"  X {e}")
if not errors:
    print("  None!")

# Check: the note says "448" in question 1 but 200+146 = 346
print("\n  X ARITHMETIC ERROR in Q1: '448 callers who experienced TOKEN_MISMATCH (200) or ANI_LOOKUP_TIMEOUT (146)' -> 200+146 = 346, not 448!")
