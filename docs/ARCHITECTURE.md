# System Architecture - Loan Approval System

## Overview

The Loan Approval System is built on a **microservices-based multi-agent architecture** that leverages AI agents, model context protocols, and deterministic rule engines to make loan decisions.

## Core Design Principles

1. **Modularity** - Each agent has a single, well-defined responsibility
2. **Scalability** - Loosely coupled agents enable independent scaling
3. **Explainability** - Every decision includes detailed reasoning
4. **Auditability** - Complete decision trail for regulatory compliance
5. **Determinism** - Reproducible decisions using predefined rules
6. **Reliability** - Failure isolation prevents cascading errors

## Architectural Layers

### 1. Presentation Layer

**Technology:** Streamlit

**Components:**
- Loan Application Form UI
- Decision Status Display
- Application History Viewer
- System Information Dashboard

**Responsibilities:**
- Collect loan application data from users
- Display decisions with color-coded status
- Show agent-level reasoning and outputs
- Provide case ID tracking

### 2. API Layer

**Technology:** FastAPI

**Components:**
- REST endpoints for loan submission
- Decision status retrieval
- Health checks and system info
- Request logging and error handling

**Responsibilities:**
- Validate incoming requests using Pydantic
- Route requests to orchestrator
- Handle errors gracefully
- Provide OpenAPI documentation

### 3. Orchestration Layer

**Technology:** LangGraph + LangChain

**Components:**
- Application State Machine
- Workflow Graph
- Node Execution Engine
- State Management

**Responsibilities:**
- Coordinate agent execution
- Manage state transitions
- Handle errors and recovery
- Track execution metrics

### 4. Agent Layer

**Technology:** FastMCP (Model Context Protocol)

**Components:**
- Applicant Profile Agent (ApplicantDB)
- Financial Risk Agent (RiskRulesDB)
- Decision Synthesis Agent (DecisionSynthesis)
- Compliance Agent (NotificationSystem)

**Responsibilities:**
- Execute domain-specific analysis
- Provide standardized tool interfaces
- Communicate through MCP protocol
- Return structured outputs

### 5. Data Layer

**Technology:** MySQL

**Components:**
- Applicant Profiles Table
- Risk Thresholds Table
- Loan Applications Table
- Decisions Audit Log
- Notification Log

**Responsibilities:**
- Persist applicant data
- Store business rules
- Maintain audit trail
- Enable historical analysis

## Workflow Execution

```
Input Application
       ↓
┌─────────────────────────────────────┐
│  VALIDATE INPUT NODE                │
│ - Check data completeness          │
│ - Validate ranges                  │
│ - Generate case ID                 │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  APPLICANT PROFILE NODE             │
│ - Fetch profile from MySQL          │
│ - Calculate income stability        │
│ - Assess employment risk            │
│ - Generate completeness flags       │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  FINANCIAL RISK NODE                │
│ - Calculate DTI ratio               │
│ - Evaluate credit score risk        │
│ - Assess loan amount risk           │
│ - Detect anomalies                  │
│ - Generate risk factors             │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  DECISION SYNTHESIS NODE            │
│ - Apply decision rules              │
│ - Calculate aggregate risk score    │
│ - Generate explanation              │
│ - Determine confidence level        │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  COMPLIANCE ACTION NODE             │
│ - Create case ID                    │
│ - Log to audit trail                │
│ - Send notification                 │
│ - Generate action summary           │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  FINALIZE NODE                      │
│ - Mark workflow complete            │
│ - Track execution time              │
│ - Return result                     │
└─────────────────────────────────────┘
       ↓
Decision Result
```

## State Management

### LoanApplicationState

Tracks complete application lifecycle:

```python
- application_data: Input loan application
- case_id: Unique case identifier
- loan_id: Unique loan identifier

# Agent outputs
- applicant_analysis: ApplicantAnalysisResult
- risk_analysis: RiskAnalysisResult
- decision_synthesis: DecisionSynthesisResult
- compliance_action: ComplianceActionResult

# Final decision
- final_decision: Approved/Rejected/Review
- final_explanation: Human-readable explanation
- risk_score: Aggregate risk (0-100)
- confidence_level: Decision confidence (0-1)

# Tracking
- status: pending/processing/completed/failed
- has_errors: Boolean error flag
- error_log: List of errors
- nodes_executed: Executed node sequence
- node_execution_times: Performance metrics
```

## MCP Server Communication

Each agent operates as an MCP server with standardized tool interfaces:

