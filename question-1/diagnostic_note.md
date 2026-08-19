# Retention Analytics Diagnostic Note: West Region May 31 Annual-Plan Renewal Cluster

## 1. Direct Escalation Judgment
**Judgment: NO MATERIAL ISSUE**

**Escalation Determination:** No escalation required. The flagged cluster of 17 West-region annual-plan renewals posted on 31 May 2026 represents legitimate, contractually permitted batch-processed dealer renewals from DLR-104 (8 records, $723.42) and DLR-219 (9 records, $782.87) — the two West dealers identified in the email as Silver Dish Services and Metro Signal Point. All 17 transactions fully reconcile: $0.00 cash-to-ledger variance, zero duplicate source events, 100% row acceptance, and effective dates spanning May 1–28 (preceding the May 31 posting date).

---

## 2. Evidence Table

| Claim | Source | Confidence |
| :--- | :--- | :--- |
| Dealer batch files use month-end `posted_at` while retaining original `effective_event_date` | Email assertion — **verified**: all 17 records show `effective_event_date` 3–30 days before the May 31 `posted_at` (`recharges.csv`) | High |
| Cash collections equal ledger postings with $0.00 reconciliation difference | `dealer_import_log.csv`: DF-00020 cash=$723.42 = ledger=$723.42; DF-00040 cash=$782.87 = ledger=$782.87. **Cross-checked**: recharges.csv sums match exactly | High |
| Zero duplicate source events, recharge IDs, or double-billed subscriber renewals | `recharges.csv`: 0 duplicate `source_event_id` (full dataset), 0 duplicate `recharge_id`, 17 unique subscribers in 17 records | High |
| All received batch rows accepted without drops or ingestion errors | `dealer_import_log.csv`: DF-00020 rows_received=8=rows_accepted; DF-00040 rows_received=9=rows_accepted; status=RECONCILED | High |
| Monthly batch submission is a recurring pattern, not a one-off May anomaly | `dealer_import_log.csv`: both DLR-104 and DLR-219 shifted from daily files (Jan–Feb) to single monthly batch files from March onward (Mar, Apr, May, Jun) | High |

---

## 3. Rejected Hypotheses

### A. Rejected Hypothesis: Duplicate Revenue
* **Evidence to Reject:** Cross-dataset testing confirms 0 duplicate `recharge_id`s and 0 duplicate `source_event_id`s across the 17 records. Each of the 17 subscribers (e.g., SWD-0005853, SWD-0005419) has exactly one renewal record in May 2026 with non-overlapping effective dates. Total cash received ($1,506.29 across both files) exactly equals the ledger posting total with $0.00 variance.

### B. Rejected Hypothesis: Manipulated Reporting
* **Evidence to Reject:** Audit of `dealer_import_log.csv` against `recharges.csv` confirms exact alignment: File DF-00020 sum of accepted rows equals $723.42 (8 rows); File DF-00040 sum equals $782.87 (9 rows). Reconciliation differences are $0.00 across all 41 dealer import batches in the log. Monthly batching recurred consistently in March, April, May, and June 2026, confirming standard operating procedure rather than period-end earnings manipulation.

### C. Rejected Hypothesis: Pipeline Defect
* **Evidence to Reject:** DealerDrop batch control checks show 100% acceptance rates (`rows_received == rows_accepted`), zero duplicate source event flags (`duplicate_source_event_ids = 0`), and successful status (`RECONCILED`). The ingestion pipeline correctly preserved transaction-level `effective_event_date` while assigning month-end `posted_at` timestamps.

---

## 4. Material Unknowns & Decision-Changing Evidence

1. **Unknown:** Verification of signed dealer contract amendments for DLR-104 and DLR-219 regarding monthly batch upload permissions.
   * **Evidence that would change decision:** Official legal/audit confirmation that monthly batching was unapproved under active contract terms, which would reclassify the event as a contractual compliance defect (without financial discrepancy).
2. **Unknown:** Subscriber entitlement provisioning timestamps on active DTH decoders relative to `effective_event_date`.
   * **Evidence that would change decision:** Provisioning logs showing subscribers suffered service outages between their actual renewal date (e.g., May 1) and file posting date (May 31), indicating an operational entitlement lag defect.
3. **Unknown:** Physical bank remittance receipts for May dealer commission closes.
   * **Evidence that would change decision:** Bank deposit records showing actual dealer cash remittances differed from the logged $1,506.29, indicating unrecorded cash flow discrepancies.

---

## 5. Safe, Reversible Next Action

**Action:** Add an automated cohort reporting rule in the retention analytics pipeline to attribute dealer annual plan renewals to their transaction month (`effective_event_date`) rather than batch upload timestamp (`posted_at`) in weekly trend packs.

**Safety & Reversibility:** This is a non-destructive, read-only reporting adjustment on reporting dashboards. It smoothes artificial month-end volume spikes in trend packs without modifying financial ledgers, database schemas, underlying recharge records, or dealer payment workflows.
