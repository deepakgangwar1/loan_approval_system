"""LangGraph State Schema for loan approval orchestration"""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from src.models.loan_application import (
    LoanApplicationRequest,
    ApplicantAnalysisResult,
    RiskAnalysisResult,
    DecisionSynthesisResult,
    ComplianceActionResult
)


@dataclass
class LoanApplicationState:
    """Complete state for loan application workflow"""

    # Input data
    application_data: LoanApplicationRequest

    # Processing metadata
    case_id: str = ""
    loan_id: str = ""
    started_at: datetime = field(default_factory=datetime.utcnow)

    # Applicant Profile Agent outputs
    applicant_analysis: Optional[ApplicantAnalysisResult] = None
    applicant_analysis_error: Optional[str] = None

    # Financial Risk Analysis Agent outputs
    risk_analysis: Optional[RiskAnalysisResult] = None
    risk_analysis_error: Optional[str] = None

    # Decision Synthesis Agent outputs
    decision_synthesis: Optional[DecisionSynthesisResult] = None
    decision_synthesis_error: Optional[str] = None

    # Compliance & Action Orchestrator Agent outputs
    compliance_action: Optional[ComplianceActionResult] = None
    compliance_action_error: Optional[str] = None

    # Final decision and explanation
    final_decision: str = ""
    final_explanation: str = ""
    risk_score: float = 0.0
    confidence_level: float = 0.0

    # Error handling
    has_errors: bool = False
    error_log: List[Dict[str, Any]] = field(default_factory=list)

    # Status tracking
    status: str = "pending"  # pending, processing, completed, failed
    completed_at: Optional[datetime] = None

    # Node execution tracking
    nodes_executed: List[str] = field(default_factory=list)
    node_execution_times: Dict[str, float] = field(default_factory=dict)

    def add_node_execution(self, node_name: str, execution_time: float):
        """Track node execution

        Args:
            node_name: Name of executed node
            execution_time: Execution time in seconds
        """
        self.nodes_executed.append(node_name)
        self.node_execution_times[node_name] = execution_time

    def add_error(self, node_name: str, error_message: str):
        """Log an error during processing

        Args:
            node_name: Node where error occurred
            error_message: Error message
        """
        self.has_errors = True
        error_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "node": node_name,
            "error": error_message
        }
        self.error_log.append(error_entry)

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary

        Returns:
            Dictionary representation of state
        """
        return {
            "case_id": self.case_id,
            "loan_id": self.loan_id,
            "status": self.status,
            "applicant_analysis": self.applicant_analysis.dict() if self.applicant_analysis else None,
            "risk_analysis": self.risk_analysis.dict() if self.risk_analysis else None,
            "decision_synthesis": self.decision_synthesis.dict() if self.decision_synthesis else None,
            "compliance_action": self.compliance_action.dict() if self.compliance_action else None,
            "final_decision": self.final_decision,
            "final_explanation": self.final_explanation,
            "risk_score": self.risk_score,
            "confidence_level": self.confidence_level,
            "has_errors": self.has_errors,
            "error_log": self.error_log,
            "nodes_executed": self.nodes_executed,
            "node_execution_times": self.node_execution_times,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }
