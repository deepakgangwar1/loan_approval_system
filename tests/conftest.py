"""Pytest configuration and fixtures"""

import pytest
from src.config import settings
from src.mcp_servers.applicant_db_server import ApplicantProfileMCPServer
from src.mcp_servers.risk_rules_db_server import FinancialRiskMCPServer
from src.mcp_servers.decision_synthesis_server import DecisionSynthesisMCPServer
from src.mcp_servers.notification_system_server import NotificationSystemMCPServer


@pytest.fixture
def mysql_config():
    """Provide MySQL configuration"""
    return {
        "host": settings.mysql_host,
        "port": settings.mysql_port,
        "user": settings.mysql_user,
        "password": settings.mysql_password,
        "database": settings.mysql_database
    }


@pytest.fixture
async def applicant_server(mysql_config):
    """Provide initialized Applicant Profile MCP Server"""
    server = ApplicantProfileMCPServer(mysql_config)
    await server.startup()
    yield server
    await server.shutdown()


@pytest.fixture
async def risk_server(mysql_config):
    """Provide initialized Financial Risk MCP Server"""
    server = FinancialRiskMCPServer(mysql_config)
    await server.startup()
    yield server
    await server.shutdown()


@pytest.fixture
async def decision_server():
    """Provide initialized Decision Synthesis MCP Server"""
    server = DecisionSynthesisMCPServer()
    await server.startup()
    yield server
    await server.shutdown()


@pytest.fixture
async def notification_server(mysql_config):
    """Provide initialized Notification System MCP Server"""
    server = NotificationSystemMCPServer(mysql_config)
    await server.startup()
    yield server
    await server.shutdown()


@pytest.fixture
def sample_loan_application():
    """Provide sample loan application for testing"""
    from src.models.loan_application import (
        LoanApplicationRequest,
        ApplicantProfile,
        CreditInfo,
        LoanDetails,
        ApplicantFinancials
    )

    return LoanApplicationRequest(
        applicant_profile=ApplicantProfile(
            applicant_id="TEST001",
            age=35,
            employment_type="Salaried",
            years_employed=5.0,
            income=75000,
            location="New York"
        ),
        credit_info=CreditInfo(
            credit_score=720,
            years_credit_history=7.0
        ),
        loan_details=LoanDetails(
            loan_amount=200000,
            tenure_months=60,
            purpose="Home"
        ),
        applicant_financials=ApplicantFinancials(
            existing_liabilities=25000,
            monthly_expenses=2500
        )
    )
