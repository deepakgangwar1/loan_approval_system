"""Decision Synthesis MCP Server - Rules-based loan decision making"""

import logging
from typing import Dict, Any, Tuple
from src.mcp_servers.base_server import BaseMCPServer

logger = logging.getLogger(__name__)


class DecisionSynthesisMCPServer(BaseMCPServer):
    """MCP Server for Decision Synthesis using predefined rules"""

    def __init__(self):
        """Initialize Decision Synthesis MCP Server"""
        super().__init__(
            name="DecisionSynthesis",
            description="Synthesizes loan decision based on agent inputs and predefined rules"
        )

    async def connect_to_database(self) -> bool:
        """No database connection needed for rules engine

        Returns:
            bool: Always True
        """
        logger.info(f"{self.name}: Rules-based decision engine initialized")
        return True

    async def _calculate_risk_score(self, factors: Dict[str, float]) -> float:
        """Calculate aggregate risk score from multiple factors

        Args:
            factors: Dictionary with risk factors and weights

        Returns:
            Overall risk score (0-100)
        """
        weighted_score = 0.0
        total_weight = 0.0

        for factor, value in factors.items():
            if isinstance(value, dict) and "score" in value and "weight" in value:
                weighted_score += value["score"] * value["weight"]
                total_weight += value["weight"]
            elif isinstance(value, (int, float)):
                weighted_score += value
                total_weight += 1

        if total_weight == 0:
            return 50.0

        return min(100, max(0, weighted_score / total_weight))

    async def _apply_decision_rules(
        self,
        credit_score: int,
        dti_ratio: float,
        loan_to_income_ratio: float,
        income_stability_score: float,
        employment_risk: float,
        anomalies: list
    ) -> Tuple[str, float, list]:
        """Apply predefined rules to make decision

        Args:
            credit_score: Applicant credit score
            dti_ratio: Debt-to-income ratio
            loan_to_income_ratio: Loan to income ratio
            income_stability_score: Income stability (0-100)
            employment_risk: Employment risk (0-100)
            anomalies: List of detected anomalies

        Returns:
            Tuple of (decision, confidence, triggered_rules)
        """
        triggered_rules = []
        risk_indicators = 0

        # Rule 1: Automatic rejection if critical anomaly
        if anomalies and any(a.get("severity") == "critical" for a in anomalies):
            triggered_rules.append({
                "rule": "critical_anomaly_rejection",
                "condition": "Critical anomaly detected",
                "action": "Reject"
            })
            return "Rejected", 1.0, triggered_rules

        # Rule 2: Poor credit score check
        if credit_score < 580:
            triggered_rules.append({
                "rule": "poor_credit_rejection",
                "condition": f"Credit score {credit_score} < 580",
                "action": "Reject"
            })
            return "Rejected", 0.95, triggered_rules

        # Rule 3: Excessive DTI ratio check
        if dti_ratio > 0.55:
            triggered_rules.append({
                "rule": "excessive_dti_rejection",
                "condition": f"DTI ratio {dti_ratio:.2f} > 0.55",
                "action": "Reject"
            })
            return "Rejected", 0.90, triggered_rules

        # Rule 4: High loan-to-income with poor credit
        if loan_to_income_ratio > 4.5 and credit_score < 650:
            triggered_rules.append({
                "rule": "high_loan_poor_credit_rejection",
                "condition": f"Loan-to-income {loan_to_income_ratio:.1f} > 4.5 AND credit {credit_score} < 650",
                "action": "Reject"
            })
            return "Rejected", 0.85, triggered_rules

        # Rule 5: Manual review conditions
        review_reasons = []

        if credit_score < 650:
            triggered_rules.append({
                "rule": "fair_credit_review",
                "condition": f"Credit score {credit_score} is fair (580-649)",
                "action": "Manual Review Flag"
            })
            review_reasons.append("Fair credit score")
            risk_indicators += 1

        if 0.43 < dti_ratio <= 0.55:
            triggered_rules.append({
                "rule": "moderate_dti_review",
                "condition": f"DTI ratio {dti_ratio:.2f} in moderate range",
                "action": "Manual Review Flag"
            })
            review_reasons.append("Moderate DTI ratio")
            risk_indicators += 1

        if loan_to_income_ratio > 3.5:
            triggered_rules.append({
                "rule": "high_loan_review",
                "condition": f"Loan-to-income ratio {loan_to_income_ratio:.1f} is high",
                "action": "Manual Review Flag"
            })
            review_reasons.append("High loan amount")
            risk_indicators += 1

        if income_stability_score < 50:
            triggered_rules.append({
                "rule": "unstable_income_review",
                "condition": f"Income stability score {income_stability_score:.0f} < 50",
                "action": "Manual Review Flag"
            })
            review_reasons.append("Income stability concerns")
            risk_indicators += 1

        if employment_risk > 60:
            triggered_rules.append({
                "rule": "employment_risk_review",
                "condition": f"Employment risk {employment_risk:.0f} > 60",
                "action": "Manual Review Flag"
            })
            review_reasons.append("Employment risk concerns")
            risk_indicators += 1

        if anomalies and any(a.get("severity") in ["high", "critical"] for a in anomalies):
            triggered_rules.append({
                "rule": "anomaly_review",
                "condition": f"Anomalies detected: {[a.get('type') for a in anomalies]}",
                "action": "Manual Review Flag"
            })
            review_reasons.append("Data anomalies detected")
            risk_indicators += 1

        # Rule 6: Approve if no major red flags
        if risk_indicators >= 2:
            confidence = 1.0 - (risk_indicators * 0.15)
            triggered_rules.append({
                "rule": "manual_review_decision",
                "condition": f"{risk_indicators} risk indicators present",
                "action": "Manual Review",
                "reasons": review_reasons
            })
            return "Requires Manual Review", max(0.6, confidence), triggered_rules

        # Rule 7: Approval conditions
        if credit_score >= 700 and dti_ratio <= 0.35 and loan_to_income_ratio <= 3.0:
            triggered_rules.append({
                "rule": "strong_approval",
                "condition": "Strong credit, low DTI, reasonable loan amount",
                "action": "Approve"
            })
            confidence = 0.95
        elif credit_score >= 650 and dti_ratio <= 0.43 and loan_to_income_ratio <= 3.5:
            triggered_rules.append({
                "rule": "standard_approval",
                "condition": "Acceptable credit, acceptable DTI, acceptable loan amount",
                "action": "Approve"
            })
            confidence = 0.80
        else:
            triggered_rules.append({
                "rule": "conditional_approval",
                "condition": "Metrics within acceptable ranges",
                "action": "Approve"
            })
            confidence = 0.70

        return "Approved", confidence, triggered_rules

    async def synthesize_decision(
        self,
        credit_score: int,
        dti_ratio: float,
        loan_to_income_ratio: float,
        income_stability_score: float,
        employment_risk: float,
        anomalies: list = None
    ) -> Dict[str, Any]:
        """Synthesize final loan decision based on all inputs

        Args:
            credit_score: Applicant credit score
            dti_ratio: Debt-to-income ratio
            loan_to_income_ratio: Loan to income ratio
            income_stability_score: Income stability (0-100)
            employment_risk: Employment risk (0-100)
            anomalies: List of detected anomalies

        Returns:
            Dictionary with synthesized decision
        """
        if anomalies is None:
            anomalies = []

        decision, confidence, triggered_rules = await self._apply_decision_rules(
            credit_score,
            dti_ratio,
            loan_to_income_ratio,
            income_stability_score,
            employment_risk,
            anomalies
        )

        return {
            "status": "success",
            "decision": decision,
            "confidence_level": round(confidence, 2),
            "triggered_rules": triggered_rules
        }

    async def calculate_risk_score(
        self,
        credit_score: int,
        dti_ratio: float,
        loan_to_income_ratio: float,
        income_stability_score: float,
        employment_risk: float
    ) -> Dict[str, Any]:
        """Calculate overall risk score (0-100)

        Args:
            credit_score: Credit score
            dti_ratio: Debt-to-income ratio
            loan_to_income_ratio: Loan to income ratio
            income_stability_score: Income stability (0-100)
            employment_risk: Employment risk (0-100)

        Returns:
            Dictionary with risk score
        """
        # Normalize scores to 0-100 range
        credit_risk = 100 - ((credit_score - 300) / (850 - 300)) * 100
        dti_risk = min(100, (dti_ratio / 0.50) * 100)
        loan_risk = min(100, (loan_to_income_ratio / 4.0) * 100)
        income_risk = 100 - income_stability_score
        employment_factor = employment_risk

        # Weighted calculation
        risk_score = (
            credit_risk * 0.30 +
            dti_risk * 0.30 +
            loan_risk * 0.20 +
            income_risk * 0.15 +
            employment_factor * 0.05
        )

        risk_score = max(0, min(100, risk_score))

        return {
            "status": "success",
            "risk_score": round(risk_score, 2),
            "component_scores": {
                "credit_risk": round(credit_risk, 2),
                "dti_risk": round(dti_risk, 2),
                "loan_amount_risk": round(loan_risk, 2),
                "income_stability_risk": round(income_risk, 2),
                "employment_risk": round(employment_factor, 2)
            },
            "risk_interpretation": self._interpret_risk_score(risk_score)
        }

    def _interpret_risk_score(self, score: float) -> str:
        """Interpret risk score

        Args:
            score: Risk score (0-100)

        Returns:
            Risk interpretation string
        """
        if score < 25:
            return "Very Low Risk"
        elif score < 40:
            return "Low Risk"
        elif score < 55:
            return "Moderate Risk"
        elif score < 70:
            return "High Risk"
        else:
            return "Very High Risk"

    async def generate_explanation(
        self,
        decision: str,
        risk_score: float,
        credit_score: int,
        dti_ratio: float,
        triggered_rules: list
    ) -> Dict[str, Any]:
        """Generate human-readable explanation of decision

        Args:
            decision: Decision (Approved/Rejected/Review)
            risk_score: Overall risk score
            credit_score: Credit score
            dti_ratio: DTI ratio
            triggered_rules: List of rules that triggered

        Returns:
            Dictionary with explanation
        """
        explanation_parts = []

        explanation_parts.append(f"Loan Application Decision: {decision}")
        explanation_parts.append(f"Risk Assessment: {self._interpret_risk_score(risk_score)} (Score: {risk_score:.1f}/100)")
        explanation_parts.append("")

        explanation_parts.append("Key Factors:")
        explanation_parts.append(f"  • Credit Score: {credit_score} - {'Strong' if credit_score >= 700 else 'Fair' if credit_score >= 650 else 'Poor'}")
        explanation_parts.append(f"  • Debt-to-Income Ratio: {dti_ratio:.1%} - {'Healthy' if dti_ratio <= 0.43 else 'Concerning'}")

        if triggered_rules:
            explanation_parts.append("")
            explanation_parts.append("Decision Factors:")
            for rule in triggered_rules[-3:]:  # Show last 3 triggered rules
                explanation_parts.append(f"  • {rule.get('rule')}: {rule.get('condition')}")

        explanation = "\n".join(explanation_parts)

        return {
            "status": "success",
            "explanation": explanation,
            "summary": explanation_parts[0:2]
        }

    async def determine_confidence(
        self,
        decision: str,
        risk_factors_count: int,
        anomalies_count: int
    ) -> Dict[str, Any]:
        """Determine confidence level in decision

        Args:
            decision: Decision type
            risk_factors_count: Number of risk factors identified
            anomalies_count: Number of anomalies detected

        Returns:
            Dictionary with confidence level
        """
        # Base confidence by decision type
        base_confidence = {
            "Approved": 0.85,
            "Rejected": 0.90,
            "Requires Manual Review": 0.70
        }

        confidence = base_confidence.get(decision, 0.75)

        # Adjust for risk factors
        confidence -= (risk_factors_count * 0.05)

        # Adjust for anomalies
        confidence -= (anomalies_count * 0.03)

        confidence = max(0.5, min(1.0, confidence))

        return {
            "status": "success",
            "confidence_level": round(confidence, 2),
            "confidence_interpretation": "High" if confidence >= 0.8 else "Medium" if confidence >= 0.6 else "Low",
            "factors_affecting_confidence": {
                "decision_type": decision,
                "risk_factors": risk_factors_count,
                "anomalies": anomalies_count
            }
        }

    async def initialize_tools(self):
        """Initialize and register all tools for this MCP server"""
        self.register_tool(
            "synthesize_decision",
            "Synthesize final loan decision based on all inputs",
            self.synthesize_decision,
            {
                "type": "object",
                "properties": {
                    "credit_score": {"type": "integer"},
                    "dti_ratio": {"type": "number"},
                    "loan_to_income_ratio": {"type": "number"},
                    "income_stability_score": {"type": "number"},
                    "employment_risk": {"type": "number"},
                    "anomalies": {"type": "array", "default": []}
                },
                "required": ["credit_score", "dti_ratio", "loan_to_income_ratio", "income_stability_score", "employment_risk"]
            }
        )

        self.register_tool(
            "calculate_risk_score",
            "Calculate overall risk score (0-100)",
            self.calculate_risk_score,
            {
                "type": "object",
                "properties": {
                    "credit_score": {"type": "integer"},
                    "dti_ratio": {"type": "number"},
                    "loan_to_income_ratio": {"type": "number"},
                    "income_stability_score": {"type": "number"},
                    "employment_risk": {"type": "number"}
                },
                "required": ["credit_score", "dti_ratio", "loan_to_income_ratio", "income_stability_score", "employment_risk"]
            }
        )

        self.register_tool(
            "generate_explanation",
            "Generate human-readable explanation of decision",
            self.generate_explanation,
            {
                "type": "object",
                "properties": {
                    "decision": {"type": "string"},
                    "risk_score": {"type": "number"},
                    "credit_score": {"type": "integer"},
                    "dti_ratio": {"type": "number"},
                    "triggered_rules": {"type": "array"}
                },
                "required": ["decision", "risk_score", "credit_score", "dti_ratio", "triggered_rules"]
            }
        )

        self.register_tool(
            "determine_confidence",
            "Determine confidence level in decision",
            self.determine_confidence,
            {
                "type": "object",
                "properties": {
                    "decision": {"type": "string"},
                    "risk_factors_count": {"type": "integer"},
                    "anomalies_count": {"type": "integer"}
                },
                "required": ["decision", "risk_factors_count", "anomalies_count"]
            }
        )