```
┌────────────────────────────────────────┐
│      FastAPI Application               │
│  ┌──────────────────────────────────┐  │
│  │   Orchestrator (LangGraph)       │  │
│  └──────────────────────────────────┘  │
│              ↓  ↓  ↓  ↓                 │
├──────────────────────────────────────┤
│       MCP Tool Interface (Async)      │
├─────────────┬──────────┬──────┬──────┤
│  Applicant  │Financial │Decision│Compliance│
│   Profile   │  Risk    │Synthesis│Notification│
│    Agent    │  Agent   │ Agent  │ Agent    │
├─────────────┴──────────┴──────┴──────┤
│        MySQL Database                 │
│  - applicant_profiles                 │
│  - risk_thresholds                    │
│  - decisions_audit_log                │
│  - notification_log                   │
└────────────────────────────────────────┘
```

## Decision Engine

### Rules-Based Approach

Decisions are determined by predefined rules rather than ML models:

**Advantages:**
- Deterministic and reproducible
- Fast execution (< 2 seconds)
- Auditable decision path
- Easy to modify and test
- No cold start or retraining

**Decision Tree:**

```
Credit Score < 580?
├─ YES → REJECT (High risk)
├─ NO
   └─ DTI > 0.55?
      ├─ YES → REJECT (Debt overload)
      ├─ NO
         └─ High Loan/Income + Low Credit?
            ├─ YES → REJECT (Aggressive + risky)
            ├─ NO
               └─ Multiple Risk Indicators?
                  ├─ 2+ → MANUAL REVIEW
                  ├─ 0-1 → APPROVE
```

### Risk Scoring

Weighted aggregation of individual risk factors:

```
Risk Score = 
  Credit Risk (30%) +
  DTI Risk (30%) +
  Loan Amount Risk (20%) +
  Income Stability Risk (15%) +
  Employment Risk (5%)

Range: 0-100
0-25: Very Low Risk
25-40: Low Risk
40-55: Moderate Risk
55-70: High Risk
70-100: Very High Risk
```

## Data Flow

### 1. Application Submission

```
User Form
   ↓
Streamlit UI
   ↓
HTTP POST /api/loan/submit
   ↓
FastAPI Route (validation)
   ↓
LoanOrchestratorEngine
```

### 2. Processing

```
LoanApplicationState (initial)
   ↓
Validate Input Node
   ↓
Applicant Profile Node (MySQL query)
   ↓
Financial Risk Node (rule evaluation)
   ↓
Decision Synthesis Node (rule engine)
   ↓
Compliance Action Node (MySQL insert)
   ↓
Finalize Node
```

### 3. Result Return

```
DecisionResult
   ↓
JSON Response
   ↓
FastAPI
   ↓
Streamlit UI
   ↓
User Display
```

### 4. Audit Trail

```
All decisions logged to MySQL:
decisions_audit_log table
├─ case_id
├─ decision
├─ risk_score
├─ agent_outputs (JSON)
├─ decision_explanation
└─ timestamp
```

## Error Handling

### Error Propagation

1. **Validation Errors** → 400 Bad Request
2. **Missing Data** → Logged, marked for manual review
3. **Database Errors** → Logged, user-friendly message
4. **Timeout** → Default to manual review

### Error Logging

- Structured JSON logging
- Request ID correlation
- Stack traces for debugging
- Error categorization

## Security Architecture

### Input Validation

- Pydantic models enforce type safety
- Range validation for numeric fields
- Enum validation for categorical fields
- Required field enforcement

### Data Protection

- SQL injection prevention (parameterized queries)
- No sensitive data in logs
- Error messages don't expose implementation details
- Request IDs for audit correlation

### Access Control

- CORS configured appropriately
- Request logging for monitoring
- Rate limiting ready (not implemented)

## Performance Considerations

### Optimization Strategies

1. **Memory Caching** - Risk thresholds cached at startup
2. **Connection Pooling** - MySQL connections reused
3. **Async Processing** - FastAPI handles concurrent requests
4. **Deterministic Rules** - No ML inference latency
5. **Parallel-Ready** - Agents can run concurrently (future)

### Scalability Paths

**Horizontal Scaling:**
- API layer: Deploy multiple FastAPI instances behind load balancer
- Agent layer: Deploy MCP servers independently
- Database: MySQL master-slave or clustering

**Vertical Scaling:**
- Connection pool sizing
- Memory allocation
- CPU optimization

## Monitoring and Observability

### Metrics Tracked

- Request count and latency
- Decision distribution (Approve/Reject/Review)
- Risk score distribution
- Agent execution times
- Error rates by type

### Logging

- Request lifecycle logging
- Agent execution logs
- Database query logs
- Error logs with context

## Future Enhancements

### Short Term
- Add async queue processing for high volume
- Implement Claude LLM for explanations
- Add admin dashboard for decision review

### Medium Term
- Machine learning model for risk scoring
- Real-time monitoring and alerting
- Decision audit reports
- API rate limiting and authentication

### Long Term
- Distributed orchestration (Kubernetes)
- Multi-region deployment
- Advanced analytics and BI integration
- Recommendation engine integration
