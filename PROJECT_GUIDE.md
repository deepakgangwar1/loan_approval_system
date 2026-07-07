# Project Guide - Loan Approval System

Welcome to the **Multi-Agent Agentic AI Loan Approval System**! This guide helps you navigate the project.

## 📚 Documentation Map

### Start Here
1. **[README.md](README.md)** - Project overview and features
2. **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup and testing
3. **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - What was built

### Deep Dive
4. **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System design
5. **[docs/API_REFERENCE.md](docs/API_REFERENCE.md)** - API endpoints
6. **[docs/AGENT_RESPONSIBILITIES.md](docs/AGENT_RESPONSIBILITIES.md)** - Agent details

## 🗂️ Project Structure

### Application Code

```
src/
├── config.py                          # ⚙️ Settings management
├── models/
│   └── loan_application.py            # 📋 Data models (Pydantic)
├── mcp_servers/
│   ├── base_server.py                 # 🏗️ Base MCP class
│   ├── applicant_db_server.py         # 👤 Agent 1: Applicant Profile
│   ├── risk_rules_db_server.py        # 📊 Agent 2: Financial Risk
│   ├── decision_synthesis_server.py   # 🎯 Agent 3: Decision
│   └── notification_system_server.py  # 📧 Agent 4: Compliance
├── orchestration/
│   ├── state.py                       # 🔄 State schema
│   ├── nodes.py                       # ⚙️ Workflow nodes
│   ├── graph_builder.py               # 🔗 Graph construction
│   └── orchestrator.py                # 🎼 Main engine
├── api/
│   ├── app.py                         # 🚀 FastAPI server
│   ├── routes.py                      # 🛣️ Endpoints
│   └── middleware.py                  # 📝 Logging/errors
└── ui/
    └── streamlit_app.py               # 🎨 User interface
```

### Configuration & Database

```
config/
├── .env.example                       # 🔑 Environment template
├── database_schema.sql                # 🗄️ MySQL schema
└── requirements.txt                   # 📦 Dependencies
```

### Testing

```
tests/
├── conftest.py                        # 🧩 Fixtures
├── test_mcp_servers.py                # ✅ Unit tests
├── test_orchestrator.py               # 🔄 Integration tests (ready)
└── test_api.py                        # 🌐 API tests (ready)
```

## 🚀 Quick Navigation

### I want to...

#### Run the system
→ See [QUICKSTART.md](QUICKSTART.md)

#### Understand the architecture
→ See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

#### Call the API
→ See [docs/API_REFERENCE.md](docs/API_REFERENCE.md)

#### Add a new agent
1. Create `src/mcp_servers/new_agent_server.py`
2. Extend `BaseMCPServer`
3. Implement `initialize_tools()` method
4. Create agent node in `src/orchestration/nodes.py`
5. Add to graph in `src/orchestration/graph_builder.py`

#### Modify decision rules
→ Edit `src/mcp_servers/decision_synthesis_server.py`
→ Look for `_apply_decision_rules()` method

#### Change database
1. Edit schema in `config/database_schema.sql`
2. Update model references in relevant agent servers
3. Update SQL queries accordingly

#### Test the system
```bash
pytest tests/ -v
```

#### Deploy to production
1. Update `.env` with production credentials
2. Run `config/database_schema.sql` on prod database
3. Deploy FastAPI: `uvicorn src.api.app:app --host 0.0.0.0`
4. Optional: Deploy Streamlit separately

## 📖 Key Code Locations

### By Component

**Configuration**
- Settings: `src/config.py` (lines 1-40)
- Environment: `config/.env.example`

**Data Models**
- All models: `src/models/loan_application.py`
- Enums: Lines 6-27

**Decision Logic**
- Rules engine: `src/mcp_servers/decision_synthesis_server.py:_apply_decision_rules()`
- Risk scoring: `src/mcp_servers/decision_synthesis_server.py:calculate_risk_score()`

**Orchestration**
- State: `src/orchestration/state.py`
- Nodes: `src/orchestration/nodes.py`
- Graph: `src/orchestration/graph_builder.py`

**API**
- Routes: `src/api/routes.py`
- Server setup: `src/api/app.py`

**UI**
- Navigation: `src/ui/streamlit_app.py:render_navigation()`
- Forms: `src/ui/streamlit_app.py:render_loan_application_page()`

## 🎯 Common Tasks

### Task: Add a new decision rule

```python
# File: src/mcp_servers/decision_synthesis_server.py
# Method: _apply_decision_rules()

# Add new rule
if your_condition:
    triggered_rules.append({
        "rule": "your_rule_name",
        "condition": "Your condition description",
        "action": "Approve/Reject/Review"
    })
    return decision, confidence, triggered_rules
```

