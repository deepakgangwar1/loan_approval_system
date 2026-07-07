"""FastAPI Application Setup"""

import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from src.config import settings
from src.api.middleware import setup_middleware
from src.mcp_servers.applicant_db_server import ApplicantProfileMCPServer
from src.mcp_servers.risk_rules_db_server import FinancialRiskMCPServer
from src.mcp_servers.decision_synthesis_server import DecisionSynthesisMCPServer
from src.mcp_servers.notification_system_server import NotificationSystemMCPServer
from src.orchestration.orchestrator import LoanOrchestratorEngine
from src.services.application_service import LoanApplicationService

logger = logging.getLogger(__name__)

# Global instances
applicant_server = None
risk_server = None
decision_server = None
notification_server = None
orchestrator = None
application_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown"""
    global applicant_server, risk_server, decision_server, notification_server, orchestrator, application_service

    # Startup
    logger.info("Starting Loan Approval System")

    mysql_config = {
        "host": settings.mysql_host,
        "port": settings.mysql_port,
        "user": settings.mysql_user,
        "password": settings.mysql_password,
        "database": settings.mysql_database
    }

    # Initialize services and MCP servers
    try:
        # Initialize application service
        application_service = LoanApplicationService(mysql_config)
        await application_service.connect()
        logger.info("✓ Application Service initialized")

        applicant_server = ApplicantProfileMCPServer(mysql_config)
        await applicant_server.startup()

        risk_server = FinancialRiskMCPServer(mysql_config)
        await risk_server.startup()

        decision_server = DecisionSynthesisMCPServer()
        await decision_server.startup()

        notification_server = NotificationSystemMCPServer(mysql_config)
        await notification_server.startup()

        # Initialize orchestrator
        orchestrator = LoanOrchestratorEngine(
            applicant_server,
            risk_server,
            decision_server,
            notification_server,
            application_service
        )

        logger.info("✓ All MCP servers and services initialized successfully")

    except Exception as e:
        logger.error(f"✗ Failed to initialize services: {str(e)}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Loan Approval System")

    try:
        if application_service:
            await application_service.disconnect()
        if applicant_server:
            await applicant_server.shutdown()
        if risk_server:
            await risk_server.shutdown()
        if decision_server:
            await decision_server.shutdown()
        if notification_server:
            await notification_server.shutdown()

        logger.info("✓ All services shut down successfully")

    except Exception as e:
        logger.error(f"✗ Error during shutdown: {str(e)}")


# Create FastAPI app with lifespan
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="Multi-Agent Agentic AI Loan Approval System",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup custom middleware
setup_middleware(app)

# Import routes
from src.api import routes  # noqa: E402, F401
