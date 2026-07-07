"""LangGraph Graph Builder for loan approval workflow"""

import logging
from typing import Any, Dict
from langgraph.graph import StateGraph, END
from src.orchestration.state import LoanApplicationState
from src.orchestration.nodes import (
    validate_input_node,
    applicant_profile_node,
    financial_risk_node,
    decision_synthesis_node,
    compliance_action_node,
    finalize_node
)

logger = logging.getLogger(__name__)


def build_loan_approval_graph(
    applicant_server: Any,
    risk_server: Any,
    decision_server: Any,
    notification_server: Any
) -> StateGraph:
    """Build LangGraph workflow for loan approval

    Args:
        applicant_server: ApplicantProfileMCPServer instance
        risk_server: FinancialRiskMCPServer instance
        decision_server: DecisionSynthesisMCPServer instance
        notification_server: NotificationSystemMCPServer instance

    Returns:
        Compiled LangGraph StateGraph
    """
    logger.info("Building loan approval orchestration graph")

    # Create graph
    graph = StateGraph(LoanApplicationState)

    # Create wrapper functions to pass MCP servers
    async def applicant_profile_wrapper(state: LoanApplicationState) -> Dict[str, Any]:
        return await applicant_profile_node(state, applicant_server)

    async def financial_risk_wrapper(state: LoanApplicationState) -> Dict[str, Any]:
        return await financial_risk_node(state, risk_server)

    async def decision_synthesis_wrapper(state: LoanApplicationState) -> Dict[str, Any]:
        return await decision_synthesis_node(state, decision_server)

    async def compliance_action_wrapper(state: LoanApplicationState) -> Dict[str, Any]:
        return await compliance_action_node(state, notification_server)

    # Add nodes
    graph.add_node("validate_input", validate_input_node)
    graph.add_node("applicant_profile", applicant_profile_wrapper)
    graph.add_node("financial_risk", financial_risk_wrapper)
    graph.add_node("decision_node", decision_synthesis_wrapper)
    graph.add_node("compliance_node", compliance_action_wrapper)
    graph.add_node("finalize", finalize_node)

    # Add edges (sequential workflow)
    graph.add_edge("validate_input", "applicant_profile")
    graph.add_edge("applicant_profile", "financial_risk")
    graph.add_edge("financial_risk", "decision_node")
    graph.add_edge("decision_node", "compliance_node")
    graph.add_edge("compliance_node", "finalize")
    graph.add_edge("finalize", END)

    # Set entry point
    graph.set_entry_point("validate_input")

    logger.info("Graph built successfully with 6 nodes")
    return graph.compile()
