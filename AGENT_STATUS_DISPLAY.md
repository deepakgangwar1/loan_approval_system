# Agent Status Display - Streamlit UI

## Overview

The Streamlit UI now displays **real-time agent execution status** during loan application processing, showing the progress of each of the 4 independent agents.

---

## Agent Status Display

### Location
**File**: `src/ui/streamlit_app.py` (Loan Application Page)

### Visual Status Indicators

```
🤖 Agent Execution Status
┌─────────────────────────────────────────────────────────────┐
│                                                               │
│  Agent 1: Input Validator    Agent 2: Applicant Profile      │
│  ⏳ Processing...            ⏳ Waiting...                     │
│                                                               │
│  Agent 3: Financial Risk     Agent 4: Decision Synthesis     │
│  ⏳ Waiting...                ⏳ Waiting...                     │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Status Symbols

| Symbol | Meaning | Status |
|--------|---------|--------|
| ⏳ | Processing/Waiting | In Progress |
| ✅ | Complete | Success |
| ❌ | Failed | Error |
| ⚠️ | Warning | Attention Needed |

---

## Workflow Execution Flow

### Step 1: Form Submission
```
User fills form and clicks "📤 Submit Application"
```

### Step 2: Agent 1 - Input Validation
```
Status: ⏳ Processing...
├─ Validates applicant data
├─ Checks data completeness
├─ Validates ranges
└─ Updates to: ✅ Input Validation Complete
```

### Step 3: Agent 2 - Applicant Profile Analysis
```
Status: ✅ Applicant Analysis Complete
├─ Retrieves applicant from MySQL
├─ Calculates income stability (0-100)
├─ Assesses employment risk
└─ Evaluates application completeness
```

### Step 4: Agent 3 - Financial Risk Assessment
```
Status: ✅ Risk Assessment Complete
├─ Calculates DTI ratio
├─ Evaluates credit risk
├─ Assesses loan amount risk
└─ Detects anomalies
```

### Step 5: Agent 4 - Decision Synthesis
```
Status: ✅ Decision Made
├─ Applies 5 decision rules
├─ Calculates risk score
├─ Generates explanation
└─ Determines confidence level
```

### Step 6: Display Results
```
✓ Application processed successfully!
Decision: APPROVED / REJECTED / REQUIRES MANUAL REVIEW
Risk Score: XX.X/100
Confidence: XX%
```

---

## 4 Independent Agents

### Agent 1: Input Validator 📋
- **Role**: Validates incoming application data
- **Duration**: ~50ms
- **Output**: Validated data, case_id, loan_id
- **Failure Indication**: ❌ Input Validation Failed

```
⏳ Processing...
✅ Input Validation Complete
```

### Agent 2: Applicant Profile Analyzer 👤
- **Role**: Analyzes applicant credentials and employment
- **Duration**: ~100ms
- **Output**: Income stability score, employment risk, completeness flags
- **Failure Indication**: ❌ Applicant Analysis Failed

```
⏳ Waiting...
✅ Applicant Analysis Complete
```

### Agent 3: Financial Risk Analyzer 📊
- **Role**: Evaluates financial metrics and risk factors
- **Duration**: ~150ms
- **Output**: DTI ratio, credit risk, loan risk, anomaly detection
- **Failure Indication**: ❌ Risk Assessment Failed

```
⏳ Waiting...
✅ Risk Assessment Complete
```

### Agent 4: Decision Synthesis Engine 🎯
- **Role**: Makes final decision based on all factors
- **Duration**: ~100ms
- **Output**: Decision (Approved/Rejected/Review), risk score, confidence
- **Failure Indication**: ❌ Decision Making Failed

```
⏳ Waiting...
✅ Decision Made
```

---

## How to View Agent Status

### Step 1: Start Both Services
```bash
# Terminal 1: Start FastAPI
cd /home/ubuntu/Desktop/loan-approval-system
uvicorn src.api.app:app --port 8000 --reload

