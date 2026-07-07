"""LangGraph Nodes for loan approval orchestration"""

import logging
import time
import uuid
from typing import Dict, Any
from datetime import datetime
from src.orchestration.state import LoanApplicationState
from src.models.loan_application import (
    ApplicantAnalysisResult,
    RiskAnalysisResult,
    DecisionSynthesisResult,
    ComplianceActionResult,
)

logger = logging.getLogger(__name__)


async def validate_input_node(state: LoanApplicationState) -> Dict[str, Any]:
    """Validate incoming loan application data

    Args:
        state: Current application state

    Returns:
        Dictionary with updated state fields
    """
    start_time = time.time()
    node_name = "validate_input_node"

    try:
        logger.info(f"Validating loan application input")

        # Generate case ID and loan ID
        case_id = f"CASE-{uuid.uuid4().hex[:12].upper()}"
        loan_id = f"LOAN-{uuid.uuid4().hex[:12].upper()}"

        # Validate that Pydantic model is valid (already done by FastAPI/Pydantic)
        assert state.application_data.applicant_profile.age >= 18, "Applicant must be 18+"
        assert state.application_data.loan_details.loan_amount > 0, "Loan amount must be positive"
        assert 300 <= state.application_data.credit_info.credit_score <= 850, "Credit score out of range"

        execution_time = time.time() - start_time

        logger.info(f"✓ Input validation passed (Case: {case_id})")
        return {
            "case_id": case_id,
            "loan_id": loan_id,
            "status": "processing",
            "nodes_executed": state.nodes_executed + [node_name],
            "node_execution_times": {**state.node_execution_times, node_name: execution_time}
        }

    except Exception as e:
        logger.error(f"✗ Input validation failed: {str(e)}")
        return {
            "status": "failed",
            "has_errors": True,
            "error_log": state.error_log + [{
                "timestamp": datetime.utcnow().isoformat(),
                "node": node_name,
                "error": str(e)
            }]
        }


async def applicant_profile_node(
    state: LoanApplicationState,
    applicant_server: Any
) -> Dict[str, Any]:
    """Invoke Applicant Profile MCP Server

    Args:
        state: Current application state
        applicant_server: ApplicantProfileMCPServer instance

    Returns:
        Dictionary with updated state fields
    """
    start_time = time.time()
    node_name = "applicant_profile_node"

    try:
        logger.info("Invoking Applicant Profile Agent")

        applicant_id = state.application_data.applicant_profile.applicant_id

        # Call MCP server tools
        profile_result = await applicant_server.fetch_applicant_profile(applicant_id)
        employment_result = await applicant_server.get_employment_history(applicant_id)
        income_stability_result = await applicant_server.calculate_income_stability_score(applicant_id)
        completeness_result = await applicant_server.get_application_completeness(applicant_id)

        # Extract results
        if any(r.get("status") == "error" for r in [profile_result, employment_result, income_stability_result]):
            raise Exception("Applicant profile data not found")

        # Build analysis result
        analysis = ApplicantAnalysisResult(
            applicant_id=applicant_id,
            income_stability_score=income_stability_result.get("income_stability_score", 50),
            employment_risk=employment_result.get("employment_risk_adjustment", 50),
            credit_history_summary=f"Credit score: {state.application_data.credit_info.credit_score}, "
                                   f"History: {state.application_data.credit_info.years_credit_history} years",
            application_completeness_flags=completeness_result.get("completeness_flags", {}),
            reasoning=f"Analyzed employment stability and income patterns. "
                     f"Income stability score: {income_stability_result.get('income_stability_score')}. "
                     f"Employment risk: {employment_result.get('employment_risk_adjustment')}"
        )

        execution_time = time.time() - start_time

        logger.info(f"✓ Applicant Profile Agent completed ({execution_time:.2f}s)")
        return {
            "applicant_analysis": analysis,
            "nodes_executed": state.nodes_executed + [node_name],
            "node_execution_times": {**state.node_execution_times, node_name: execution_time}
        }

    except Exception as e:
        logger.error(f"✗ Applicant Profile Agent failed: {str(e)}")
        return {
            "applicant_analysis_error": str(e),
            "has_errors": True,
            "error_log": state.error_log + [{
                "timestamp": datetime.utcnow().isoformat(),
                "node": node_name,
                "error": str(e)
            }]
        }


