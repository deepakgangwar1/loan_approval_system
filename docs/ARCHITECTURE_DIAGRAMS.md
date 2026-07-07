# Architecture & Workflow Diagrams

## System Architecture Diagram

```
╔═══════════════════════════════════════════════════════════════════════════╗
║                        LOAN APPROVAL SYSTEM                              ║
║                    Multi-Agent Agentic AI Platform                       ║
╚═══════════════════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                                 │
├─────────────────┬──────────────────────────┬──────────────────────────┤
│  Streamlit UI   │     FastAPI OpenAPI      │   API Documentation     │
│  Chatbot        │     (Swagger)            │   (Interactive Docs)    │
└─────────────────┴──────────────────────────┴──────────────────────────┘
                            ↓↑
                    HTTP REST/JSON
                            ↓↑
┌─────────────────────────────────────────────────────────────────────────┐
│                         API LAYER (FastAPI)                             │
├────────────────────────────────────────────────────────────────────────┤
│  Routes:                                                                │
│  • POST   /api/loan/submit          → Process application             │
│  • GET    /api/loan/{case_id}       → Retrieve decision               │
│  • GET    /api/loan/health          → Health check                    │
│  • GET    /api/loan/orchestration/info → System info                  │
│                                                                         │
│  Middleware:                                                            │
│  • Request logging with unique IDs                                     │
│  • Error handling and formatting                                       │
│  • Performance tracking                                                │
└────────────────────────────────────────────────────────────────────────┘
                            ↓↑
┌─────────────────────────────────────────────────────────────────────────┐
│               ORCHESTRATION LAYER (LangGraph)                           │
├────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│     LoanApplicationState (State Machine)                               │
│     ├─ application_data (input)                                        │
│     ├─ applicant_analysis (Agent 1 output)                            │
│     ├─ risk_analysis (Agent 2 output)                                 │
│     ├─ decision_synthesis (Agent 3 output)                            │
│     ├─ compliance_action (Agent 4 output)                             │
│     └─ final_decision (output)                                         │
│                                                                         │
│     Workflow Graph (Sequential):                                       │
│     ┌──────────────┐                                                   │
│     │  Validate    │                                                   │
│     │   Input      │                                                   │
│     └──────┬───────┘                                                   │
│            ↓                                                            │
│     ┌──────────────┐                                                   │
│     │  Applicant   │                                                   │
│     │   Profile    │                                                   │
│     └──────┬───────┘                                                   │
│            ↓                                                            │
│     ┌──────────────┐                                                   │
│     │  Financial   │                                                   │
│     │    Risk      │                                                   │
│     └──────┬───────┘                                                   │
│            ↓                                                            │
│     ┌──────────────┐                                                   │
│     │  Decision    │                                                   │
│     │ Synthesis    │                                                   │
│     └──────┬───────┘                                                   │
│            ↓                                                            │
│     ┌──────────────┐                                                   │
│     │ Compliance   │                                                   │
│     │   Action     │                                                   │
│     └──────┬───────┘                                                   │
│            ↓                                                            │
│     ┌──────────────┐                                                   │
│     │  Finalize    │                                                   │
│     └──────────────┘                                                   │
│                                                                         │
└────────────────────────────────────────────────────────────────────────┘
                            ↓↑
┌─────────────────────────────────────────────────────────────────────────┐
│                AGENT LAYER (MCP Servers)                                │
├─────────┬──────────────┬──────────────┬──────────────────────────────┤
│         │              │              │                              │
│  Agent 1│    Agent 2   │    Agent 3   │       Agent 4               │
│ Applicant│  Financial  │   Decision   │    Compliance &             │
│ Profile  │    Risk     │  Synthesis   │    Notification             │
│  Server  │   Server    │    Server    │       Server                │
│         │              │              │                              │
│ Tools:  │   Tools:     │   Tools:     │     Tools:                  │
│ • Fetch │ • Calc DTI   │ • Synthesize │ • Create Case ID           │
│   Prof  │ • Credit     │   Decision   │ • Log Decision             │
│ • Employ│   Risk       │ • Risk Score │ • Send Notify              │
│   Hist  │ • Loan Risk  │ • Explain    │ • Action Summary           │
│ • Income│ • Anomalies  │ • Confidence │                             │
│   Stab  │ • Risk Fact. │              │                             │
│ • Compl │              │              │                              │
│   Flag  │              │              │                              │
│         │              │              │                              │
└─────────┴──────────────┴──────────────┴──────────────────────────────┘
                            ↓↑
┌─────────────────────────────────────────────────────────────────────────┐
│                    DATA LAYER (MySQL Database)                          │
├──────────────────────────────────────────────────────────────────────┤
│  Tables:                                                               │
│  • applicant_profiles          (Applicant data)                       │
│  • loan_applications           (Loan requests)                        │
│  • risk_thresholds             (Business rules)                       │
│  • decisions_audit_log         (Complete audit trail)                 │
│  • notification_log            (Notification tracking)                │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Request Flow Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                    USER INTERACTION FLOW                             │
└──────────────────────────────────────────────────────────────────────┘

1. USER SUBMISSION
   ┌─────────────────┐
   │ Streamlit Form  │
   │ (or API Client) │
   └────────┬────────┘
            │
            │ Fill: Age, Income, Credit Score,
            │       Loan Amount, Employment, etc.
            │
            ↓
   ┌─────────────────────────┐
   │  Validate Input         │
   │  - Check ranges         │
   │  - Required fields      │
   │  - Data types           │
   └────────┬────────────────┘
            │
            ├─→ Invalid? ─→ Return Error ──→ User
            │
            ↓ Valid
   
2. API SUBMISSION
   ┌──────────────────────────────┐
   │ POST /api/loan/submit        │
   │ Content-Type: application/json
   └────────┬─────────────────────┘
            │
            ↓
   ┌──────────────────────────────┐
   │ FastAPI Route Handler        │
   │ - Request ID generation      │
   │ - Pydantic validation        │
   │ - Middleware logging         │
   └────────┬─────────────────────┘
            │
            ↓

3. ORCHESTRATION STARTS
   ┌────────────────────────────────────────┐
   │ LoanOrchestratorEngine.process_app()   │
   │ ├─ Create LoanApplicationState         │
   │ ├─ Set status = "processing"           │
   │ └─ Execute LangGraph workflow          │
   └────────┬───────────────────────────────┘
            │
            ↓

4. NODE EXECUTION (Sequential)
   
   ┌─────────────────────────────────────┐
   │ NODE 1: Validate Input              │
   │ - Check completeness                │
   │ - Generate case_id                  │
   │ - Generate loan_id                  │
   └────────┬────────────────────────────┘
            │
            ↓ State updated with IDs
   
   ┌─────────────────────────────────────┐
   │ NODE 2: Applicant Profile           │
   │ - Fetch from MySQL                  │
   │ - Calculate income_stability        │
   │ - Assess employment_risk            │
   │ - Check completeness                │
   └────────┬────────────────────────────┘
            │ ← Returns: ApplicantAnalysisResult
            ↓
   
   ┌─────────────────────────────────────┐
   │ NODE 3: Financial Risk              │
   │ - Calculate DTI ratio               │
   │ - Evaluate credit risk              │
   │ - Assess loan amount risk           │
   │ - Detect anomalies                  │
   │ - Generate risk factors             │
   └────────┬────────────────────────────┘
            │ ← Returns: RiskAnalysisResult
            ↓
   
   ┌─────────────────────────────────────┐
   │ NODE 4: Decision Synthesis          │
   │ - Apply decision rules              │
   │ - Calculate risk_score (0-100)      │
   │ - Generate explanation              │
   │ - Determine confidence (0-1)        │
   │ - Decision: Approve/Reject/Review   │
   └────────┬────────────────────────────┘
            │ ← Returns: DecisionSynthesisResult
            ↓
   
   ┌─────────────────────────────────────┐
   │ NODE 5: Compliance Action           │
   │ - Log to MySQL audit trail          │
   │ - Send notification                 │
   │ - Generate action summary           │
   │ - Create audit record               │
   └────────┬────────────────────────────┘
            │ ← Returns: ComplianceActionResult
            ↓
   
   ┌─────────────────────────────────────┐
   │ NODE 6: Finalize                    │
   │ - Mark status = "completed"         │
   │ - Set completed_at timestamp        │
   │ - Return final state                │
   └────────┬────────────────────────────┘
            │
            ↓

5. RESPONSE GENERATION
   ┌──────────────────────────────────────┐
   │ Build DecisionResult                 │
   │ ├─ case_id                           │
   │ ├─ decision (Approved/Rejected/Review)
   │ ├─ risk_score (0-100)                │
   │ ├─ confidence_level (0-1)            │
   │ ├─ explanation (human-readable)      │
   │ ├─ agent_outputs (all details)       │
   │ └─ timestamp                         │
   └────────┬─────────────────────────────┘
            │
            ↓
   
   ┌──────────────────────────────────────┐
   │ Return JSON Response                 │
   │ HTTP 200 OK                          │
   └────────┬─────────────────────────────┘
            │
            ↓

6. DISPLAY TO USER
   ┌──────────────────────────────────────┐
   │ Streamlit UI / API Client            │
   │ ├─ Show Decision (✓/✗/⚠️)            │
   │ ├─ Display metrics                   │
   │ ├─ Show explanation                  │
   │ ├─ Allow expand for details          │
   │ └─ Store case_id for lookup          │
   └──────────────────────────────────────┘

7. AUDIT TRAIL
   ┌──────────────────────────────────────┐
   │ MySQL decisions_audit_log            │
   │ ├─ case_id                           │
   │ ├─ decision                          │
   │ ├─ risk_score                        │
   │ ├─ all_agent_outputs (JSON)          │
   │ ├─ explanation                       │
   │ └─ decision_timestamp                │
   └──────────────────────────────────────┘

Timeline: ~500-2000ms from submission to response
```

