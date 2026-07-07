"""Unit tests for MCP servers"""

import pytest
from src.mcp_servers.risk_rules_db_server import FinancialRiskMCPServer
from src.mcp_servers.decision_synthesis_server import DecisionSynthesisMCPServer


@pytest.mark.asyncio
async def test_financial_risk_dti_calculation():
    """Test DTI ratio calculation"""
    server = FinancialRiskMCPServer({})
    await server.startup()

    result = await server.calculate_dti_ratio(
        monthly_income=5000,
        monthly_debt=1500
    )

    assert result["status"] == "success"
    assert result["dti_ratio"] == 0.30
    assert result["risk_level"] == "Low"

    await server.shutdown()


@pytest.mark.asyncio
async def test_financial_risk_credit_score():
    """Test credit score risk evaluation"""
    server = FinancialRiskMCPServer({})
    await server.startup()

    # High credit score
    result = await server.evaluate_credit_risk(750)
    assert result["risk_level"] == "Low"

    # Medium credit score
    result = await server.evaluate_credit_risk(700)
    assert result["risk_level"] == "Medium"

    # Low credit score
    result = await server.evaluate_credit_risk(600)
    assert result["risk_level"] == "High"

    await server.shutdown()


@pytest.mark.asyncio
async def test_decision_synthesis_approve():
    """Test decision synthesis for approval"""
    server = DecisionSynthesisMCPServer()
    await server.startup()

    result = await server.synthesize_decision(
        credit_score=750,
        dti_ratio=0.30,
        loan_to_income_ratio=2.5,
        income_stability_score=90,
        employment_risk=20
    )

    assert result["status"] == "success"
    assert result["decision"] == "Approved"
    assert result["confidence_level"] > 0.8

    await server.shutdown()


@pytest.mark.asyncio
async def test_decision_synthesis_reject():
    """Test decision synthesis for rejection"""
    server = DecisionSynthesisMCPServer()
    await server.startup()

    result = await server.synthesize_decision(
        credit_score=550,
        dti_ratio=0.70,
        loan_to_income_ratio=5.0,
        income_stability_score=20,
        employment_risk=80
    )

    assert result["status"] == "success"
    assert result["decision"] == "Rejected"

    await server.shutdown()


@pytest.mark.asyncio
async def test_risk_score_calculation():
    """Test risk score calculation"""
    server = DecisionSynthesisMCPServer()
    await server.startup()

    result = await server.calculate_risk_score(
        credit_score=750,
        dti_ratio=0.30,
        loan_to_income_ratio=2.5,
        income_stability_score=90,
        employment_risk=20
    )

    assert result["status"] == "success"
    assert 0 <= result["risk_score"] <= 100
    assert result["risk_interpretation"] == "Low Risk"

    await server.shutdown()


@pytest.mark.asyncio
async def test_anomaly_detection():
    """Test anomaly detection"""
    server = FinancialRiskMCPServer({})
    await server.startup()

    result = await server.detect_anomalies(
        credit_score=750,
        dti_ratio=0.80,
        loan_to_income_ratio=5.0,
        income_stability_score=20
    )

    assert result["status"] == "success"
    assert result["anomaly_detected"] == True
    assert len(result["anomalies"]) > 0

    await server.shutdown()
