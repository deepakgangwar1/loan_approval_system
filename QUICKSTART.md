# Quick Start Guide

## 5-Minute Setup

### Prerequisites Check

```bash
# Verify Python (⚠️ Use python3 on Linux/Mac!)
python3 --version  # Should be 3.9+

# Verify MySQL is running
mysql -u root -p -e "SELECT VERSION();"
```

**⚠️ IMPORTANT on Linux/Mac:** Use `python3`, not `python`!
- If you get "python: command not found", that's normal
- Always use `python3` on Linux/Mac systems

### Installation

#### Step 1: Navigate to Project & Create Virtual Environment

```bash
cd /home/ubuntu/Desktop/loan-approval-system

# Create virtual environment (RECOMMENDED)
# ⚠️ On Linux/Mac, use python3 (NOT python)
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

**⚠️ CRITICAL:** If you get "python: command not found", use `python3` instead!

```bash
# CORRECT for Linux/Mac:
python3 -m venv venv

# CORRECT for Windows:
python -m venv venv
```

**Note:** Virtual environment is **highly recommended** but optional. If you skip it, use `pip3` instead of `pip` in step 2.

#### Step 2: Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt

# Verify installation
pip list | grep -E "fastapi|streamlit|langgraph"
```

#### Step 3: Initialize Database (First Time Only)

```bash
# Create database and tables
mysql -u root -p < config/database_schema.sql

# Verify database was created
mysql -u root -p -e "SHOW DATABASES;" | grep loan_approval_system
```

#### Step 4: Create Environment Configuration

```bash
# Copy example to .env
cp config/.env.example .env

# Edit .env with your MySQL password if needed (usually not required)
nano .env
```

#### Step 5: Test Configuration

```bash
# Test that everything is set up correctly
python -c "from src.config import settings; print(f'✓ Config loaded: {settings.mysql_database}')"
```

**Expected output:** ✓ Config loaded: loan_approval_system

---

### Why Virtual Environment?

**✅ RECOMMENDED (Best Practice):**
- Isolates project dependencies
- Prevents conflicts with system packages
- Easier to manage multiple Python projects
- Industry standard

**❌ WITHOUT VENV (Not Recommended):**
- Installs to system Python globally
- Can cause package conflicts
- Harder to reproduce on other machines
- May require `sudo` and `pip3`

## Running the System

### Option A: FastAPI Server (for API testing)

```bash
# Terminal 1: Start FastAPI server
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload

# Test the API
curl http://localhost:8000/api/loan/health
```

### Option B: Streamlit UI (for interactive testing)

```bash
# Terminal 2: Start Streamlit UI
streamlit run src/ui/streamlit_app.py

# Opens in browser at http://localhost:8501
```

## Testing the System

### Via Streamlit UI (Easiest)

1. Open browser: `http://localhost:8501`
2. Click "📝 Loan Application"
3. Fill in sample data:
   - Name: TEST001
   - Age: 35
   - Income: $75,000
   - Credit Score: 720
   - Loan Amount: $200,000
4. Click "Submit Application"
5. See decision: **✓ APPROVED**

### Via API (curl)

```bash
curl -X POST http://localhost:8000/api/loan/submit \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_profile": {
      "applicant_id": "TEST001",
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
  }'
```

## Test Cases

### Case 1: Clear Approval
```
Age: 35
Income: $100,000
Credit: 750
Loan: $150,000
DTI: 0.25
→ APPROVED (Strong profile)
```

### Case 2: Clear Rejection
```
Age: 45
Income: $30,000
Credit: 550
Loan: $100,000
DTI: 0.70
→ REJECTED (Poor credit, high DTI)
```

### Case 3: Manual Review
```
Age: 40
Income: $60,000
Credit: 680
Loan: $180,000
DTI: 0.45
→ REQUIRES MANUAL REVIEW (Borderline metrics)
```

## Viewing Results

### Case ID
- Format: `CASE-XXXXX-YYYYMMDDHHMMSS`
- Store for later status checks

### Decision Status
In Streamlit UI: "📊 Decision Status" → enter Case ID → "🔍 Search"

### Audit Trail
Check MySQL:
```sql
USE loan_approval_system;
SELECT case_id, decision, risk_score, decision_timestamp 
FROM decisions_audit_log 
LIMIT 10;
```

## Troubleshooting

### MySQL Connection Failed
```bash
# Check MySQL is running
mysql -u root -p -e "SELECT 1;"

# Update .env with correct credentials
nano .env
```

### Port Already in Use
```bash
# FastAPI on different port
uvicorn src.api.app:app --port 8001

# Streamlit on different port
streamlit run src/ui/streamlit_app.py --server.port 8502
```

### Pydantic Validation Error
- Check all required fields are provided
- Verify numeric ranges (age 18-80, credit 300-850)
- Income and loan amounts must be > 0

## Key Files

| File | Purpose |
|------|---------|
| `src/config.py` | Configuration settings |
| `src/api/app.py` | FastAPI server |
| `src/ui/streamlit_app.py` | Streamlit UI |
| `src/orchestration/orchestrator.py` | Main orchestration |
| `config/database_schema.sql` | Database setup |

## Architecture Overview

```
Streamlit UI ↔ FastAPI ↔ Orchestrator ↔ 4 MCP Agents ↔ MySQL
```

1. **Streamlit**: User interface for testing
2. **FastAPI**: REST API server
3. **Orchestrator**: Coordinates agents with LangGraph
4. **Agents**: Applicant, Risk, Decision, Compliance
5. **MySQL**: Data persistence

## Next Steps

1. ✅ **Run the system** - Start both FastAPI and Streamlit
2. ✅ **Test with sample data** - Use Streamlit UI
3. ✅ **Check decision** - Verify result is APPROVED/REJECTED/REVIEW
4. ✅ **View audit log** - Check MySQL decisions_audit_log table
5. ✅ **Explore agent outputs** - Click expanders to see reasoning

## Documentation

- **Full README**: [README.md](README.md)
- **Architecture**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **API Reference**: [docs/API_REFERENCE.md](docs/API_REFERENCE.md)

## Support

For issues or questions, refer to:
- In-code comments
- Log output from FastAPI/Streamlit
- MySQL audit logs

---

**Ready to test?** → Run `streamlit run src/ui/streamlit_app.py` 🚀
