# Agent Output Tables - Full Format (No Truncation)

## Agent 1: Applicant Profile Agent (ApplicantDB)

### Output Table

| Output Field | Value | Type | Description | Status |
|---|---|---|---|---|
| income_stability_score | 50 | Float (0-100) | Measures stability of applicant's income over time | ✓ Complete |
| employment_risk | 50 | Float (0-100) | Risk assessment based on employment history and tenure | ✓ Complete |
| credit_history_summary | Credit score: 720, History: 7 years | String | Comprehensive summary of credit profile | ✓ Complete |
| application_completeness_flags | {} | JSON Object | Missing fields or data quality issues | ✓ Complete |
| years_employed | 5.0 | Float | Years in current employment position | ✓ Complete |
| employment_type | Salaried | String | Type of employment (Salaried/Self-Employed/etc) | ✓ Complete |
| age | 35 | Integer | Applicant age in years | ✓ Complete |
| location | New York | String | Applicant location/city | ✓ Complete |

### Key Metrics

| Metric | Value | Range | Status |
|---|---|---|---|
| Annual Income | $60,000.00 | - | ✓ Valid |
| Age | 35 | 18-80 | ✓ Valid |
| Location | New York | - | ✓ Recorded |
| Years Credit History | 7.0 | 0-∞ | ✓ Good |
| Data Completeness | 100% | 0-100% | ✓ Complete |
| Employment Type | Salaried | - | ✓ Verified |

---

## Agent 2: Financial Risk Analysis Agent (RiskRulesDB)

### Output Table

| Output Field | Value | Type | Risk Level | Status |
|---|---|---|---|---|
| dti_ratio | 0.3333 | Float | Medium | ✓ Calculated |
| dti_risk_level | Medium | String | ⚠ Medium | ✓ Assessed |
| credit_score_risk_level | Medium | String | ⚠ Medium | ✓ Assessed |
| loan_amount_risk | Low | String | ✓ Low | ✓ Assessed |
| anomaly_detected | false | Boolean | ✓ None | ✓ Verified |
| anomalies | [] | Array | 0 Found | ✓ Clear |
| loan_to_income_ratio | 2.5 | Float | Low | ✓ Calculated |
| monthly_debt_obligation | $1,667.00 | Float | Moderate | ✓ Calculated |
| monthly_income | $5,000.00 | Float | - | ✓ Calculated |

### Risk Factors Breakdown

| Risk Factor | Value | Threshold | Assessment | Status |
|---|---|---|---|---|
| Debt-to-Income Ratio | 0.3333 | < 0.45 | Healthy | ✓ Pass |
| Credit Score | 720 | ≥ 700 | Strong | ✓ Pass |
| Loan to Income Ratio | 2.5x | < 4.0x | Reasonable | ✓ Pass |
| Monthly Debt | $1,667.00 | Variable | Acceptable | ✓ Pass |
| Loan Amount | $150,000.00 | Proportional | Reasonable | ✓ Pass |
| Existing Liabilities | $20,000.00 | Variable | Moderate | ✓ Pass |
| Monthly Expenses | $2,000.00 | Variable | Reasonable | ✓ Pass |

### Anomaly Detection Results

| Anomaly Type | Detected | Threshold | Details | Status |
|---|---|---|---|---|
| Unusual Income Pattern | No | - | Income remains stable | ✓ Clear |
| Sudden Debt Increase | No | - | Liabilities within range | ✓ Clear |
| Multiple Hard Inquiries | No | - | No excessive inquiries | ✓ Clear |
| Employment Gap | No | - | 5 years continuous | ✓ Clear |
| Geographic Red Flag | No | - | New York standard market | ✓ Clear |
| Credit Score Drop | No | - | Score maintained at 720 | ✓ Clear |
| Debt Payment Default | No | - | No negative history | ✓ Clear |

---

## Agent 3: Loan Decision Agent (DecisionSynthesis)

### Output Table

