"""Pydantic models for loan application data"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class DecisionEnum(str, Enum):
    """Loan decision classification"""
    APPROVED = "Approved"
    REJECTED = "Rejected"
    REVIEW = "Requires Manual Review"


class EmploymentTypeEnum(str, Enum):
    """Employment type options"""
    SALARIED = "Salaried"
    SELF_EMPLOYED = "Self-Employed"
    BUSINESS_OWNER = "Business Owner"
    FREELANCER = "Freelancer"
    RETIRED = "Retired"
    UNEMPLOYED = "Unemployed"


class ApplicantProfile(BaseModel):
    """Applicant personal and employment information"""
    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=80, description="Applicant age in years")
    employment_type: EmploymentTypeEnum = Field(..., description="Type of employment")
    years_employed: float = Field(..., ge=0, description="Years in current employment")
    income: float = Field(..., gt=0, description="Annual income in currency units")
    location: str = Field(..., description="Applicant location")


class CreditInfo(BaseModel):
    """Credit history and score information"""
    credit_score: int = Field(..., ge=300, le=850, description="Credit score (300-850)")
    years_credit_history: float = Field(..., ge=0, description="Years of credit history")


class LoanDetails(BaseModel):
    """Loan request specifications"""
    loan_amount: float = Field(..., gt=0, description="Requested loan amount in currency units")
    tenure_months: int = Field(..., ge=12, le=360, description="Loan tenure in months")
    purpose: str = Field(..., description="Loan purpose (e.g., Home, Vehicle, Business)")


class ApplicantFinancials(BaseModel):
    """Financial obligations of applicant"""
    existing_liabilities: float = Field(default=0.0, ge=0, description="Existing debt/liabilities")
    monthly_expenses: Optional[float] = Field(default=None, description="Monthly expenses")


class LoanApplicationRequest(BaseModel):
    """Complete loan application request"""
    applicant_profile: ApplicantProfile
    credit_info: CreditInfo
    loan_details: LoanDetails
    applicant_financials: ApplicantFinancials
    application_timestamp: datetime = Field(default_factory=datetime.utcnow)


class ApplicantAnalysisResult(BaseModel):
    """Output from Applicant Profile Agent"""
    applicant_id: str
    income_stability_score: float = Field(..., ge=0.0, le=100.0, description="Income stability 0-100")
    employment_risk: float = Field(..., ge=0.0, le=100.0, description="Employment risk 0-100")
    credit_history_summary: str = Field(..., description="Summary of credit history")
    application_completeness_flags: Dict[str, Any] = Field(default_factory=dict)
    reasoning: str


class RiskAnalysisResult(BaseModel):
    """Output from Financial Risk Analysis Agent"""
    dti_ratio: float = Field(..., description="Debt-to-Income ratio")
    dti_risk_level: str = Field(..., description="DTI Risk level: Low/Medium/High")
    credit_risk_level: str = Field(..., description="Credit Risk level: Low/Medium/High")
    loan_amount_risk: str = Field(..., description="Loan amount risk: Low/Medium/High")
    anomaly_detected: bool = Field(default=False, description="Whether anomaly detected")
    anomaly_description: Optional[str] = None
    risk_factors: Dict[str, Any] = Field(default_factory=dict)
    reasoning: str


class DecisionSynthesisResult(BaseModel):
    """Output from Decision Synthesis Agent"""
    decision: DecisionEnum = Field(..., description="Final decision")
    risk_score: float = Field(..., ge=0.0, le=100.0, description="Overall risk score 0-100")
    confidence_level: float = Field(..., ge=0.0, le=1.0, description="Confidence in decision 0-1")
    key_decision_factors: Dict[str, str] = Field(default_factory=dict)
    explanation: str


class ComplianceActionResult(BaseModel):
    """Output from Compliance & Action Orchestrator Agent"""
    action_taken: str
    notification_sent: bool
    case_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    summary: str


class DecisionResult(BaseModel):
    """Final decision result to return to user"""
    case_id: str = Field(..., description="Unique case identifier")
    applicant_id: str = Field(..., description="Applicant ID")
    decision: DecisionEnum = Field(..., description="Final decision")
    risk_score: float = Field(..., ge=0.0, le=100.0)
    confidence_level: float = Field(..., ge=0.0, le=1.0)

    # Detailed results from each agent
    applicant_analysis: Optional[ApplicantAnalysisResult] = None
    risk_analysis: Optional[RiskAnalysisResult] = None
    decision_synthesis: Optional[DecisionSynthesisResult] = None
    compliance_action: Optional[ComplianceActionResult] = None

    # Explanation
    explanation: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentResponse(BaseModel):
    """Standardized response format from agents"""
    agent_name: str
    status: str = Field(..., description="success/error")
    data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    reasoning: Optional[str] = None
