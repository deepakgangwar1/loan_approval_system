"""Applicant Profile MCP Server - Handles applicant data and analysis"""

import logging
import mysql.connector
from mysql.connector import Error as MySQLError
from typing import Dict, Any, Optional
from datetime import datetime
from src.mcp_servers.base_server import BaseMCPServer

logger = logging.getLogger(__name__)


class ApplicantProfileMCPServer(BaseMCPServer):
    """MCP Server for Applicant Profile data and analysis"""

    def __init__(self, mysql_config: Dict[str, Any]):
        """Initialize Applicant Profile MCP Server

        Args:
            mysql_config: MySQL connection configuration
        """
        super().__init__(
            name="ApplicantDB",
            description="Provides applicant profile data, employment analysis, and income stability scoring"
        )
        self.mysql_config = mysql_config
        self.connection = None

    async def connect_to_database(self) -> bool:
        """Establish MySQL connection

        Returns:
            bool: True if connection successful
        """
        try:
            self.connection = mysql.connector.connect(**self.mysql_config)
            logger.info(f"{self.name}: Connected to MySQL database")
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

    async def _fetch_applicant_from_db(self, applicant_id: str) -> Optional[Dict[str, Any]]:
        """Fetch applicant profile from database

        Args:
            applicant_id: Applicant ID

        Returns:
            Dictionary with applicant data or None if not found
        """
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM applicant_profiles WHERE applicant_id = %s",
                (applicant_id,)
            )
            result = cursor.fetchone()
            cursor.close()
            return result
        except MySQLError as e:
            logger.error(f"Error fetching applicant: {str(e)}")
            return None

    async def fetch_applicant_profile(self, applicant_id: str) -> Dict[str, Any]:
        """Retrieve applicant profile information

        Args:
            applicant_id: Applicant ID

        Returns:
            Dictionary with applicant profile data
        """
        applicant = await self._fetch_applicant_from_db(applicant_id)
        if not applicant:
            return {
                "status": "error",
                "message": f"Applicant {applicant_id} not found",
                "applicant_id": applicant_id
            }

        return {
            "status": "success",
            "applicant_id": applicant_id,
            "age": applicant["age"],
            "employment_type": applicant["employment_type"],
            "years_employed": applicant["years_employed"],
            "income": applicant["income"],
            "location": applicant["location"],
            "credit_score": applicant["credit_score"],
            "years_credit_history": applicant["years_credit_history"],
            "existing_liabilities": applicant["existing_liabilities"],
            "monthly_expenses": applicant.get("monthly_expenses")
        }

    async def get_employment_history(self, applicant_id: str) -> Dict[str, Any]:
        """Analyze employment stability from applicant data

        Args:
            applicant_id: Applicant ID

        Returns:
            Employment analysis results
        """
        applicant = await self._fetch_applicant_from_db(applicant_id)
        if not applicant:
            return {"status": "error", "message": f"Applicant {applicant_id} not found"}

        years_employed = applicant["years_employed"]
        employment_type = applicant["employment_type"]

        # Calculate employment stability factors
        if years_employed >= 5:
            stability_score = 90
            stability_assessment = "Very Stable"
        elif years_employed >= 2:
            stability_score = 70
            stability_assessment = "Stable"
        elif years_employed >= 1:
            stability_score = 50
            stability_assessment = "Moderately Stable"
        else:
            stability_score = 30
            stability_assessment = "Unstable"

        # Adjust based on employment type
        employment_type_risk = {
            "Salaried": 0,
            "Self-Employed": 15,
            "Business Owner": 20,
            "Freelancer": 25,
            "Retired": 0,
            "Unemployed": 100
        }
        risk_adjustment = employment_type_risk.get(employment_type, 10)

        return {
            "status": "success",
            "applicant_id": applicant_id,
            "employment_type": employment_type,
            "years_employed": years_employed,
            "stability_score": stability_score,
            "stability_assessment": stability_assessment,
            "employment_risk_adjustment": risk_adjustment
        }

    async def calculate_income_stability_score(self, applicant_id: str) -> Dict[str, Any]:
        """Calculate income stability score based on employment and income

        Args:
            applicant_id: Applicant ID

        Returns:
            Income stability score (0-100)
        """
        applicant = await self._fetch_applicant_from_db(applicant_id)
        if not applicant:
            return {"status": "error", "message": f"Applicant {applicant_id} not found"}

        years_employed = applicant["years_employed"]
        employment_type = applicant["employment_type"]

        # Base score from employment tenure
        if years_employed >= 10:
            base_score = 95
        elif years_employed >= 5:
            base_score = 85
        elif years_employed >= 2:
            base_score = 70
        elif years_employed >= 1:
            base_score = 55
        else:
            base_score = 30

        # Adjust based on employment type
        type_adjustment = {
            "Salaried": 5,
            "Self-Employed": -15,
            "Business Owner": -20,
            "Freelancer": -25,
            "Retired": 0,
            "Unemployed": -70
        }
        adjustment = type_adjustment.get(employment_type, 0)

        income_stability_score = max(0, min(100, base_score + adjustment))

        return {
            "status": "success",
            "applicant_id": applicant_id,
            "income_stability_score": income_stability_score,
            "calculation_details": {
                "base_score": base_score,
                "employment_type_adjustment": adjustment,
                "employment_type": employment_type,
                "years_employed": years_employed
            }
        }

    async def get_application_completeness(self, applicant_id: str) -> Dict[str, Any]:
        """Check for data quality and completeness flags

        Args:
            applicant_id: Applicant ID

        Returns:
            Dictionary with completeness flags
        """
        applicant = await self._fetch_applicant_from_db(applicant_id)
        if not applicant:
            return {"status": "error", "message": f"Applicant {applicant_id} not found"}

        flags = {}

        # Check for missing data
        flags["has_monthly_expenses"] = applicant.get("monthly_expenses") is not None
        flags["has_existing_liabilities"] = applicant.get("existing_liabilities", 0) > 0

        # Check for data quality
        flags["valid_credit_score"] = 300 <= applicant["credit_score"] <= 850
        flags["positive_income"] = applicant["income"] > 0
        flags["valid_employment_type"] = applicant["employment_type"] in [
            "Salaried", "Self-Employed", "Business Owner", "Freelancer", "Retired", "Unemployed"
        ]

        # Overall completeness
        required_fields = [
            applicant.get("age") is not None,
            applicant.get("employment_type") is not None,
            applicant.get("income") is not None,
            applicant.get("credit_score") is not None
        ]
        completeness_percentage = (sum(required_fields) / len(required_fields)) * 100

        return {
            "status": "success",
            "applicant_id": applicant_id,
            "completeness_flags": flags,
            "completeness_percentage": completeness_percentage,
            "is_complete": completeness_percentage == 100
        }

    async def initialize_tools(self):
        """Initialize and register all tools for this MCP server"""
        self.register_tool(
            "fetch_applicant_profile",
            "Retrieve complete applicant profile information from database",
            self.fetch_applicant_profile,
            {
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string", "description": "Applicant ID"}
                },
                "required": ["applicant_id"]
            }
        )

        self.register_tool(
            "get_employment_history",
            "Analyze employment stability and tenure",
            self.get_employment_history,
            {
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string", "description": "Applicant ID"}
                },
                "required": ["applicant_id"]
            }
        )

        self.register_tool(
            "calculate_income_stability_score",
            "Calculate income stability score (0-100)",
            self.calculate_income_stability_score,
            {
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string", "description": "Applicant ID"}
                },
                "required": ["applicant_id"]
            }
        )

        self.register_tool(
            "get_application_completeness",
            "Check for data quality and completeness flags",
            self.get_application_completeness,
            {
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string", "description": "Applicant ID"}
                },
                "required": ["applicant_id"]
            }
        )