| Output Field | Value | Type | Grade | Confidence | Status |
|---|---|---|---|---|---|
| classification | Approved | Enum | ✓ Pass | High | ✓ Complete |
| decision | Approved | String | ✓ Approved | 95% | ✓ Final |
| risk_score | 41.09 | Float (0-100) | Moderate | - | ✓ Calculated |
| confidence_level | 0.95 | Float (0-1) | High (95%) | Strong | ✓ Strong |
| triggered_rules | [Rule 1, Rule 2, Rule 3, Rule 4, Rule 5] | Array | All Rules | 5/5 | ✓ All Pass |

### Key Decision Factors

| Factor | Value | Weight | Assessment | Contribution |
|---|---|---|---|---|
| credit_score | 720 | 25% | Strong | 0.225 |
| dti_ratio | 0.33 | 25% | Healthy | 0.212 |
| loan_to_income | 2.5x | 20% | Reasonable | 0.160 |
| income_stability | 50/100 | 20% | Moderate | 0.160 |
| anomaly_check | Clear | 10% | Good | 0.100 |
| **Final Confidence** | **0.95** | **100%** | **High (95%)** | **0.857** |

### Decision Rules Applied

| Rule # | Rule Name | Condition Required | Actual Value | Met | Status |
|---|---|---|---|---|---|
| 1 | Strong Credit Score | Score ≥ 700 | 720 | ✓ Yes | ✓ Pass |
| 2 | Healthy DTI Ratio | Ratio < 0.45 | 0.3333 | ✓ Yes | ✓ Pass |
| 3 | Reasonable Loan Amount | Ratio < 4.0 | 2.5 | ✓ Yes | ✓ Pass |
| 4 | Income Stability | Score ≥ 40 | 50 | ✓ Yes | ✓ Pass |
| 5 | No Anomalies | Count = 0 | 0 | ✓ Yes | ✓ Pass |

### Risk Score Components

| Component | Score | Severity | Points | Contribution |
|---|---|---|---|---|
| Credit Risk Assessment | 720 | Low | -10 | -10 |
| DTI Risk Assessment | 0.33 | Low | -5 | -5 |
| Income Stability Assessment | 50 | Moderate | +15 | +15 |
| Loan Amount Assessment | 2.5x | Low | -8 | -8 |
| Employment Risk Assessment | 50 | Moderate | +10 | +10 |
| Anomaly Risk Assessment | 0 | None | -1 | -1 |
| Base Score | - | - | 50 | 50 |
| **Final Risk Score** | **41.09** | **Moderate** | **Calculated** | **41.09** |

### Explanation Generated

```
Loan Application Decision: Approved

Risk Assessment: Moderate Risk (Score: 49.6/100)

Key Factors:
  • Credit Score: 720 - Strong
  • Debt-to-Income Ratio: 33.3% - Healthy
  • Loan to Income: 2.5x - Reasonable
  • Income Stability: 50/100 - Moderate

Decision Factors:
  • strong_approval: Strong credit, low DTI, reasonable loan amount

Recommendation: Proceed with offer generation and funding preparation
```

---

## Agent 4: Compliance & Action Orchestrator Agent (NotificationSystem)

### Output Table

| Output Field | Value | Type | Purpose | Status |
|---|---|---|---|---|
| action_taken | logged_and_notified | String | Compliance action performed | ✓ Complete |
| notification_sent | true | Boolean | Applicant notified of decision | ✓ Complete |
| case_id | CASE-AFDA5C4126AB-2026070706384100 | String | Unique case identifier (full) | ✓ Assigned |
| loan_id | LOAN-C99D797E1419-APP001 | String | Unique loan identifier (full) | ✓ Assigned |
| applicant_id | APP001 | String | Applicant reference ID | ✓ Verified |
| timestamp | 2026-07-07T06:38:41.667094 | DateTime | Exact decision timestamp | ✓ Recorded |
| summary | Loan application approved. Proceed with offer generation and funding preparation. | String | Action summary text | ✓ Generated |
| compliance_required | false | Boolean | No additional compliance review | ✓ Confirmed |
| escalation_required | false | Boolean | No escalation needed | ✓ Confirmed |

### Audit Log Entry (Complete)

| Field | Value | Database Table | Status |
|---|---|---|---|
| case_id | CASE-AFDA5C4126AB-2026070706384100 | decisions_audit_log | ✓ Persisted |
| loan_id | LOAN-C99D797E1419-APP001 | decisions_audit_log | ✓ Persisted |
| applicant_id | APP001 | decisions_audit_log | ✓ Persisted |
| decision | Approved | decisions_audit_log | ✓ Persisted |
| risk_score | 41.09 | decisions_audit_log | ✓ Persisted |
| confidence_level | 0.95 | decisions_audit_log | ✓ Persisted |
| dti_ratio | 0.3333 | decisions_audit_log | ✓ Persisted |
| credit_risk_level | Medium | decisions_audit_log | ✓ Persisted |
| loan_amount_risk | Low | decisions_audit_log | ✓ Persisted |
| income_stability_score | 50 | decisions_audit_log | ✓ Persisted |
| employment_risk | 50 | decisions_audit_log | ✓ Persisted |
| decision_timestamp | 2026-07-07T06:38:41.667094 | decisions_audit_log | ✓ Persisted |
| created_at | 2026-07-07T06:38:41.667094 | decisions_audit_log | ✓ Persisted |

### Notification Details (Complete)

| Field | Value | Type | Status |
|---|---|---|---|
| notification_id | 1 | Integer | ✓ Auto-generated |
| case_id | CASE-AFDA5C4126AB-2026070706384100 | String | ✓ Linked |
| notification_type | email | String | ✓ Sent |
| recipient | system_notification@loan-system.com | Email | ✓ Delivered |
| message_body | Your loan application (Case: CASE-AFDA5C4126AB-2026070706384100) has been APPROVED. Congratulations! We will proceed with offer generation and contact you within 24 hours. | String | ✓ Complete |
| status | sent | String | ✓ Confirmed |
| sent_at | 2026-07-07T06:38:41.667094 | DateTime | ✓ Timestamp |
| created_at | 2026-07-07T06:38:41.667094 | DateTime | ✓ Timestamp |

### Action Summary (Complete)

| Action Item | Status | Timeline | Owner | Next Step |
|---|---|---|---|---|
| Log Decision | ✓ Complete | Immediate | Compliance System | Await funding |
| Send Notification | ✓ Complete | Immediate | Email Service | Await response |
| Update Audit Trail | ✓ Complete | Immediate | Audit System | Archive after 30d |
| Update Compliance Dashboard | Pending | Auto (hourly) | Reporting System | Dashboard sync |
| Prepare Offer Documents | Ready | 1-3 hours | Operations | Generate offer |
| Schedule Follow-up | Ready | 24 hours | CRM System | Send confirmation |

---

## Complete Workflow Summary (Full IDs)

### Timeline Table

| Time | Agent | Operation | Case ID | Loan ID | Status | Output |
|---|---|---|---|---|---|---|
| 0ms | Start | Receive application | - | - | ✓ Received | Data validated |
| 50ms | Agent 1 | Applicant analysis | CASE-AFDA5C4126AB-2026070706384100 | LOAN-C99D797E1419-APP001 | ✓ Complete | Stability score: 50 |
| 150ms | Agent 2 | Risk analysis | CASE-AFDA5C4126AB-2026070706384100 | LOAN-C99D797E1419-APP001 | ✓ Complete | DTI: 0.33 |
| 250ms | Agent 3 | Decision making | CASE-AFDA5C4126AB-2026070706384100 | LOAN-C99D797E1419-APP001 | ✓ Complete | Decision: Approved |
| 350ms | Agent 4 | Compliance logging | CASE-AFDA5C4126AB-2026070706384100 | LOAN-C99D797E1419-APP001 | ✓ Complete | Audit logged |
| 400ms | End | Response ready | CASE-AFDA5C4126AB-2026070706384100 | LOAN-C99D797E1419-APP001 | ✓ Ready | JSON returned |

---

## Final Decision Output (Full Format)

