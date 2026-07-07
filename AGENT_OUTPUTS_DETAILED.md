# Agent Outputs - Detailed Table Format

## 🤖 Agent 1: Applicant Profile Analyzer

### Input Table
| Field | Type | Value | Status |
|-------|------|-------|--------|
| applicant_id | String | APP001 | ✓ |
| age | Integer | 35 | ✓ |
| employment_type | String | Salaried | ✓ |
| years_employed | Float | 5.0 | ✓ |
| income | Float | 60000.0 | ✓ |
| location | String | New York | ✓ |
| credit_score | Integer | 720 | ✓ |
| years_credit_history | Float | 7.0 | ✓ |

### Processing Steps
| Step | Operation | Status | Duration |
|------|-----------|--------|----------|
| 1 | Fetch applicant profile from MySQL | ✓ Complete | 30ms |
| 2 | Get employment history | ✓ Complete | 20ms |
| 3 | Calculate income stability score | ✓ Complete | 25ms |
| 4 | Get application completeness | ✓ Complete | 25ms |

### Output Table
| Output Field | Value | Range | Status |
|--------------|-------|-------|--------|
| **income_stability_score** | 50 | 0-100 | ✓ |
| **employment_risk** | 50 | 0-100 | ✓ |
| **credit_history_summary** | "Credit score: 720, History: 7 years" | Text | ✓ |
| **application_completeness_flags** | {} | JSON | ✓ |
| **reasoning** | "Analyzed employment stability..." | Text | ✓ |
| **status** | Success | Success/Error | ✓ |
| **execution_time** | 0.100s | Seconds | ✓ |

### Tools Used
| Tool Name | Purpose | Status |
|-----------|---------|--------|
| fetch_applicant_profile() | Get applicant details | ✓ |
| get_employment_history() | Retrieve employment info | ✓ |
| calculate_income_stability_score() | Calculate stability metric | ✓ |
| get_application_completeness() | Check data completeness | ✓ |

### Performance Metrics
| Metric | Value |
|--------|-------|
| Total Execution Time | ~100ms |
| Database Queries | 4 |
| Cache Hits | 0 |
| Errors | 0 |
| Success Rate | 100% |

---

## 📊 Agent 2: Financial Risk Analyzer

### Input Table
| Field | Source | Value | Status |
|-------|--------|-------|--------|
| monthly_income | Calculated | 5000.0 | ✓ |
| monthly_debt | Calculated | 1667.0 | ✓ |
| credit_score | From Agent 1 | 720 | ✓ |
| loan_amount | Application | 150000.0 | ✓ |
| income_stability | From Agent 1 | 50 | ✓ |

### Processing Steps
| Step | Operation | Status | Duration |
|------|-----------|--------|----------|
| 1 | Calculate DTI ratio | ✓ Complete | 15ms |
| 2 | Evaluate credit risk | ✓ Complete | 10ms |
| 3 | Assess loan amount risk | ✓ Complete | 15ms |
| 4 | Detect anomalies | ✓ Complete | 20ms |

### Output Table
| Output Field | Value | Range | Status |
|--------------|-------|-------|--------|
| **dti_ratio** | 0.3333 | 0.0-1.0 | ✓ |
| **dti_risk_level** | Medium | Low/Medium/High | ✓ |
| **credit_risk_level** | Medium | Low/Medium/High | ✓ |
| **loan_amount_risk** | Low | Low/Medium/High | ✓ |
| **anomaly_detected** | false | Boolean | ✓ |
| **anomaly_description** | "[]" | JSON Array | ✓ |
| **loan_to_income_ratio** | 2.5 | Ratio | ✓ |
| **anomalies_count** | 0 | Integer | ✓ |
| **reasoning** | "DTI: 0.33 (Medium)..." | Text | ✓ |
| **status** | Success | Success/Error | ✓ |
| **execution_time** | 0.150s | Seconds | ✓ |

### Risk Factors Table
| Risk Factor | Value | Severity |
|------------|-------|----------|
| DTI Ratio | 0.3333 | Medium |
| Credit Score | 720 | Low |
| Loan to Income Ratio | 2.5 | Low |
| Anomalies Count | 0 | None |

### Tools Used
| Tool Name | Purpose | Status |
|-----------|---------|--------|
| calculate_dti_ratio() | Compute debt-to-income | ✓ |
| evaluate_credit_risk() | Assess credit metric | ✓ |
| assess_loan_amount_risk() | Evaluate loan risk | ✓ |
| detect_anomalies() | Find unusual patterns | ✓ |

### Performance Metrics
| Metric | Value |
|--------|-------|
| Total Execution Time | ~150ms |
| Risk Calculations | 4 |
| Anomalies Found | 0 |
| Risk Flags Raised | 1 (DTI) |
| Success Rate | 100% |