async def financial_risk_node(
    state: LoanApplicationState,
    risk_server: Any
) -> Dict[str, Any]:
    """Invoke Financial Risk Analysis MCP Server

    Args:
        state: Current application state
        risk_server: FinancialRiskMCPServer instance

    Returns:
        Dictionary with updated state fields
    """
    start_time = time.time()
    node_name = "financial_risk_node"

    try:
        logger.info("Invoking Financial Risk Analysis Agent")

        # Extract data
        income = state.application_data.applicant_profile.income
        liabilities = state.application_data.applicant_financials.existing_liabilities
        credit_score = state.application_data.credit_info.credit_score
        loan_amount = state.application_data.loan_details.loan_amount

        # Calculate monthly values
        monthly_income = income / 12
        monthly_debt = (liabilities / 12) if liabilities > 0 else 0

        # Call MCP server tools
        dti_result = await risk_server.calculate_dti_ratio(monthly_income, monthly_debt)
        credit_risk = await risk_server.evaluate_credit_risk(credit_score)
        loan_amount_risk = await risk_server.assess_loan_amount_risk(income, loan_amount)
        anomalies_result = await risk_server.detect_anomalies(
            credit_score,
            dti_result.get("dti_ratio", 0),
            loan_amount_risk.get("loan_to_income_ratio", 0),
            state.applicant_analysis.income_stability_score if state.applicant_analysis else 50
        )

        # Build analysis result
        analysis = RiskAnalysisResult(
            dti_ratio=dti_result.get("dti_ratio", 0),
            dti_risk_level=dti_result.get("risk_level", "Medium"),
            credit_risk_level=credit_risk.get("risk_level", "Medium"),
            loan_amount_risk=loan_amount_risk.get("risk_level", "Medium"),
            anomaly_detected=anomalies_result.get("anomaly_detected", False),
            anomaly_description=str(anomalies_result.get("anomalies", [])),
            risk_factors={
                "dti_ratio": dti_result.get("dti_ratio"),
                "credit_score": credit_score,
                "loan_to_income_ratio": loan_amount_risk.get("loan_to_income_ratio"),
                "anomalies_count": anomalies_result.get("anomaly_count", 0)
            },
            reasoning=f"DTI ratio: {dti_result.get('dti_ratio'):.2f} ({dti_result.get('risk_level')}). "
                     f"Credit risk: {credit_risk.get('risk_level')}. "
                     f"Loan amount risk: {loan_amount_risk.get('risk_level')}"
        )

        execution_time = time.time() - start_time

        logger.info(f"✓ Financial Risk Analysis Agent completed ({execution_time:.2f}s)")
        return {
            "risk_analysis": analysis,
            "nodes_executed": state.nodes_executed + [node_name],
            "node_execution_times": {**state.node_execution_times, node_name: execution_time}
        }

    except Exception as e:
        logger.error(f"✗ Financial Risk Analysis Agent failed: {str(e)}")
        return {
            "risk_analysis_error": str(e),
            "has_errors": True,
            "error_log": state.error_log + [{
                "timestamp": datetime.utcnow().isoformat(),
                "node": node_name,
                "error": str(e)
            }]
        }


async def decision_synthesis_node(
    state: LoanApplicationState,
    decision_server: Any
) -> Dict[str, Any]:
    """Invoke Decision Synthesis MCP Server

    Args:
        state: Current application state
        decision_server: DecisionSynthesisMCPServer instance

    Returns:
        Dictionary with updated state fields
    """
    start_time = time.time()
    node_name = "decision_synthesis_node"

    try:
        logger.info("Invoking Decision Synthesis Agent")

        # Prepare inputs from previous agents
        credit_score = state.application_data.credit_info.credit_score
        dti_ratio = state.risk_analysis.dti_ratio if state.risk_analysis else 0.5
        loan_to_income_ratio = state.risk_analysis.risk_factors.get("loan_to_income_ratio", 2.0) if state.risk_analysis else 2.0
        income_stability = state.applicant_analysis.income_stability_score if state.applicant_analysis else 50
        employment_risk = state.applicant_analysis.employment_risk if state.applicant_analysis else 50
        anomalies = []
        if state.risk_analysis and state.risk_analysis.anomaly_detected:
            anomalies = eval(state.risk_analysis.anomaly_description) if isinstance(state.risk_analysis.anomaly_description, str) else []

        # Call MCP server tools
        decision_result = await decision_server.synthesize_decision(
            credit_score=credit_score,
            dti_ratio=dti_ratio,
            loan_to_income_ratio=loan_to_income_ratio,
            income_stability_score=income_stability,
            employment_risk=employment_risk,
            anomalies=anomalies
        )

        risk_score_result = await decision_server.calculate_risk_score(
            credit_score=credit_score,
            dti_ratio=dti_ratio,
            loan_to_income_ratio=loan_to_income_ratio,
            income_stability_score=income_stability,
            employment_risk=employment_risk
        )

        explanation_result = await decision_server.generate_explanation(
            decision=decision_result.get("decision"),
            risk_score=risk_score_result.get("risk_score", 50),
            credit_score=credit_score,
            dti_ratio=dti_ratio,
            triggered_rules=decision_result.get("triggered_rules", [])
        )

        # Build decision result
        final_decision = decision_result.get("decision")
        risk_score = risk_score_result.get("risk_score", 50)
        final_explanation = explanation_result.get("explanation", "")

        synthesis = DecisionSynthesisResult(
            decision=final_decision,
            risk_score=risk_score,
            confidence_level=decision_result.get("confidence_level", 0.7),
            key_decision_factors={
                "credit_score": str(credit_score),
                "dti_ratio": f"{dti_ratio:.2f}",
                "loan_to_income": f"{loan_to_income_ratio:.1f}x",
                "income_stability": f"{income_stability:.0f}/100"
            },
            explanation=final_explanation
        )

        execution_time = time.time() - start_time

        logger.info(f"✓ Decision Synthesis Agent completed - Decision: {final_decision} ({execution_time:.2f}s)")
        return {
            "decision_synthesis": synthesis,
            "final_decision": final_decision,
            "risk_score": risk_score,
            "confidence_level": decision_result.get("confidence_level", 0.7),
            "final_explanation": final_explanation,
            "nodes_executed": state.nodes_executed + [node_name],
            "node_execution_times": {**state.node_execution_times, node_name: execution_time}
        }

    except Exception as e:
        logger.error(f"✗ Decision Synthesis Agent failed: {str(e)}")
        return {
            "decision_synthesis_error": str(e),
            "final_decision": "Pending",
            "final_explanation": f"Decision synthesis failed: {str(e)}",
            "has_errors": True,
            "error_log": state.error_log + [{
                "timestamp": datetime.utcnow().isoformat(),
                "node": node_name,
                "error": str(e)
            }]
        }


