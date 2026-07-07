# API Reference - Loan Approval System

## Overview

FastAPI REST API for the Loan Approval System. All endpoints accept JSON and return JSON.

**Base URL:** `http://localhost:8000/api`

## Authentication

Currently no authentication required. In production, implement JWT or OAuth2.

## Response Format

### Success Response

```json
{
  "case_id": "CASE-ABC123XYZ-20240105143022",
  "applicant_id": "APP001",
  "decision": "Approved",
  "risk_score": 35.5,
  "confidence_level": 0.92,
  "explanation": "...",
  "timestamp": "2024-01-05T14:30:22.123456"
}
```

### Error Response

```json
{
  "error": "Error Type",
  "message": "Human-readable error message",
  "request_id": "abc123def456"
}
```

## Endpoints

### Health Check

Check if API is running and healthy.

**Endpoint:**
```
GET /api/loan/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Loan Approval System API",
  "version": "1.0.0"
}
```

**Status Codes:**
- `200 OK` - Service is healthy

---

### Submit Loan Application

Submit a new loan application for decision.

**Endpoint:**
```
POST /api/loan/submit
```

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "applicant_profile": {
    "applicant_id": "APP001",
    "age": 35,
    "employment_type": "Salaried",
    "years_employed": 5.0,
    "income": 75000,
    "location": "New York"
  },
  "credit_info": {
    "credit_score": 720,
    "years_credit_history": 7.0
  },
  "loan_details": {
    "loan_amount": 200000,
    "tenure_months": 60,
    "purpose": "Home"
  },
  "applicant_financials": {
    "existing_liabilities": 25000,
    "monthly_expenses": 2500
  }
}
```

**Response:**
```json
{
  "case_id": "CASE-ABC123XYZ-20240105143022",
  "applicant_id": "APP001",
  "decision": "Approved",
  "risk_score": 35.5,
  "confidence_level": 0.92,
  "explanation": "Loan Application Decision: Approved\nRisk Assessment: Low Risk (Score: 35.5/100)\n\nKey Factors:\n  • Credit Score: 720 - Strong\n  • Debt-to-Income Ratio: 25.0% - Healthy",
  "applicant_analysis": {
    "applicant_id": "APP001",
    "income_stability_score": 85.0,
    "employment_risk": 0,
    "credit_history_summary": "Credit score: 720, History: 7.0 years",
    "application_completeness_flags": {
      "has_monthly_expenses": true,
      "has_existing_liabilities": true,
      "valid_credit_score": true,
      "positive_income": true,
      "valid_employment_type": true
    },
    "reasoning": "Analyzed employment stability and income patterns..."
  },
  "risk_analysis": {
    "dti_ratio": 0.25,
    "dti_risk_level": "Low",
    "credit_risk_level": "Low",
    "loan_amount_risk": "Low",
    "anomaly_detected": false,
    "anomaly_description": null,
    "risk_factors": {
      "dti_ratio": 0.25,
      "credit_score": 720,
      "loan_to_income_ratio": 2.67,
      "anomalies_count": 0
    },
    "reasoning": "DTI ratio: 0.25 (Low). Credit risk: Low. Loan amount risk: Low"
  },
  "decision_synthesis": {
    "decision": "Approved",
    "risk_score": 35.5,
    "confidence_level": 0.92,
    "key_decision_factors": {
      "credit_score": 720,
      "dti_ratio": "0.25",
      "loan_to_income": "2.67x",
      "income_stability": "85/100"
    },
    "explanation": "Loan Application Decision: Approved..."
  },
  "compliance_action": {
    "action_taken": "logged_and_notified",
    "notification_sent": true,
    "case_id": "CASE-ABC123XYZ-20240105143022",
    "timestamp": "2024-01-05T14:30:22.123456",
    "summary": "Loan application approved. Proceed with offer generation and funding preparation."
  },
  "timestamp": "2024-01-05T14:30:22.123456"
}
```

**Status Codes:**
- `200 OK` - Application processed successfully
- `400 Bad Request` - Invalid input data
- `500 Internal Server Error` - Processing error
- `503 Service Unavailable` - Service not initialized

**Field Details:**

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| applicant_id | string | Yes | Unique identifier for applicant |
| age | integer | Yes | Must be 18-80 |
| employment_type | enum | Yes | Salaried, Self-Employed, Business Owner, Freelancer, Retired |
| years_employed | float | Yes | Years in current employment (≥ 0) |
| income | number | Yes | Annual income (> 0) |
| location | string | Yes | Geographic location |
| credit_score | integer | Yes | 300-850 range |
| years_credit_history | float | Yes | Years (≥ 0) |
| loan_amount | number | Yes | Requested amount (> 0) |
| tenure_months | integer | Yes | 12-360 months |
| purpose | string | Yes | Loan purpose |
| existing_liabilities | number | No | Current debt (≥ 0) |
| monthly_expenses | number | No | Monthly expenses |

---

### Get Decision Status

Retrieve a previously made decision by Case ID.

**Endpoint:**
```
GET /api/loan/{case_id}
```

**Path Parameters:**
- `case_id` (string, required) - Case ID from submission response

**Response:**
```json
{
  "case_id": "CASE-ABC123XYZ-20240105143022",
  "applicant_id": "APP001",
  "decision": "Approved",
  "risk_score": 35.5,
  "confidence_level": 0.92,
  "explanation": "Loan Application Decision: Approved...",
  "timestamp": "2024-01-05T14:30:22.123456"
}
```

**Status Codes:**
- `200 OK` - Decision found
- `404 Not Found` - Case ID not found
- `500 Internal Server Error` - Server error
- `503 Service Unavailable` - Service not available

---

### Orchestration Information

Get information about the orchestration engine and workflow.

**Endpoint:**
```
GET /api/loan/orchestration/info
```

**Response:**
```json
{
  "name": "Loan Approval Orchestration Graph",
  "nodes": [
    "validate_input",
    "applicant_profile",
    "financial_risk",
    "decision_synthesis",
    "compliance_action",
    "finalize"
  ],
  "workflow": "Sequential workflow: Input Validation → Applicant Profile → Financial Risk → Decision Synthesis → Compliance → Finalization",
  "status": "operational"
}
```

**Status Codes:**
- `200 OK` - Information retrieved
- `503 Service Unavailable` - Orchestrator not available

---

## Decision Outcomes

### Approved

Loan application approved for funding.

**Triggers:**
- Credit score ≥ 700 AND DTI ≤ 0.35 AND Loan-to-Income ≤ 3.0 (Strong)
- Credit score ≥ 650 AND DTI ≤ 0.43 AND Loan-to-Income ≤ 3.5 (Standard)
- Other acceptable metric combinations (Conditional)

**Risk Score:** Typically 0-40

---

### Rejected

Loan application rejected.

**Triggers:**
- Credit score < 580
- DTI ratio > 0.55
- High loan-to-income (> 4.5) with poor credit (< 650)
- Critical anomalies detected

**Risk Score:** Typically 70-100

---

### Requires Manual Review

Application requires human review.

**Triggers:**
- Fair credit score (580-649)
- Moderate DTI ratio (0.43-0.55)
- High loan amount (ratio > 3.5)
- Unstable income (score < 50)
- Employment risk > 60%
- 2+ risk indicators present

**Risk Score:** Typically 40-70

---

## Error Codes

### Validation Errors (400)

```json
{
  "error": "Validation Error",
  "message": "Invalid application data: age must be between 18 and 80",
  "request_id": "abc123"
}
```

### Not Found (404)

```json
{
  "error": "Not Found",
  "message": "Case CASE-INVALID not found",
  "request_id": "abc123"
}
```

### Server Error (500)

```json
{
  "error": "Internal Server Error",
  "message": "Error processing loan application: database connection failed",
  "request_id": "abc123"
}
```

### Service Unavailable (503)

```json
{
  "error": "Service Unavailable",
  "message": "Service not available - orchestrator not initialized",
  "request_id": "abc123"
}
```

---

## Request/Response Examples

### Example 1: Approval Scenario

**Request:**
```bash
curl -X POST http://localhost:8000/api/loan/submit \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_profile": {
      "applicant_id": "APP001",
      "age": 35,
      "employment_type": "Salaried",
      "years_employed": 8.0,
      "income": 100000,
      "location": "New York"
    },
    "credit_info": {
      "credit_score": 760,
      "years_credit_history": 10.0
    },
    "loan_details": {
      "loan_amount": 250000,
      "tenure_months": 360,
      "purpose": "Home"
    },
    "applicant_financials": {
      "existing_liabilities": 30000,
      "monthly_expenses": 3000
    }
  }'