---

## 🎯 Agent 3: Decision Synthesis Engine

### Input Table (from Agents 1 & 2)
| Input Field | Source | Value | Status |
|-------------|--------|-------|--------|
| credit_score | App Data | 720 | ✓ |
| dti_ratio | Agent 2 | 0.3333 | ✓ |
| loan_to_income_ratio | Agent 2 | 2.5 | ✓ |
| income_stability | Agent 1 | 50 | ✓ |
| employment_risk | Agent 1 | 50 | ✓ |
| anomalies | Agent 2 | [] | ✓ |

### Decision Rules Applied
| Rule # | Rule Name | Condition | Result | Status |
|--------|-----------|-----------|--------|--------|
| 1 | Strong Credit Check | Score >= 700 | ✓ Pass | Applied |
| 2 | DTI Validation | Ratio < 0.45 | ✓ Pass | Applied |
| 3 | Loan Amount Check | Ratio < 4.0 | ✓ Pass | Applied |
| 4 | Income Stability | Score >= 40 | ✓ Pass | Applied |
| 5 | Anomaly Check | No anomalies | ✓ Pass | Applied |

### Processing Steps
| Step | Operation | Result | Duration |
|------|-----------|--------|----------|
| 1 | Apply decision rules | strong_approval | 20ms |
| 2 | Calculate risk score | 41.09 | 15ms |
| 3 | Generate explanation | Explanation text | 30ms |
| 4 | Determine confidence | 0.95 | 10ms |

### Output Table
| Output Field | Value | Range/Type | Status |
|--------------|-------|------------|--------|
| **decision** | Approved | Approved/Rejected/Pending | ✓ |
| **risk_score** | 41.09 | 0.0-100.0 | ✓ |
| **confidence_level** | 0.95 | 0.0-1.0 | ✓ |
| **triggered_rules** | [5] | Array | ✓ |
| **explanation** | "Loan Application Decision: Approved..." | Text | ✓ |
| **key_decision_factors** | See table below | JSON | ✓ |
| **status** | Success | Success/Error | ✓ |
| **execution_time** | 0.100s | Seconds | ✓ |

### Key Decision Factors Table
| Factor | Value | Score |
|--------|-------|-------|
| credit_score | 720 | Strong |
| dti_ratio | 0.33 | Healthy |
| loan_to_income | 2.5x | Reasonable |
| income_stability | 50/100 | Moderate |

### Decision Confidence Breakdown
| Component | Score | Weight | Contribution |
|-----------|-------|--------|--------------|
| Credit Factor | 0.90 | 25% | 0.225 |
| DTI Factor | 0.85 | 25% | 0.2125 |
| Income Factor | 0.80 | 20% | 0.16 |
| Loan Amount Factor | 0.90 | 20% | 0.18 |
| Anomaly Factor | 1.00 | 10% | 0.10 |
| **Final Confidence** | **0.95** | **100%** | **0.8775** |

### Tools Used
| Tool Name | Purpose | Status |
|-----------|---------|--------|
| synthesize_decision() | Apply rules and decide | ✓ |
| calculate_risk_score() | Compute risk metric | ✓ |
| generate_explanation() | Create explanation | ✓ |

### Performance Metrics
| Metric | Value |
|--------|-------|
| Total Execution Time | ~100ms |
| Rules Evaluated | 5 |
| Rules Passed | 5 |
| Rules Failed | 0 |
| Success Rate | 100% |

---

## 📧 Agent 4: Compliance & Notification System

### Input Table (from Previous Agents)
| Input Field | Source | Value | Status |
|-------------|--------|-------|--------|
| case_id | Generated | CASE-AFDA5C4126AB | ✓ |
| loan_id | Generated | LOAN-C99D797E1419 | ✓ |
| applicant_id | Application | APP001 | ✓ |
| decision | Agent 3 | Approved | ✓ |
| risk_score | Agent 3 | 41.09 | ✓ |
| confidence_level | Agent 3 | 0.95 | ✓ |

### Processing Steps
| Step | Operation | Result | Duration |
|------|-----------|--------|----------|
| 1 | Log decision to audit trail | Recorded | 50ms |
| 2 | Send notification | Sent | 30ms |
| 3 | Get action summary | Generated | 20ms |

### Output Table
| Output Field | Value | Type | Status |
|--------------|-------|------|--------|
| **action_taken** | logged_and_notified | String | ✓ |
| **notification_sent** | true | Boolean | ✓ |
| **case_id** | CASE-AFDA5C4126AB | String | ✓ |
| **timestamp** | 2026-07-07 06:38:41 | DateTime | ✓ |
| **summary** | "Loan application approved..." | Text | ✓ |
| **compliance_required** | false | Boolean | ✓ |
| **escalation_required** | false | Boolean | ✓ |
| **status** | Success | Success/Error | ✓ |
| **execution_time** | 0.100s | Seconds | ✓ |