---

## Decision Engine Workflow

```
┌──────────────────────────────────────────────────────────────┐
│          DECISION SYNTHESIS WORKFLOW                         │
│              (Rules-Based Engine)                            │
└──────────────────────────────────────────────────────────────┘

INPUT: 
  - Credit Score
  - DTI Ratio
  - Loan-to-Income Ratio
  - Income Stability Score (0-100)
  - Employment Risk (0-100)
  - Anomalies List

┌─────────────────────────────────┐
│ Rule 1: Critical Anomaly Check  │
├─────────────────────────────────┤
│ IF anomalies[].severity         │
│    == "critical"                │
│ THEN Decision = REJECTED        │
│      Confidence = 1.0 (100%)    │
└──────────┬──────────────────────┘
           │
    No critical anomaly
           ↓
┌─────────────────────────────────┐
│ Rule 2: Poor Credit Check       │
├─────────────────────────────────┤
│ IF credit_score < 580           │
│ THEN Decision = REJECTED        │
│      Confidence = 0.95 (95%)    │
└──────────┬──────────────────────┘
           │
    Credit OK (≥580)
           ↓
┌─────────────────────────────────┐
│ Rule 3: Excessive DTI Check     │
├─────────────────────────────────┤
│ IF dti_ratio > 0.55             │
│ THEN Decision = REJECTED        │
│      Confidence = 0.90 (90%)    │
└──────────┬──────────────────────┘
           │
    DTI Acceptable (≤0.55)
           ↓
┌─────────────────────────────────┐
│ Rule 4: High Loan/Poor Credit   │
├─────────────────────────────────┤
│ IF loan_to_income > 4.5         │
│    AND credit_score < 650       │
│ THEN Decision = REJECTED        │
│      Confidence = 0.85 (85%)    │
└──────────┬──────────────────────┘
           │
    Loan and Credit OK
           ↓
┌─────────────────────────────────┐
│ Rule 5: Risk Indicators Count   │
├─────────────────────────────────┤
│ Check multiple risk factors:    │
│ • Fair credit (580-649)         │
│ • Moderate DTI (0.43-0.55)      │
│ • High loan (>3.5x income)      │
│ • Unstable income (<50%)        │
│ • High employment risk (>60%)   │
│ • Anomalies detected            │
│                                 │
│ IF risk_indicators ≥ 2          │
│ THEN Decision = REVIEW          │
│      Confidence = 0.6-0.85      │
└──────────┬──────────────────────┘
           │
    < 2 risk indicators
           ↓
┌─────────────────────────────────┐
│ Rule 6: Approval Scoring        │
├─────────────────────────────────┤
│ Level 1 - Strong Approval:      │
│ • credit_score ≥ 700            │
│ • dti_ratio ≤ 0.35              │
│ • loan_to_income ≤ 3.0          │
│ → Confidence = 0.95             │
│                                 │
│ Level 2 - Standard Approval:    │
│ • credit_score ≥ 650            │
│ • dti_ratio ≤ 0.43              │
│ • loan_to_income ≤ 3.5          │
│ → Confidence = 0.80             │
│                                 │
│ Level 3 - Conditional Approval: │
│ • Other acceptable combinations │
│ → Confidence = 0.70             │
│                                 │
│ THEN Decision = APPROVED        │
└──────────┬──────────────────────┘
           ↓
┌─────────────────────────────────┐
│ OUTPUT: Decision                │
├─────────────────────────────────┤
│ Decision: APPROVED              │
│           REJECTED              │
│           REQUIRES MANUAL REVIEW │
│                                 │
│ Confidence: 0.7 - 1.0           │
│ Risk Score: 0-100               │
│ Explanation: Generated          │
│ Triggered Rules: Logged         │
└─────────────────────────────────┘
```