```

**Response:**
```json
{
  "case_id": "CASE-XYZ123ABC-20240105140000",
  "decision": "Approved",
  "risk_score": 28.5,
  "confidence_level": 0.95
}
```

### Example 2: Rejection Scenario

**Request:**
```bash
curl -X POST http://localhost:8000/api/loan/submit \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_profile": {
      "applicant_id": "APP002",
      "age": 50,
      "employment_type": "Unemployed",
      "years_employed": 0,
      "income": 20000,
      "location": "unknown"
    },
    "credit_info": {
      "credit_score": 520,
      "years_credit_history": 2.0
    },
    "loan_details": {
      "loan_amount": 150000,
      "tenure_months": 60,
      "purpose": "Business"
    },
    "applicant_financials": {
      "existing_liabilities": 80000,
      "monthly_expenses": 4000
    }
  }'
```

**Response:**
```json
{
  "case_id": "CASE-ABC789XYZ-20240105141000",
  "decision": "Rejected",
  "risk_score": 92.3,
  "confidence_level": 0.98
}
```

---

## Rate Limiting

Not currently implemented. Production deployment should add:

```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)
@limiter.limit("100/minute")
```

---

## Pagination

Not applicable for this API (decisions returned individually).

---

## Versioning

API version: `1.0.0`

Track version from endpoint: `GET /api/loan/health`

---

## Changelog

### Version 1.0.0 (Current)
- Initial release
- 4 MCP agents
- Rules-based decision engine
- MySQL persistence
- Full audit trail

---

## Support

For API issues:

1. Check request format against examples
2. Verify all required fields present
3. Review error message and request_id
4. Check MySQL connection
5. Review logs in FastAPI console
