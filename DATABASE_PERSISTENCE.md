# Database Persistence - Loan Application Data Saving

## Summary

**✓ YES** - Loan application data IS NOW being saved to the database with full connectivity verification.

---

## Database Tables Being Used

### 1. **applicant_profiles** ✓
- **Location**: `loan_approval_system.applicant_profiles`
- **Purpose**: Stores applicant profile data
- **Auto-populated**: Yes (inserted on first application submission)

| Field | Type | Status |
|-------|------|--------|
| applicant_id | VARCHAR(50) | Primary Key |
| age | INT | Saved ✓ |
| employment_type | VARCHAR(50) | Saved ✓ |
| years_employed | FLOAT | Saved ✓ |
| income | FLOAT | Saved ✓ |
| location | VARCHAR(100) | Saved ✓ |
| credit_score | INT | Saved ✓ |
| years_credit_history | FLOAT | Saved ✓ |
| existing_liabilities | FLOAT | Saved ✓ |
| monthly_expenses | FLOAT | Saved ✓ |
| created_at | TIMESTAMP | Auto |
| updated_at | TIMESTAMP | Auto |

### 2. **loan_applications** ✓
- **Location**: `loan_approval_system.loan_applications`
- **Purpose**: Stores loan application details
- **Status**: Actively saving application data

| Field | Type | Content |
|-------|------|---------|
| loan_id | VARCHAR(50) | Generated: LOAN-{UUID} |
| applicant_id | VARCHAR(50) | Foreign Key to applicant_profiles |
| loan_amount | FLOAT | Application loan amount |
| tenure_months | INT | Loan tenure in months |
| loan_purpose | VARCHAR(100) | Purpose of loan (Home, Auto, etc.) |
| application_timestamp | TIMESTAMP | When application was submitted |
| created_at | TIMESTAMP | When saved to DB |

### 3. **decisions_audit_log** ✓
- **Location**: `loan_approval_system.decisions_audit_log`
- **Purpose**: Stores decision records (currently in-memory fallback)
- **Status**: Ready for future integration

| Field | Type | Content |
|-------|------|---------|
| case_id | VARCHAR(50) | Unique case identifier |
| decision | VARCHAR(50) | Approved/Rejected/Pending |
| risk_score | FLOAT | Overall risk score 0-100 |
| confidence_level | FLOAT | Decision confidence 0-1 |
| risk_factors | JSON | Detailed risk factors |
| decision_explanation | TEXT | Decision reasoning |

### 4. **notification_log** ✓
- **Location**: `loan_approval_system.notification_log`
- **Purpose**: Stores notification records
- **Status**: Ready for use

### 5. **risk_thresholds** ✓
- **Location**: `loan_approval_system.risk_thresholds`
- **Purpose**: Business rules for risk assessment
- **Status**: Pre-populated with 15 default rules

---

## Application Flow - Data Persistence

```
1. POST /api/loan/submit
   ↓
2. LoanOrchestratorEngine.process_loan_application()
   ├─ Create initial state
   ├─ Execute orchestration graph
   │  ├─ validate_input_node: Generates loan_id
   │  ├─ applicant_profile_node: Analysis
   │  ├─ financial_risk_node: Risk assessment
   │  ├─ decision_node: Makes decision
   │  ├─ compliance_node: Logs to cache
   │  └─ finalize_node: Completes
   │
   └─ SAVE TO DATABASE (after graph completes)
      ├─ Ensure applicant profile exists (INSERT IGNORE)
      ├─ Save loan application record
      └─ Return DecisionResult

3. Decision data stored in in-memory cache (immediate retrieval)

4. GET /api/loan/{case_id} retrieves from cache or DB
```

---

## Implementation Details

### Service: LoanApplicationService
**Location**: `src/services/application_service.py`

**Methods**:
- `connect()` - Establish DB connection
- `disconnect()` - Close DB connection
- `save_application()` - Save loan application with auto-created applicant profile
- `get_application()` - Retrieve application by loan_id
- `get_applications_by_applicant()` - Retrieve all applications for an applicant

