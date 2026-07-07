"""Main Orchestration Engine for Loan Approval System"""

import logging
from typing import Dict, Any
from src.orchestration.state import LoanApplicationState
from src.orchestration.graph_builder import build_loan_approval_graph
from src.models.loan_application import (
    LoanApplicationRequest,
    DecisionResult,
    DecisionEnum
)

logger = logging.getLogger(__name__)


class LoanOrchestratorEngine:
    """Main orchestration engine that coordinates all agents"""

    def __init__(
        self,
        applicant_server,
        risk_server,
        decision_server,
        notification_server,
        application_service=None
    ):
        """Initialize orchestrator with MCP servers

        Args:
            applicant_server: ApplicantProfileMCPServer instance
            risk_server: FinancialRiskMCPServer instance
            decision_server: DecisionSynthesisMCPServer instance
            notification_server: NotificationSystemMCPServer instance
            application_service: LoanApplicationService instance (optional)
        """
        self.applicant_server = applicant_server
        self.risk_server = risk_server
        self.decision_server = decision_server
        self.notification_server = notification_server
        self.application_service = application_service

        # Build the orchestration graph
        self.graph = build_loan_approval_graph(
            applicant_server,
            risk_server,
            decision_server,
            notification_server
        )

        logger.info("Loan Orchestrator Engine initialized")

    async def process_loan_application(
        self,
        application_request: LoanApplicationRequest
    ) -> DecisionResult:
        """Process loan application through entire workflow

        Args:
            application_request: Loan application request with all applicant data

        Returns:
            DecisionResult with final decision and detailed analysis
        """
        logger.info(f"Processing loan application for {application_request.applicant_profile.applicant_id}")

        try:
            # Initialize state
            initial_state = LoanApplicationState(
                application_data=application_request
            )

            # Execute orchestration graph
            final_state = await self._execute_graph(initial_state)

            # Save application to database after processing (now we have loan_id)
            if self.application_service and final_state.loan_id:
                saved = await self.application_service.save_application(
                    final_state.loan_id,
                    application_request
                )
                if saved:
                    logger.info(f"Application saved to database: loan_id={final_state.loan_id}")
                else:
                    logger.warning(f"Failed to save application to database: loan_id={final_state.loan_id}")

            # Build decision result
            decision_result = DecisionResult(
                case_id=final_state.case_id,
                applicant_id=application_request.applicant_profile.applicant_id,
                decision=DecisionEnum(final_state.final_decision),
                risk_score=final_state.risk_score,
                confidence_level=final_state.confidence_level,
                applicant_analysis=final_state.applicant_analysis,
                risk_analysis=final_state.risk_analysis,
                decision_synthesis=final_state.decision_synthesis,
                compliance_action=final_state.compliance_action,
                explanation=final_state.final_explanation
            )

            logger.info(
                f"✓ Application processed successfully: "
                f"case_id={decision_result.case_id}, "
                f"decision={decision_result.decision}"
            )

            return decision_result

        except Exception as e:
            logger.error(f"✗ Error processing application: {str(e)}")
            raise

    async def _execute_graph(self, initial_state: LoanApplicationState) -> LoanApplicationState:
        """Execute the LangGraph workflow

        Args:
            initial_state: Initial application state

        Returns:
            Final state after workflow execution
        """
        logger.info("Executing orchestration graph")

        try:
            # Convert state to dict for graph execution
            state_dict = {
                "application_data": initial_state.application_data,
                "case_id": initial_state.case_id,
                "loan_id": initial_state.loan_id,
                "started_at": initial_state.started_at,
                "applicant_analysis": initial_state.applicant_analysis,
                "applicant_analysis_error": initial_state.applicant_analysis_error,
                "risk_analysis": initial_state.risk_analysis,
                "risk_analysis_error": initial_state.risk_analysis_error,
                "decision_synthesis": initial_state.decision_synthesis,
                "decision_synthesis_error": initial_state.decision_synthesis_error,
                "compliance_action": initial_state.compliance_action,
                "compliance_action_error": initial_state.compliance_action_error,
                "final_decision": initial_state.final_decision,
                "final_explanation": initial_state.final_explanation,
                "risk_score": initial_state.risk_score,
                "confidence_level": initial_state.confidence_level,
                "has_errors": initial_state.has_errors,
                "error_log": initial_state.error_log,
                "status": initial_state.status,
                "completed_at": initial_state.completed_at,
                "nodes_executed": initial_state.nodes_executed,
                "node_execution_times": initial_state.node_execution_times
            }

            # Execute graph (invoke returns dict)
            final_state_dict = await self.graph.ainvoke(state_dict)

            # Convert dict back to LoanApplicationState
            final_state = LoanApplicationState(**final_state_dict)
            return final_state

        except Exception as e:
            logger.error(f"Graph execution error: {str(e)}")
            raise

    def get_graph_info(self) -> Dict[str, Any]:
        """Get information about the orchestration graph

        Returns:
            Dictionary with graph structure information
        """
        return {
            "name": "Loan Approval Orchestration Graph",
            "nodes": [
                "validate_input",
                "applicant_profile",
                "financial_risk",
                "decision_synthesis",
                "compliance_action",
                "finalize"
            ],
            "workflow": "Sequential workflow: Input Validation → Applicant Profile → Financial Risk → Decision Synthesis → Compliance → Finalization",
            "status": "operational"
        }
