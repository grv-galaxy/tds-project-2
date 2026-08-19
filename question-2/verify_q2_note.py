import sys

q2_diagnostic_note = """# Customer Care Diagnostic Note: NovaIVR South Pilot Assessment & Expansion Decision

## 1. Direct Recommendation & Judgment

**Recommendation: DO NOT EXPAND THE NOVAIVR PILOT NATIONALLY AT THIS TIME.**

**Assessment:** The drop in South-region complaint cases is **not evidence of improved customer experience**. Instead, it is an artifact of technical defect-driven ticket suppression and reporting distortion. Under NovaIVR (NOVA-S1), 40.5% of IVR sessions end in errors or caller abandonments, with 24.0% terminating at the pre-authentication stage due to token mismatches and ANI lookup timeouts. Because CareDesk case logging requires post-authentication customer context, callers trapped or dropped pre-authentication fail to generate complaint tickets. Furthermore, 85%+ of "contained/resolved" sessions merely hear balance/pack prompts without resolving underlying issues. National expansion must be halted until authentication failures are resolved and call routing controls are restored.

---

## 2. Evidence Table

| Claim | Source | Confidence |
| :--- | :--- | :--- |
| NovaIVR pilot (NOVA-S1) deployed exclusively in South region on 10 May 2026 | `ivr_interactions.jsonl` (2,709 NOVA-S1 sessions starting 2026-05-10) | High |
| Sessions ending pre-authentication are omitted from CareDesk ticket reporting | `email-ivr-pilot.eml` (Farah Iqbal email) & `ivr_interactions.jsonl` (0 cases for pre-auth sessions) | High |
| 24.0% of South NovaIVR sessions (650/2,709) terminate at pre-authentication stage | `ivr_interactions.jsonl` (`terminal_stage = authenticate`: 302 ERROR, 162 ABANDONED, 186 RESOLVED) | High |
| Technical authentication errors surged under NovaIVR (200 `TOKEN_MISMATCH`, 146 `ANI_LOOKUP_TIMEOUT`) | `ivr_interactions.jsonl` (`error_code` breakdown for NOVA-S1 vs LEGACY) | High |
| Combined error (18.7%) and abandonment (21.8%) rates reached 40.5% under NovaIVR (vs 24.4% in Legacy) | `ivr_interactions.jsonl` (`outcome` distribution in South pre- vs post-pilot) | High |
| Agent transfers dropped artificially from 49.5% to 3.3% due to blocked `case_create` routing | `ivr_interactions.jsonl` (`outcome = TRANSFERRED`: 219 Legacy vs 90 Nova-S1) & `tickets.csv` | High |

---

## 3. Rejected Hypotheses, Material Unknowns & Safe Next Action

### A. Rejected Hypotheses
1. **Self-Service Success / CX Improvement:** Rejected because IVR complaint tickets created remained flat (1.72/day Legacy vs 1.81/day NovaIVR), while errors and abandonments spiked to 40.5%. Over 85% of "resolved" sessions only reached balance or pack info prompts without completing self-service workflows.
2. **Genuine Reduction in Customer Issues:** Rejected because external service events in South (signal degradation in Hyderabad/Chennai) occurred continuously throughout May–June 2026, confirming customer needs remained constant.
3. **Agent Availability Bottleneck:** Rejected because non-IVR channels (App, Agent Direct, Dealer) all dropped simultaneously, reflecting forced routing into NovaIVR where callers got stuck before ticket creation.

### B. Material Unknowns
1. **Repeat Call & Channel Spillover Rate:** CDR data needed to verify whether callers experiencing pre-authentication errors gave up or retried via other channels.
2. **True CSAT / NPS Scores:** Post-interaction survey data needed to assess satisfaction among callers terminating at `balance_check` or `pack_info`.
3. **Engineering Root Cause & Fix Timeline:** Technical logs needed to verify when `TOKEN_MISMATCH` and `ANI_LOOKUP_TIMEOUT` failures will be patched below 1%.

### C. Safe, Reversible Next Action
**Action:** Implement an automatic fallback route in NovaIVR transferring callers directly to an agent queue after a single authentication failure or 45 seconds of inactivity, while updating the containment dashboard to include pre-authentication outcomes.

**Safety & Reversibility:** Configured via IVR routing rules without altering database schemas or software builds; easily reverted or adjusted based on queue wait times.

---

## 4. Person to Question & Five Specific Questions

**Person Chosen:** **Farah Iqbal** (Director, Customer Care Operations)

**Rationale:** Farah oversees contact-centre performance, the South IVR pilot, containment dashboard definitions, and call routing logic.

**Five Specific Questions:**

1. **Pre-Authentication Error Records:** What specific logs track the 448 callers who experienced `TOKEN_MISMATCH` (200) or `ANI_LOOKUP_TIMEOUT` (146) errors during the South pilot, and how are these technical failures reconciled against operational SLAs?
2. **Containment Metric Definition:** What exact business rules define a session as "RESOLVED" on the containment dashboard when a caller terminates at `authenticate` (186 sessions) or `issue_menu` (146 sessions) without accessing self-service?
3. **Repeat Contact Tracking:** What proportion of callers who abandoned during pre-authentication (162 sessions) or experienced an IVR error (507 sessions) initiated a repeat contact within 24 to 72 hours across any channel?
4. **Agent Transfer Fallback Logic:** Under what specific conditions and threshold settings does NovaIVR permit a caller to request an agent transfer before successfully completing subscriber authentication?
5. **Sampled Call Audit Records:** What do qualitative call audit records show regarding customer intent and resolution outcomes for the 1,109 sessions that ended at `balance_check` or `pack_info` under NovaIVR?"""

print(f"Total Character Count: {len(q2_diagnostic_note)}")
if 200 <= len(q2_diagnostic_note) <= 6000:
    print("Character count is WITHIN required bounds (200 - 6000 chars)!")
else:
    print("WARNING: Character count out of bounds!")

with open('diagnostic_note.md', 'w', encoding='utf-8') as f:
    f.write(q2_diagnostic_note)