---

## MCP Server Communication

```
┌──────────────────────────────────────────────────────┐
│        MCP (Model Context Protocol) Layer            │
│            Tool-Based Communication                  │
└──────────────────────────────────────────────────────┘

LangGraph Node          MCP Server                 Tool Interface
    ↓                      ↓                            ↓

Applicant Profile Node
    │
    ├──→ Tool Call ──→ ApplicantProfileMCPServer
    │                 ├─ fetch_applicant_profile()
    │                 ├─ get_employment_history()
    │                 ├─ calculate_income_stability_score()
    │                 └─ get_application_completeness()
    │
    ├──→ Tool Call ──→ MySQL Query
    │                 SELECT * FROM applicant_profiles
    │                 WHERE applicant_id = ?
    │
    └──← Tool Result ← JSON Response
         {
           "applicant_id": "APP001",
           "income_stability_score": 85.0,
           "employment_risk": 20,
           "reasoning": "..."
         }


Financial Risk Node
    │
    ├──→ Tool Call ──→ FinancialRiskMCPServer
    │                 ├─ calculate_dti_ratio()
    │                 ├─ evaluate_credit_risk()
    │                 ├─ assess_loan_amount_risk()
    │                 ├─ detect_anomalies()
    │                 └─ get_risk_factors()
    │
    ├──→ Tool Call ──→ Risk Calculation
    │                 DTI = (Monthly Debt / Monthly Income)
    │                 Risk Level = apply_thresholds(DTI)
    │
    └──← Tool Result ← JSON Response
         {
           "dti_ratio": 0.35,
           "dti_risk_level": "Low",
           "credit_risk_level": "Low",
           "anomalies": []
         }


Decision Synthesis Node
    │
    ├──→ Tool Call ──→ DecisionSynthesisMCPServer
    │                 ├─ synthesize_decision()
    │                 ├─ calculate_risk_score()
    │                 ├─ generate_explanation()
    │                 └─ determine_confidence()
    │
    ├──→ Evaluation ──→ Rules Engine
    │                 Apply 5 decision rules
    │                 Score weighted factors
    │
    └──← Tool Result ← JSON Response
         {
           "decision": "Approved",
           "risk_score": 35.5,
           "confidence_level": 0.92,
           "explanation": "..."
         }


Compliance Node
    │
    ├──→ Tool Call ──→ NotificationSystemMCPServer
    │                 ├─ create_case_id()
    │                 ├─ log_decision()
    │                 ├─ send_notification()
    │                 └─ get_action_summary()
    │
    ├──→ Tool Call ──→ MySQL Insert
    │                 INSERT INTO decisions_audit_log
    │                 (case_id, decision, risk_score, ...)
    │
    └──← Tool Result ← JSON Response
         {
           "case_id": "CASE-ABC123XYZ-20240105",
           "notification_sent": true,
           "audit_logged": true
         }


Key Benefits of MCP:
✓ Standardized tool interface
✓ Agents are independent and testable
✓ Easy to add new agents
✓ Clear request/response format
✓ Enables parallel agent execution (future)
```

