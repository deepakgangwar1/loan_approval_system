"""Financial Risk Analysis MCP Server - Handles risk evaluation and scoring"""

import logging
import mysql.connector
from mysql.connector import Error as MySQLError
from typing import Dict, Any, Optional, Tuple
from src.mcp_servers.base_server import BaseMCPServer

logger = logging.getLogger(__name__)


class FinancialRiskMCPServer(BaseMCPServer):
    """MCP Server for Financial Risk Analysis"""

    def __init__(self, mysql_config: Dict[str, Any]):
        """Initialize Financial Risk MCP Server

        Args:
            mysql_config: MySQL connection configuration
        """
        super().__init__(
            name="RiskRulesDB",
            description="Evaluates financial risk using predefined thresholds and rules"
        )
        self.mysql_config = mysql_config
        self.connection = None
        self.risk_thresholds = {}

    async def connect_to_database(self) -> bool:
        """Establish MySQL connection

        Returns:
            bool: True if connection successful
        """
        try:
            self.connection = mysql.connector.connect(**self.mysql_config)
            logger.info(f"{self.name}: Connected to MySQL database")
            await self._load_risk_thresholds()
            return True
        except MySQLError as e:
            logger.error(f"{self.name}: Database connection failed - {str(e)}")
            return False

    async def disconnect_from_database(self) -> bool:
        """Close MySQL connection

        Returns:
            bool: True if disconnection successful
        """
        try:
            if self.connection and self.connection.is_connected():
                self.connection.close()
                logger.info(f"{self.name}: Disconnected from MySQL database")
            return True
        except MySQLError as e:
            logger.error(f"{self.name}: Disconnection error - {str(e)}")
            return False

    async def _load_risk_thresholds(self):
        """Load risk thresholds from database into memory"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT rule_name, min_value, max_value, risk_level FROM risk_thresholds WHERE is_active = TRUE"
            )
            thresholds = cursor.fetchall()
            for threshold in thresholds:
                self.risk_thresholds[threshold["rule_name"]] = {
                    "min": threshold["min_value"],
                    "max": threshold["max_value"],
                    "risk_level": threshold["risk_level"]
                }
            cursor.close()
            logger.info(f"{self.name}: Loaded {len(self.risk_thresholds)} risk thresholds")
        except MySQLError as e:
            logger.error(f"Error loading risk thresholds: {str(e)}")

    async def _get_risk_level(self, metric_type: str, value: float) -> Tuple[str, str]:
        """Determine risk level based on metric type and value

        Args:
            metric_type: Type of metric (credit_score, dti_ratio, etc.)
            value: Metric value

        Returns:
            Tuple of (risk_level, rule_name_matched)
        """
        # Credit score thresholds
        if metric_type == "credit_score":
            if value >= 750:
                return "Low", "credit_score_high"
            elif value >= 650:
                return "Medium", "credit_score_medium"
            else:
                return "High", "credit_score_low"

        # DTI ratio thresholds
        elif metric_type == "dti_ratio":
            if value <= 0.30:
                return "Low", "dti_ratio_low"
            elif value <= 0.43:
                return "Medium", "dti_ratio_medium"
            else:
                return "High", "dti_ratio_high"

        # Loan to income ratio
        elif metric_type == "loan_to_income_ratio":
            if value <= 2.5:
                return "Low", "loan_amount_ratio_low"
            elif value <= 4.0:
                return "Medium", "loan_amount_ratio_medium"
            else:
                return "High", "loan_amount_ratio_high"

        return "Medium", "unknown"

    async def calculate_dti_ratio(
        self,
        monthly_income: float,
        monthly_debt: float
    ) -> Dict[str, Any]:
        """Calculate Debt-to-Income ratio

        Args:
            monthly_income: Monthly income
            monthly_debt: Monthly debt obligations

        Returns:
            Dictionary with DTI calculation results
        """
        if monthly_income <= 0:
            return {
                "status": "error",
                "message": "Monthly income must be positive"
            }

        dti_ratio = monthly_debt / monthly_income
        risk_level, rule_matched = await self._get_risk_level("dti_ratio", dti_ratio)

        return {
            "status": "success",
            "dti_ratio": round(dti_ratio, 4),
            "risk_level": risk_level,
            "rule_matched": rule_matched,
            "monthly_income": monthly_income,
            "monthly_debt": monthly_debt,
            "interpretation": f"DTI of {dti_ratio:.1%} is considered {risk_level.lower()} risk"
        }

    async def evaluate_credit_risk(self, credit_score: int) -> Dict[str, Any]:
        """Evaluate credit risk based on credit score

        Args:
            credit_score: Credit score (300-850)

        Returns:
            Dictionary with credit risk assessment
        """
        if not (300 <= credit_score <= 850):
            return {
                "status": "error",
                "message": "Credit score must be between 300 and 850"
            }

        risk_level, rule_matched = await self._get_risk_level("credit_score", credit_score)

        # Calculate score-based risk percentage
        if risk_level == "Low":
            risk_percentage = (850 - credit_score) / (850 - 750) * 10
        elif risk_level == "Medium":
            risk_percentage = (850 - credit_score) / (750 - 650) * 50 - 40
        else:
            risk_percentage = (850 - credit_score) / (850 - 300) * 100

        return {
            "status": "success",
            "credit_score": credit_score,
            "risk_level": risk_level,
            "rule_matched": rule_matched,
            "credit_risk_percentage": max(0, min(100, risk_percentage)),
            "interpretation": f"Credit score {credit_score} indicates {risk_level.lower()} credit risk"
        }

    async def assess_loan_amount_risk(
        self,
        annual_income: float,
        loan_amount: float
    ) -> Dict[str, Any]:
        """Assess loan amount risk based on income

        Args:
            annual_income: Annual income
            loan_amount: Requested loan amount

        Returns:
            Dictionary with loan amount risk assessment
        """
        if annual_income <= 0:
            return {
                "status": "error",
                "message": "Annual income must be positive"
            }

        if loan_amount <= 0:
            return {
                "status": "error",
                "message": "Loan amount must be positive"
            }

        loan_to_income_ratio = loan_amount / annual_income
        risk_level, rule_matched = await self._get_risk_level("loan_to_income_ratio", loan_to_income_ratio)

        return {
            "status": "success",
            "loan_to_income_ratio": round(loan_to_income_ratio, 2),
            "risk_level": risk_level,
            "rule_matched": rule_matched,
            "annual_income": annual_income,
            "loan_amount": loan_amount,
            "interpretation": f"Loan amount is {loan_to_income_ratio:.1f}x annual income ({risk_level.lower()} risk)"
        }

    async def detect_anomalies(
        self,
        credit_score: int,
        dti_ratio: float,
        loan_to_income_ratio: float,
        income_stability_score: float
    ) -> Dict[str, Any]:
        """Detect anomalies in applicant data

        Args:
            credit_score: Credit score
            dti_ratio: Debt-to-income ratio
            loan_to_income_ratio: Loan to income ratio
            income_stability_score: Income stability (0-100)

        Returns:
            Dictionary with anomaly detection results
        """
        anomalies = []

        # Check for inconsistent combinations
        if credit_score >= 750 and dti_ratio > 0.50:
            anomalies.append({
                "type": "inconsistent_profile",
                "severity": "medium",
                "description": "High credit score but high DTI ratio - unusual combination"
            })

        if income_stability_score < 30 and dti_ratio > 0.43:
            anomalies.append({
                "type": "unstable_income_high_debt",
                "severity": "high",
                "description": "Unstable income with high debt obligations"
            })

        if loan_to_income_ratio > 4.0 and credit_score < 650:
            anomalies.append({
                "type": "aggressive_loan_poor_credit",
                "severity": "high",
                "description": "High loan amount relative to income with poor credit"
            })

        if dti_ratio > 0.70:
            anomalies.append({
                "type": "excessive_dti",
                "severity": "critical",
                "description": "Debt-to-income ratio exceeds 70% - excessive debt burden"
            })

        return {
            "status": "success",
            "anomaly_detected": len(anomalies) > 0,
            "anomaly_count": len(anomalies),
            "anomalies": anomalies,
            "severity_level": max([a["severity"] for a in anomalies], default="none")
        }

    async def get_risk_factors(
        self,
        credit_score: int,
        dti_ratio: float,
        loan_to_income_ratio: float,
        income_stability_score: float,
        employment_risk: float
    ) -> Dict[str, Any]:
        """Generate comprehensive risk factors analysis

        Args:
            credit_score: Credit score
            dti_ratio: Debt-to-income ratio
            loan_to_income_ratio: Loan to income ratio
            income_stability_score: Income stability (0-100)
            employment_risk: Employment risk (0-100)

        Returns:
            Dictionary with comprehensive risk factors
        """
        risk_factors = {}

        # Credit risk factor
        credit_risk_level, _ = await self._get_risk_level("credit_score", credit_score)
        risk_factors["credit"] = {
            "score": credit_score,
            "level": credit_risk_level,
            "weight": 0.25
        }

        # DTI risk factor
        dti_risk_level, _ = await self._get_risk_level("dti_ratio", dti_ratio)
        risk_factors["debt_to_income"] = {
            "ratio": dti_ratio,
            "level": dti_risk_level,
            "weight": 0.30
        }

        # Loan amount risk factor
        loan_risk_level, _ = await self._get_risk_level("loan_to_income_ratio", loan_to_income_ratio)
        risk_factors["loan_amount"] = {
            "ratio": loan_to_income_ratio,
            "level": loan_risk_level,
            "weight": 0.25
        }

        # Income stability factor
        if income_stability_score >= 80:
            income_level = "Low"
        elif income_stability_score >= 50:
            income_level = "Medium"
        else:
            income_level = "High"
        risk_factors["income_stability"] = {
            "score": income_stability_score,
            "level": income_level,
            "weight": 0.15
        }

        # Employment risk factor
        if employment_risk >= 70:
            employment_level = "High"
        elif employment_risk >= 40:
            employment_level = "Medium"
        else:
            employment_level = "Low"
        risk_factors["employment"] = {
            "risk": employment_risk,
            "level": employment_level,
            "weight": 0.05
        }

        return {
            "status": "success",
            "risk_factors": risk_factors,
            "summary": f"Primary risks: {', '.join([k for k, v in risk_factors.items() if v['level'] in ['High', 'Medium']][:3])}"
        }

    async def initialize_tools(self):
        """Initialize and register all tools for this MCP server"""
        self.register_tool(
            "calculate_dti_ratio",
            "Calculate Debt-to-Income ratio and assess risk",
            self.calculate_dti_ratio,
            {
                "type": "object",
                "properties": {
                    "monthly_income": {"type": "number", "description": "Monthly income"},
                    "monthly_debt": {"type": "number", "description": "Monthly debt obligations"}
                },
                "required": ["monthly_income", "monthly_debt"]
            }
        )

        self.register_tool(
            "evaluate_credit_risk",
            "Evaluate credit risk based on credit score",
            self.evaluate_credit_risk,
            {
                "type": "object",
                "properties": {
                    "credit_score": {"type": "integer", "description": "Credit score (300-850)"}
                },
                "required": ["credit_score"]
            }
        )

        self.register_tool(
            "assess_loan_amount_risk",
            "Assess loan amount risk relative to income",
            self.assess_loan_amount_risk,
            {
                "type": "object",
                "properties": {
                    "annual_income": {"type": "number", "description": "Annual income"},
                    "loan_amount": {"type": "number", "description": "Requested loan amount"}
                },
                "required": ["annual_income", "loan_amount"]
            }
        )

        self.register_tool(
            "detect_anomalies",
            "Detect anomalies in applicant financial profile",
            self.detect_anomalies,
            {
                "type": "object",
                "properties": {
                    "credit_score": {"type": "integer"},
                    "dti_ratio": {"type": "number"},
                    "loan_to_income_ratio": {"type": "number"},
                    "income_stability_score": {"type": "number"},
                },
                "required": ["credit_score", "dti_ratio", "loan_to_income_ratio", "income_stability_score"]
            }
        )

        self.register_tool(
            "get_risk_factors",
            "Get comprehensive risk factors analysis",
            self.get_risk_factors,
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
