# FastAPI Setup Guide - Dependencies Fixed

## Summary of Changes

Your FastAPI project had dependency issues that have been fixed. Here's what was done:

### 1. **Updated requirements.txt**
   - Fixed version compatibility conflicts between packages
   - Updated to versions that work together:
     - FastAPI: 0.110.0+ (from 0.104.1)
     - Pydantic: 2.5.3+ (compatible with new FastAPI)
     - Anthropic SDK: 0.26.0+ (required by langchain-anthropic)
     - LangChain & LangGraph: compatible versions
     - FastMCP: 3.4.0+ (API changed from earlier 0.x versions)

### 2. **Fixed Code Imports and API Changes**

#### src/config.py
   - Added `protected_namespaces = ("settings_",)` to Config class to fix Pydantic v2 warning about `model_name` field

#### src/mcp_servers/base_server.py
   - Changed `from fastmcp import Server` → `from fastmcp import FastMCP`
   - Updated server initialization to use `FastMCP(name, instructions=description)`
   - Fixed tool registration decorator from `@self.server.call_tool()` → `@self.server.tool(description=...)`
   - Updated handle_request method signature to work with new FastMCP API

#### src/orchestration/graph_builder.py
   - Fixed `START` constant import: `from langgraph.graph import START` → defined locally as `START = "__start__"`
   - LangGraph 0.1+ uses string constants instead of sentinel objects

## How to Use

### Setup Virtual Environment
```bash
cd /home/ubuntu/Desktop/loan-approval-system
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Verify Installation
```bash
python3 -c "from src.api.app import app; print('✓ Setup successful!')"
```

### Run the Server
```bash
source venv/bin/activate
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- Base URL: http://localhost:8000
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Key Dependencies Installed

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | 0.139.0 | REST API framework |
| uvicorn | 0.50.0 | ASGI server |
| pydantic | 2.13.4 | Data validation |
| pydantic-settings | 2.1.0 | Configuration management |
| anthropic | 0.26.0+ | Claude API client |
| langchain | 0.1.20 | LLM framework |
| langchain-anthropic | 0.1.13+ | Claude integration |
| langgraph | 0.1.0+ | Graph-based workflows |
| fastmcp | 3.4.3 | Model Context Protocol |
| mysql-connector-python | 8.2.0 | MySQL database driver |

## Troubleshooting

### If you get import errors:
1. Ensure venv is activated: `source venv/bin/activate`
2. Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`
3. Check Python version: `python3 --version` (requires Python 3.8+)

### For FastAPI warnings about Starlette:
These are deprecation warnings from the frameworks and don't affect functionality. They'll be resolved in future updates.

## Next Steps

Your FastAPI application is now properly configured. You can:
1. Start developing your endpoints
2. Add database models and migrations
3. Configure environment variables in `.env` file
4. Add authentication and authorization
5. Deploy using a production ASGI server