---

## Data Flow Through System

```
┌────────────────────────────────────────────────────────────┐
│              DATA TRANSFORMATION FLOW                      │
└────────────────────────────────────────────────────────────┘

1. INPUT
   ┌────────────────────┐
   │ User Submission    │
   │ (Streamlit Form    │
   │  or API JSON)      │
   └─────────┬──────────┘
             ↓
   LoanApplicationRequest
   ├─ applicant_profile
   ├─ credit_info
   ├─ loan_details
   └─ applicant_financials

2. VALIDATION
   ┌────────────────────┐
   │ Pydantic Models    │
   │ • Type checking    │
   │ • Range validation │
   │ • Required fields  │
   └─────────┬──────────┘
             ↓
   Valid JSON Data

3. STATE CREATION
   ┌────────────────────┐
   │ LoanApplicationState
   │ • application_data │
   │ • case_id          │
   │ • loan_id          │
   │ • status           │
   └─────────┬──────────┘
             ↓
   Initial State

4. AGENT PROCESSING
   ┌────────────────────────────────┐
   │ Agent 1: Applicant Analysis    │
   └─────────┬──────────────────────┘
             ↓
   State.applicant_analysis = {
     income_stability_score,
     employment_risk,
     credit_history_summary,
     completeness_flags,
     reasoning
   }
             ↓
   ┌────────────────────────────────┐
   │ Agent 2: Risk Analysis         │
   └─────────┬──────────────────────┘
             ↓
   State.risk_analysis = {
     dti_ratio,
     credit_risk_level,
     loan_amount_risk,
     anomalies,
     risk_factors,
     reasoning
   }
             ↓
   ┌────────────────────────────────┐
   │ Agent 3: Decision Synthesis    │
   └─────────┬──────────────────────┘
             ↓
   State.decision_synthesis = {
     decision (Approved/Rejected/Review),
     risk_score,
     confidence_level,
     explanation
   }
   
   State.final_decision = decision
   State.risk_score = risk_score
   State.confidence_level = confidence_level
             ↓
   ┌────────────────────────────────┐
   │ Agent 4: Compliance Action     │
   └─────────┬──────────────────────┘
             ↓
   State.compliance_action = {
     action_taken,
     notification_sent,
     case_id,
     summary
   }
   
   MySQL INSERT decisions_audit_log

5. OUTPUT GENERATION
   ┌────────────────────┐
   │ DecisionResult     │
   ├─ case_id          │
   ├─ decision         │
   ├─ risk_score       │
   ├─ confidence_level │
   ├─ explanation      │
   ├─ all agent outputs│
   └─ timestamp        │
             ↓
   JSON Response

6. PERSISTENCE
   ┌──────────────────────────────┐
   │ MySQL Database               │
   ├─ decisions_audit_log         │
   │  (complete record)           │
   ├─ notification_log            │
   │  (outbound tracking)         │
   └──────────────────────────────┘
```