### Task: Add a new MCP tool

```python
# File: src/mcp_servers/your_server.py

# Create tool method
async def your_tool(self, param1: str, param2: float) -> Dict[str, Any]:
    """Your tool description"""
    return {"status": "success", "result": value}

# Register in initialize_tools()
self.register_tool(
    "your_tool",
    "Tool description",
    self.your_tool,
    {
        "type": "object",
        "properties": {
            "param1": {"type": "string"},
            "param2": {"type": "number"}
        },
        "required": ["param1", "param2"]
    }
)
```

### Task: Add a new API endpoint

```python
# File: src/api/routes.py

@router.get("/your-endpoint")
async def your_endpoint():
    """Your endpoint description"""
    # Implementation
    return {"result": value}
```

## 🐛 Debugging

### Common Issues

**MySQL Connection Failed**
- Check `.env` credentials
- Verify MySQL is running: `mysql -u root -p -e "SELECT 1;"`

**API Won't Start**
- Check port 8000 is free: `lsof -i :8000`
- Try different port: `uvicorn src.api.app:app --port 8001`

**Streamlit Won't Load**
- Clear cache: `streamlit cache clear`
- Try different port: `streamlit run src/ui/streamlit_app.py --server.port 8502`

**Database Schema Issues**
- Drop and recreate: `mysql -u root -p < config/database_schema.sql`
- Check current schema: `mysql -u root -p -D loan_approval_system -e "SHOW TABLES;"`

## 📊 Performance Tips

- Cache risk thresholds at startup (already done)
- Use connection pooling for MySQL (FastAPI handles)
- Consider async queue for high volume (future enhancement)
- Monitor agent execution times in logs

## 🔒 Security Checklist

- [x] Input validation with Pydantic
- [x] SQL injection prevention (parameterized queries)
- [x] Error messages don't expose internals
- [x] Request ID correlation for audit
- [x] CORS configured
- [ ] Add authentication (future)
- [ ] Add rate limiting (future)
- [ ] Add SSL/TLS (production)

## 📚 Learning Resources

### About the Technologies

**FastAPI**
- Official docs: https://fastapi.tiangolo.com/
- Request validation, automatic OpenAPI docs

**LangGraph**
- StateGraph for multi-step workflows
- Great for multi-agent orchestration

**Streamlit**
- Quick UI development: https://streamlit.io/
- No HTML/CSS needed

**MySQL**
- Query reference: https://dev.mysql.com/doc/
- Our schema uses InnoDB for transactions

## 🎓 Architecture Highlights

### Why This Design?

1. **MCP Servers** - Each agent is independent and reusable
2. **LangGraph** - Native multi-agent orchestration with state
3. **Rules Engine** - Fast, auditable, deterministic decisions
4. **Async/Await** - Handles concurrent requests efficiently
5. **MySQL** - Persistent audit trail for compliance

### Key Patterns

- **Agent Pattern** - Each agent has single responsibility
- **MCP Protocol** - Standardized agent communication
- **State Machine** - LangGraph manages workflow state
- **Factory Pattern** - MCP server creation and setup
- **Middleware Pattern** - Request logging and error handling

## 🚦 Status Dashboard

### Component Status

| Component | Status | Tests |
|-----------|--------|-------|
| Config | ✅ Complete | N/A |
| Models | ✅ Complete | N/A |
| MCP Servers | ✅ Complete | ✅ Unit tests |
| Orchestration | ✅ Complete | ✅ Integration ready |
| FastAPI | ✅ Complete | ✅ API tests ready |
| Streamlit | ✅ Complete | ✅ Manual testing |
| Database | ✅ Complete | ✅ SQL schema |
| Documentation | ✅ Complete | ✅ 5 docs |

### What's Ready

- ✅ Development and local testing
- ✅ Code review and walkthrough
- ✅ API testing with curl/Postman
- ✅ UI testing with Streamlit
- ✅ Database schema verification

### What's Next

- [ ] Production deployment
- [ ] Load testing
- [ ] Multi-region setup
- [ ] Advanced analytics

## 📞 Support

### Finding Help

1. **Code questions** → Look for docstrings and type hints
2. **Architecture questions** → See `docs/ARCHITECTURE.md`
3. **API questions** → See `docs/API_REFERENCE.md`
4. **Setup questions** → See `QUICKSTART.md`
5. **Feature questions** → See `README.md`

---

**Next Step:** Start with [QUICKSTART.md](QUICKSTART.md) to run the system! 🚀