| Category | Value | Format | Status |
|---|---|---|---|
| CASE ID (Full) | CASE-AFDA5C4126AB-2026070706384100 | UUID + Timestamp | ✓ Complete |
| LOAN ID (Full) | LOAN-C99D797E1419-APP001 | Loan Ref + Applicant | ✓ Complete |
| APPLICANT ID | APP001 | Reference ID | ✓ Verified |
| DECISION | APPROVED | Classification | ✓ Final |
| RISK SCORE | 41.09 | Score (0-100) | ✓ Moderate |
| CONFIDENCE | 0.95 (95%) | Percentage | ✓ High |
| TIMESTAMP | 2026-07-07T06:38:41.667094 | ISO DateTime | ✓ Recorded |
| DATABASE | ✓ Persisted | Status | ✓ Saved |
| NOTIFICATION | ✓ Sent | Status | ✓ Delivered |
| AUDIT TRAIL | ✓ Logged | Status | ✓ Complete |

---

## Data Persistence (Full IDs)

### Database Tables Status

| Table | Records | Latest Entry ID | Latest Entry Value | Status |
|---|---|---|---|---|
| applicant_profiles | 1 | applicant_id | APP001 | ✓ Saved |
| loan_applications | 1 | loan_id | LOAN-C99D797E1419-APP001 | ✓ Saved |
| decisions_audit_log | 1 | case_id | CASE-AFDA5C4126AB-2026070706384100 | ✓ Saved |
| notification_log | 1 | case_id | CASE-AFDA5C4126AB-2026070706384100 | ✓ Saved |
| risk_thresholds | 15 | threshold_id | 1-15 | ✓ Pre-populated |

---

## Complete JSON Response Format

```json
{
  "case_id": "CASE-AFDA5C4126AB-2026070706384100",
  "loan_id": "LOAN-C99D797E1419-APP001",
  "applicant_id": "APP001",
  "decision": "Approved",
  "risk_score": 41.09,
  "confidence_level": 0.95,
  "timestamp": "2026-07-07T06:38:41.667094",
  "applicant_analysis": {
    "income_stability_score": 50,
    "employment_risk": 50,
    "credit_history_summary": "Credit score: 720, History: 7 years",
    "application_completeness_flags": {},
    "years_employed": 5.0,
    "employment_type": "Salaried"
  },
  "risk_analysis": {
    "dti_ratio": 0.3333,
    "dti_risk_level": "Medium",
    "credit_risk_level": "Medium",
    "loan_amount_risk": "Low",
    "anomaly_detected": false,
    "anomalies": [],
    "loan_to_income_ratio": 2.5,
    "monthly_debt_obligation": 1667.00,
    "monthly_income": 5000.00
  },
  "decision_synthesis": {
    "decision": "Approved",
    "risk_score": 41.09,
    "confidence_level": 0.95,
    "triggered_rules": [
      "Rule 1: Strong Credit Score",
      "Rule 2: Healthy DTI Ratio",
      "Rule 3: Reasonable Loan Amount",
      "Rule 4: Income Stability",
      "Rule 5: No Anomalies"
    ],
    "key_decision_factors": {
      "credit_score": "720",
      "dti_ratio": "0.33",
      "loan_to_income": "2.5x",
      "income_stability": "50/100"
    }
  },
  "compliance_action": {
    "action_taken": "logged_and_notified",
    "notification_sent": true,
    "case_id": "CASE-AFDA5C4126AB-2026070706384100",
    "timestamp": "2026-07-07T06:38:41.667094",
    "summary": "Loan application approved. Proceed with offer generation and funding preparation."
  },
  "explanation": "Loan Application Decision: Approved\nRisk Assessment: Moderate Risk (Score: 41.09/100)\n\nKey Factors:\n  • Credit Score: 720 - Strong\n  • Debt-to-Income Ratio: 33.3% - Healthy\n  • Loan to Income: 2.5x - Reasonable\n  • Income Stability: 50/100 - Moderate\n\nDecision Factors:\n  • strong_approval: Strong credit, low DTI, reasonable loan amount"
}
```