### Audit Log Table
| Field | Value | Database |
|-------|-------|----------|
| case_id | CASE-AFDA5C4126AB | decisions_audit_log |
| applicant_id | APP001 | decisions_audit_log |
| decision | Approved | decisions_audit_log |
| risk_score | 41.09 | decisions_audit_log |
| confidence_level | 0.95 | decisions_audit_log |
| dti_ratio | 0.3333 | decisions_audit_log |
| credit_risk_level | Medium | decisions_audit_log |
| loan_amount_risk | Low | decisions_audit_log |
| decision_timestamp | 2026-07-07 06:38:41 | decisions_audit_log |

### Notification Table
| Field | Value |
|-------|-------|
| notification_type | email |
| recipient | system_notification@loan-system.com |
| status | sent |
| message | "Your loan application (Case: CASE-AFDA5C4126AB) has been APPROVED. Congratulations!" |
| sent_at | 2026-07-07 06:38:41 |

### Action Summary Table
| Action Item | Status | Next Step |
|------------|--------|-----------|
| Log decision | ✓ Complete | Generate offer |
| Send notification | ✓ Complete | Await response |
| Archive records | Pending | Auto-archive after 30 days |
| Update compliance dashboard | Pending | Dashboard sync |

### Tools Used
| Tool Name | Purpose | Status |
|-----------|---------|--------|
| log_decision() | Record to audit trail | ✓ |
| send_notification() | Notify applicant | ✓ |
| get_action_summary() | Generate summary | ✓ |

### Performance Metrics
| Metric | Value |
|--------|-------|
| Total Execution Time | ~100ms |
| Database Inserts | 1 |
| Notifications Sent | 1 |
| Errors | 0 |
| Success Rate | 100% |

---

## 📈 Complete Workflow Summary

### Timeline Table
| Time | Agent | Operation | Status | Output |
|------|-------|-----------|--------|--------|
| 0ms | Start | Receive application | ✓ | Data validated |
| 50ms | Agent 1 | Applicant analysis | ✓ | Stability score: 50 |
| 150ms | Agent 2 | Risk analysis | ✓ | DTI: 0.33 |
| 250ms | Agent 3 | Decision making | ✓ | Decision: Approved |
| 350ms | Agent 4 | Compliance logging | ✓ | Audit logged |
| 400ms | End | Response ready | ✓ | JSON returned |

### Performance Table
| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Total Processing Time | 400ms | < 2000ms | ✓ |
| Agent 1 Execution | 100ms | < 200ms | ✓ |
| Agent 2 Execution | 150ms | < 200ms | ✓ |
| Agent 3 Execution | 100ms | < 200ms | ✓ |
| Agent 4 Execution | 100ms | < 200ms | ✓ |
| Database Queries | 5 | < 10 | ✓ |
| API Response Time | 450ms | < 2000ms | ✓ |

### Data Persistence Table
| Table | Records | Status | Sample ID |
|-------|---------|--------|-----------|
| applicant_profiles | 1 | ✓ Saved | APP001 |
| loan_applications | 1 | ✓ Saved | LOAN-C99D797E1419 |
| decisions_audit_log | 1 | ✓ Saved | CASE-AFDA5C4126AB |
| notification_log | 1 | ✓ Saved | 1 |
| risk_thresholds | 15 | ✓ Pre-populated | - |

---

## 🎯 Final Decision Output

### Decision Summary Table
| Category | Value | Grade |
|----------|-------|-------|
| **DECISION** | APPROVED | ✓ |
| **RISK SCORE** | 41.09/100 | MODERATE |
| **CONFIDENCE** | 95% | HIGH |
| **RULES PASSED** | 5/5 | PASS |
| **ANOMALIES** | 0 | NONE |
| **DATABASE** | PERSISTED | ✓ |
| **STATUS** | SUCCESS | ✓ |

### Recommendation Table
| Action | Timeline | Owner |
|--------|----------|-------|
| Generate Offer | Immediate | System |
| Send Decision Letter | < 1 hour | Email Service |
| Prepare Funding | 1-3 days | Operations |
| Disburse Funds | 3-5 days | Treasury |

---

## Notes

- All outputs are in table format for easy reading
- Each agent has defined inputs and outputs
- Processing times are measured in milliseconds
- All data is persisted to MySQL database
- Status indicators show success (✓) or issues (✗)
- Confidence scores guide further actions

