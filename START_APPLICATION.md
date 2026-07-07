# How to Start the Loan Approval System

## Prerequisites Check

Before starting, verify everything is installed:

```bash
# Check Python version
python --version  # Should be 3.9+

# Check MySQL is running
mysql -u root -p -e "SELECT VERSION();"
```

---

## Step-by-Step Startup Guide

### Step 1: Navigate to Project Directory

```bash
cd /home/ubuntu/Desktop/loan-approval-system
```

### Step 2: Set Up Virtual Environment (FIRST TIME ONLY - HIGHLY RECOMMENDED)

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On Linux/Mac
# OR on Windows:
# venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

**⚠️ IMPORTANT:** If you skip this and already installed dependencies globally:
```bash
# You may need to deactivate any existing environment
deactivate  # if you have one active

# Or clear pip cache
pip cache purge
```

### Step 3: Install Dependencies (First Time Only)

```bash
# Make sure you're in virtual environment (see Step 2)
pip install -r requirements.txt

# Verify installation
pip list
```

### Step 3: Initialize Database (First Time Only)

```bash
# Create database and tables
mysql -u root -p < config/database_schema.sql

# Verify database was created
mysql -u root -p -e "SHOW DATABASES;" | grep loan_approval_system
```

### Step 4: Create Environment File (First Time Only)

```bash
# Copy example to .env
cp config/.env.example .env

# Edit if needed (usually not required for local development)
nano .env
```

---

## Option A: Run FastAPI Server + Streamlit UI (Recommended)

### Terminal 1: Start FastAPI Server

```bash
# Start the REST API server
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Access API:**
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/api/loan/health

---

### Terminal 2: Start Streamlit UI

```bash
# Open a NEW terminal in the same directory
streamlit run src/ui/streamlit_app.py
```

**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
```

**Access UI:**
- Open browser: http://localhost:8501
- Fill in the loan application form
- Click "Submit Application"
- See decision in < 2 seconds

---

## Option B: FastAPI Only (For API Testing)

If you only want to test the API:

```bash
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
```

Then test with curl:

```bash
# Health check
curl http://localhost:8000/api/loan/health

# Submit application
curl -X POST http://localhost:8000/api/loan/submit \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

---

## Option C: Streamlit Only (For UI Testing)

If you only want to test the UI:

```bash
streamlit run src/ui/streamlit_app.py
```

---

## Quick Commands Reference

| Task | Command |
|------|---------|
| Start API | `uvicorn src.api.app:app --port 8000 --reload` |
| Start UI | `streamlit run src/ui/streamlit_app.py` |
| Run Tests | `pytest tests/ -v` |
| Health Check | `curl http://localhost:8000/api/loan/health` |
| Check DB | `mysql -u root -p -D loan_approval_system -e "SELECT COUNT(*) FROM decisions_audit_log;"` |
| View Logs | `tail -f *.log` |

---

## Testing the System

### Via Streamlit UI (Easiest)

1. **Open browser:** http://localhost:8501
2. **Navigate to:** "📝 Loan Application"
3. **Fill in sample data:**
   - Applicant ID: TEST001
   - Age: 35
   - Employment: Salaried
   - Income: $75,000
   - Credit Score: 720
   - Loan Amount: $200,000
4. **Click:** "📤 Submit Application"
5. **See Result:** ✓ APPROVED (or Rejected/Review)

### Via API (curl)

```bash
# Test with approval case
curl -X POST http://localhost:8000/api/loan/submit \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_profile": {
      "applicant_id": "APP001",
      "age": 35,
      "employment_type": "Salaried",
      "years_employed": 5.0,
      "income": 75000,
      "location": "New York"
    },
    "credit_info": {"credit_score": 720, "years_credit_history": 7.0},
    "loan_details": {"loan_amount": 200000, "tenure_months": 60, "purpose": "Home"},
    "applicant_financials": {"existing_liabilities": 25000, "monthly_expenses": 2500}
  }'
```

---

## Stopping the Application

### Stop FastAPI Server
```bash
# In Terminal 1
Ctrl + C
```

### Stop Streamlit UI
```bash
# In Terminal 2
Ctrl + C
```

### Stop MySQL (if needed)
```bash
mysql.server stop
```

---

## Troubleshooting

### Issue: "Port 8000 already in use"

```bash
# Use different port
uvicorn src.api.app:app --port 8001 --reload
```

### Issue: "MySQL Connection Failed"

```bash
# Check MySQL is running
mysql -u root -p -e "SELECT 1;"

# Check credentials in .env
cat .env | grep MYSQL
```

### Issue: "Streamlit won't load"

```bash
# Clear cache and try different port
streamlit cache clear
streamlit run src/ui/streamlit_app.py --server.port 8502
```

### Issue: "Pydantic Validation Error"

Check that:
- Age is between 18-80
- Credit score is between 300-850
- Income and loan amounts are positive
- Employment type is valid

---

## Environment Variables

Create `.env` file or use defaults:

```bash
# FastAPI
API_HOST=0.0.0.0
API_PORT=8000

# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=Tek@12345
MYSQL_DATABASE=loan_approval_system

# Anthropic (for future Claude integration)
ANTHROPIC_API_KEY=your_key_here
MODEL_NAME=claude-3-5-sonnet-20241022
```

---

## Performance Tips

- **First run:** Might be slow while initializing MCP servers
- **Subsequent runs:** Much faster (< 100ms per request)
- **Database queries:** Cached risk thresholds after startup
- **API concurrency:** Handles multiple requests simultaneously

---

## Logs

View application logs:

```bash
# FastAPI logs (in Terminal 1)
# Shows request logs, agent execution times

# Streamlit logs (in Terminal 2)
# Shows UI interactions, API calls

# Application logs
tail -f /tmp/loan-approval*.log  # if enabled in config
```

---

## Next Steps

After starting the application:

1. ✅ **Test with Streamlit UI** - http://localhost:8501
2. ✅ **Try different scenarios** - Approval/Rejection/Review cases
3. ✅ **Check API docs** - http://localhost:8000/docs
4. ✅ **View audit logs** - Query MySQL database
5. ✅ **Review decision reasoning** - See agent outputs in Streamlit

---

## Complete Startup Command (One Liner)

If you want to start both services, run in two terminal tabs:

```bash
# Terminal 1
cd /home/ubuntu/Desktop/loan-approval-system && uvicorn src.api.app:app --port 8000 --reload

# Terminal 2
cd /home/ubuntu/Desktop/loan-approval-system && streamlit run src/ui/streamlit_app.py
```

---

**Ready?** Start with Terminal 1 command above! 🚀