---

## System Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│         DEPLOYMENT & SCALING ARCHITECTURE                  │
└─────────────────────────────────────────────────────────────┘

DEVELOPMENT (Current)
┌─────────────────────────────────────┐
│ Single Machine                      │
├─────────────────────────────────────┤
│ ┌─────────────────────────────────┐ │
│ │ Streamlit UI                    │ │
│ │ (Port 8501)                     │ │
│ └────────────┬────────────────────┘ │
│              │                       │
│              ↓                       │
│ ┌─────────────────────────────────┐ │
│ │ FastAPI Server                  │ │
│ │ (Port 8000)                     │ │
│ └────────────┬────────────────────┘ │
│              │                       │
│              ↓                       │
│ ┌─────────────────────────────────┐ │
│ │ MCP Servers (In-Process)        │ │
│ │ • Applicant DB                  │ │
│ │ • Financial Risk                │ │
│ │ • Decision Synthesis            │ │
│ │ • Notification System           │ │
│ └────────────┬────────────────────┘ │
│              │                       │
│              ↓                       │
│ ┌─────────────────────────────────┐ │
│ │ MySQL Database (Local)          │ │
│ │ (Port 3306)                     │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘


PRODUCTION (Future Scaling)
┌──────────────────────────────────────────────────────────┐
│ Load Balancer                                            │
│ (Nginx/HAProxy)                                          │
└────┬─────────────────────────────────────────────────┬──┘
     │                                                 │
     ↓                                                 ↓
┌──────────────────┐                          ┌──────────────────┐
│ FastAPI 1        │                          │ FastAPI N        │
│ (Port 8000)      │  ←    Round Robin    →   │ (Port 8000)      │
└──────┬───────────┘                          └──────┬───────────┘
       │                                             │
       │     Shared MCP Servers (Optional)           │
       └─────→ Microservices Deployment ←────┘
               or In-Process
       │                                             │
       └────────────────┬────────────────────────────┘
                        ↓
            ┌─────────────────────────┐
            │ MySQL Cluster           │
            │ • Master-Slave          │
            │ • Connection Pool       │
            │ (Redundancy)            │
            └─────────────────────────┘
                        ↓
            ┌─────────────────────────┐
            │ Redis Cache (Optional)  │
            │ • Risk thresholds       │
            │ • Session state         │
            └─────────────────────────┘

Benefits of Architecture:
✓ Horizontal scaling of API tier
✓ Load distribution
✓ Fault isolation
✓ Easy updates
✓ High availability
```

This completes the comprehensive visual representation of the system!