async def compliance_action_node(
    state: LoanApplicationState,
    notification_server: Any
) -> Dict[str, Any]:
    """Invoke Compliance & Action Orchestrator MCP Server

    Args:
        state: Current application state
        notification_server: NotificationSystemMCPServer instance

    Returns:
        Dictionary with updated state fields
    """
    start_time = time.time()
    node_name = "compliance_action_node"

    try:
        logger.info("Invoking Compliance & Action Orchestrator Agent")

        # Log decision to audit trail
        log_result = await notification_server.log_decision(
            case_id=state.case_id,
            loan_id=state.loan_id,
            applicant_id=state.application_data.applicant_profile.applicant_id,
            decision=state.final_decision,
            risk_score=state.risk_score,
            confidence_level=state.confidence_level,
            dti_ratio=state.risk_analysis.dti_ratio if state.risk_analysis else 0,
            credit_risk_level=state.risk_analysis.credit_risk_level if state.risk_analysis else "Medium",
            loan_amount_risk=state.risk_analysis.loan_amount_risk if state.risk_analysis else "Medium",
            income_stability_score=state.applicant_analysis.income_stability_score if state.applicant_analysis else 0,
            employment_risk=state.applicant_analysis.employment_risk if state.applicant_analysis else 0,
            risk_factors=state.decision_synthesis.key_decision_factors if state.decision_synthesis else {},
            decision_explanation=state.final_explanation,
            agent_outputs=state.to_dict()
        )

        # Send notification
        notification_result = await notification_server.send_notification(
            case_id=state.case_id,
            decision=state.final_decision
        )

        # Get action summary
        action_result = await notification_server.get_action_summary(
            case_id=state.case_id,
            decision=state.final_decision,
            action_taken="logged_and_notified"
        )

        # Build compliance result
        compliance = ComplianceActionResult(
            action_taken=action_result.get("action_taken", "logged_and_notified"),
            notification_sent=notification_result.get("notification_sent", True),
            case_id=state.case_id,
            summary=action_result.get("action_description", "")
        )

        execution_time = time.time() - start_time

        logger.info(f"✓ Compliance & Action Agent completed ({execution_time:.2f}s)")
        return {
            "compliance_action": compliance,
            "nodes_executed": state.nodes_executed + [node_name],
            "node_execution_times": {**state.node_execution_times, node_name: execution_time}
        }

    except Exception as e:
        logger.error(f"✗ Compliance & Action Agent failed: {str(e)}")
        return {
            "compliance_action_error": str(e),
            "has_errors": True,
            "error_log": state.error_log + [{
                "timestamp": datetime.utcnow().isoformat(),
                "node": node_name,
                "error": str(e)
            }]
        }


async def finalize_node(state: LoanApplicationState) -> Dict[str, Any]:
    """Finalize the workflow

    Args:
        state: Current application state

    Returns:
        Dictionary with updated state fields
    """
    final_status = "completed" if not state.has_errors else "failed"
    logger.info(f"Workflow completed - Status: {final_status}, Case: {state.case_id}")
    return {
        "status": final_status,
        "completed_at": datetime.utcnow()
    }