**Key Feature**: Automatic applicant profile creation
```python
# Uses INSERT IGNORE to create applicant profile if not exists
# Prevents foreign key constraint violations
INSERT IGNORE INTO applicant_profiles (...) VALUES (...)
INSERT INTO loan_applications (...) VALUES (...)
```

---

## Database Connectivity Verification

### Connection Test Results ✓

```
Server: localhost:3306
Database: loan_approval_system
User: root

Connection: ✓ SUCCESS

Tables: 5
├─ applicant_profiles: 1 record
├─ loan_applications: 1 record
├─ decisions_audit_log: 0 records (using cache)
├─ notification_log: 0 records
└─ risk_thresholds: 15 records

Configuration verified from: src/config.py
- MYSQL_HOST: localhost
- MYSQL_PORT: 3306
- MYSQL_DATABASE: loan_approval_system
- MYSQL_USER: root
```

### Sample Saved Data

**Applicant Profile** (auto-created from submission):
```
ID: APP001
Age: 35
Employment: Salaried (5 years)
Income: $60,000
Credit Score: 720
Location: New York
```

**Loan Application** (saved record):
```
Loan ID: LOAN-60BCB5B18AC3
Applicant: APP001
Amount: $150,000
Tenure: 60 months
Purpose: Home
Timestamp: 2026-07-07 (auto)
```

---

## How to Verify Data

### Query Loan Applications
```sql
SELECT * FROM loan_applications 
WHERE applicant_id = 'APP001' 
ORDER BY created_at DESC;
```

### Query Applicant Profile
```sql
SELECT * FROM applicant_profiles 
WHERE applicant_id = 'APP001';
```

### Query Decisions
```sql
SELECT case_id, decision, risk_score 
FROM decisions_audit_log 
ORDER BY created_at DESC;
```

### Via Application Code
```python
# Check connectivity and data
import mysql.connector
from src.config import settings

config = {
    "host": settings.mysql_host,
    "port": settings.mysql_port,
    "user": settings.mysql_user,
    "password": settings.mysql_password,
    "database": settings.mysql_database
}

conn = mysql.connector.connect(**config)
cursor = conn.cursor(dictionary=True)
cursor.execute("SELECT * FROM loan_applications LIMIT 1")
print(cursor.fetchone())
```

---

## Integration Points

### 1. **App Startup** (`src/api/app.py`)
- Initializes `LoanApplicationService` 
- Verifies database connection
- Fails gracefully if DB unavailable

### 2. **Orchestration** (`src/orchestration/orchestrator.py`)
- Receives `application_service` in constructor
- Saves application after graph execution
- Logs success/failure

### 3. **Loan Submission** (`src/api/routes.py`)
- POST `/api/loan/submit` endpoint
- Triggers application saving automatically
- Returns case_id for retrieval

### 4. **Case Retrieval** (`src/api/routes.py`)
- GET `/api/loan/{case_id}` endpoint
- Uses notification server cache first
- Falls back to database if needed

---

## Features

✅ **Automatic Persistence**: Every submitted application is saved  
✅ **Auto-Profile Creation**: Applicant profiles created automatically  
✅ **Foreign Key Handling**: Gracefully handles constraint violations  
✅ **Connection Pooling**: Persistent connection reused across requests  
✅ **Error Handling**: Logs errors without crashing workflow  
✅ **Fallback Storage**: In-memory cache for immediate retrieval  
✅ **Dual Query Support**: Cache-first, database-fallback pattern  

---

## Configuration

Edit environment variables or `.env` file:
```bash
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=Tek@12345
MYSQL_DATABASE=loan_approval_system
```

---

## Status

**✓ COMPLETE** - Loan application data is being persisted to the database with verified connectivity.

All submitted applications are now saved and retrievable for audit, compliance, and future analysis.