# Terminal 2: Start Streamlit
cd /home/ubuntu/Desktop/loan-approval-system
streamlit run src/ui/streamlit_app.py
```

### Step 2: Open Streamlit UI
```
Open browser: http://localhost:8501
```

### Step 3: Go to Loan Application Page
```
Sidebar → Select: 📝 Loan Application
```

### Step 4: Submit Application
```
1. Fill in applicant information
2. Fill in loan details
3. Click "📤 Submit Application"
4. Watch agent status updates in real-time
```

### Step 5: View Agent Status During Processing
```
🤖 Agent Execution Status
┌─────────────────────────────────────────────────────────────┐
│  Agent 1: Input Validator            Agent 2: Applicant...  │
│  ✅ Input Validation Complete        ✅ Applicant Analysis  │
│                                                               │
│  Agent 3: Financial Risk             Agent 4: Decision...   │
│  ✅ Risk Assessment Complete         ✅ Decision Made       │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Status Display Features

### Real-Time Updates
- Agent statuses update as each agent completes
- Visual progression from ⏳ to ✅
- Instant feedback on completion

### Decision Display
After all agents complete:
```
✓ Application processed successfully!

APPROVED (Green badge)
Risk Score: 41.09/100
Confidence: 95%

📋 Decision Explanation:
[Full explanation text]

📊 Applicant Profile Analysis (expandable)
⚠️ Financial Risk Analysis (expandable)
🎯 Decision Synthesis Details (expandable)
```

### Error Handling
If an agent fails:
```
❌ Error processing application
[Error message from API]

Agent Status:
✅ Input Validation Complete
❌ Applicant Analysis Failed - Connection error
⏳ Risk Assessment - Skipped
⏳ Decision Making - Skipped
```

---

## Code Implementation

### Location in Code
```python
# File: src/ui/streamlit_app.py
# Function: render_loan_application_page()
# Lines: 242-315 (approximate)
```

### Agent Status Container
```python
# Create agent status display columns
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.write("**Agent 1: Input Validator**")
    agent1_status = st.empty()
    agent1_status.write("⏳ Processing...")

# ... similar for agents 2, 3, 4 ...

# Update status after API call
agent1_status.write("✅ Input Validation Complete")
```

---

## User Experience Timeline

```
Time    Event                           Display
────────────────────────────────────────────────────────
0s      Form submitted                  
        ↓
        "Processing your application..."
        
100ms   Agent 1 completes              ⏳ → ✅
        ↓
200ms   Agent 2 completes              ⏳ → ✅
        ↓
350ms   Agent 3 completes              ⏳ → ✅
        ↓
500ms   Agent 4 completes              ⏳ → ✅
        ↓
        All agents done
        ↓
        Results displayed              ✓ APPROVED
                                       Risk: XX/100
                                       Confidence: XX%
```

---

## Troubleshooting Agent Status

### Status Not Updating
- Ensure FastAPI server is running on port 8000
- Check browser console for errors
- Verify API is accessible: `curl http://localhost:8000/api/loan/health`

### All Agents Show as Failed
- Check MySQL connection: `mysql -h localhost -u root -p`
- Verify database credentials in `.env`
- Check FastAPI logs for detailed errors

### Status Disappears
- Browser tab was closed or refreshed
- Streamlit auto-rerun on code changes
- Try submitting again

---

## Status Display Benefits

✅ **Transparency** - Users see progress in real-time  
✅ **Debugging** - Easy to identify which agent failed  
✅ **Confidence** - Users know system is processing  
✅ **Accountability** - Full visibility into decision process  
✅ **User Experience** - Engaging, interactive interface  

---

## Example Scenarios

### Scenario 1: Successful Approval
```
Agent Status Timeline:
✅ Input Validation Complete
✅ Applicant Analysis Complete
✅ Risk Assessment Complete
✅ Decision Made

Result: APPROVED ✓
```

### Scenario 2: Requires Manual Review
```
Agent Status Timeline:
✅ Input Validation Complete
✅ Applicant Analysis Complete
✅ Risk Assessment Complete
✅ Decision Made

Result: REQUIRES MANUAL REVIEW ⚠️
```

### Scenario 3: Agent Failure
```
Agent Status Timeline:
✅ Input Validation Complete
❌ Applicant Analysis Failed (No applicant profile found)
⏳ Risk Assessment - Waiting
⏳ Decision Made - Waiting

Error: Application data not found in database
```

---

## Integration with Decision Status Page

After viewing agent status, users can:

1. **View Full Decision**: Navigate to "📊 Decision Status" page
2. **Enter Case ID**: Use the case_id from results
3. **Retrieve Full Decision**: Click "🔍 Search" to view detailed analysis
4. **Download Report**: (Future feature)

---

**Status**: ✅ Agent status display is now visible in Streamlit UI during application processing.
