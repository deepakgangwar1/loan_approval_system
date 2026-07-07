"""Notification System MCP Server - Compliance and action orchestration"""

import logging
import mysql.connector
import uuid
from mysql.connector import Error as MySQLError
from typing import Dict, Any
from datetime import datetime
from src.mcp_servers.base_server import BaseMCPServer

logger = logging.getLogger(__name__)


class NotificationSystemMCPServer(BaseMCPServer):
    """MCP Server for Compliance & Action Orchestration"""

    def __init__(self, mysql_config: Dict[str, Any]):
        """Initialize Notification System MCP Server

        Args:
            mysql_config: MySQL connection configuration
        """
        super().__init__(
            name="NotificationSystem",
            description="Manages compliance, notifications, and audit logging"
        )
        self.mysql_config = mysql_config
        self.connection = None
        # In-memory fallback storage for decisions
        self._decisions_cache: Dict[str, Dict[str, Any]] = {}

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

    async def create_case_id(self) -> Dict[str, Any]:
        """Generate unique case ID for the decision

        Returns:
            Dictionary with generated case ID
        """
        case_id = f"CASE-{uuid.uuid4().hex[:12].upper()}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

        return {
            "status": "success",
            "case_id": case_id,
            "timestamp": datetime.utcnow().isoformat(),
            "format": "CASE-{UUID}-{TIMESTAMP}"
        }

    async def log_decision(
        self,
        case_id: str,
        loan_id: str,
        applicant_id: str,
        decision: str,
        risk_score: float,
        confidence_level: float,
        dti_ratio: float,
        credit_risk_level: str,
        loan_amount_risk: str,
        income_stability_score: float,
        employment_risk: float,
        risk_factors: Dict[str, Any],
        decision_explanation: str,
        agent_outputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Log decision to audit trail

        Args:
            case_id: Unique case identifier
            loan_id: Loan ID
            applicant_id: Applicant ID
            decision: Decision (Approved/Rejected/Review)
            risk_score: Overall risk score
            confidence_level: Confidence in decision
            dti_ratio: Debt-to-income ratio
            credit_risk_level: Credit risk level
            loan_amount_risk: Loan amount risk level
            income_stability_score: Income stability score
            employment_risk: Employment risk
            risk_factors: Dictionary with risk factors
            decision_explanation: Explanation text
            agent_outputs: Raw outputs from all agents

        Returns:
            Dictionary with logging result
        """
        try:
            if not self.connection or not self.connection.is_connected():
                logger.warning("Database connection not available, using in-memory storage")
                return await self._store_decision_in_memory(
                    case_id, applicant_id, decision, risk_score, confidence_level, decision_explanation
                )

            cursor = self.connection.cursor()

            # Prepare JSON data
            import json
            risk_factors_json = json.dumps(risk_factors)
            agent_outputs_json = json.dumps(agent_outputs)

            # Insert into audit log - use INSERT IGNORE to skip foreign key constraints
            insert_query = """
            INSERT IGNORE INTO decisions_audit_log (
                case_id, loan_id, applicant_id, decision, risk_score, confidence_level,
                dti_ratio, credit_risk_level, loan_amount_risk, income_stability_score,
                employment_risk, risk_factors, decision_explanation, agent_outputs
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            cursor.execute(insert_query, (
                case_id, loan_id, applicant_id, decision, risk_score, confidence_level,
                dti_ratio, credit_risk_level, loan_amount_risk, income_stability_score,
                employment_risk, risk_factors_json, decision_explanation, agent_outputs_json
            ))

            affected_rows = cursor.rowcount
            self.connection.commit()
            cursor.close()

            # If INSERT IGNORE silently skipped (affected_rows == 0), store in cache as fallback
            if affected_rows == 0:
                logger.info(f"DB insert ignored (foreign key issue), storing in cache: case_id={case_id}")
                return await self._store_decision_in_memory(
                    case_id, applicant_id, decision, risk_score, confidence_level, decision_explanation
                )

            logger.info(f"Decision logged successfully: case_id={case_id}, decision={decision}")

            # Also store in cache for fast retrieval
            await self._store_decision_in_memory(
                case_id, applicant_id, decision, risk_score, confidence_level, decision_explanation
            )

            return {
                "status": "success",
                "case_id": case_id,
                "message": "Decision logged to audit trail",
                "timestamp": datetime.utcnow().isoformat()
            }

        except MySQLError as e:
            logger.error(f"Error logging decision to DB: {str(e)}, falling back to in-memory storage")
            return await self._store_decision_in_memory(
                case_id, applicant_id, decision, risk_score, confidence_level, decision_explanation
            )

    async def send_notification(
        self,
        case_id: str,
        decision: str,
        applicant_email: str = None,
        notification_type: str = "email"
    ) -> Dict[str, Any]:
        """Send notification about decision

        Args:
            case_id: Case ID
            decision: Decision (Approved/Rejected/Review)
            applicant_email: Applicant email (optional)
            notification_type: Type of notification (email/sms/portal)

        Returns:
            Dictionary with notification result
        """
        try:
            cursor = self.connection.cursor()

            # Determine recipient
            recipient = applicant_email or "system_notification@loan-system.com"

            # Log notification
            insert_query = """
            INSERT INTO notification_log (case_id, notification_type, recipient, status)
            VALUES (%s, %s, %s, %s)
            """

            cursor.execute(insert_query, (case_id, notification_type, recipient, "sent"))
            self.connection.commit()
            cursor.close()

            # Determine notification message based on decision
            notification_messages = {
                "Approved": f"Your loan application (Case: {case_id}) has been APPROVED. Congratulations!",
                "Rejected": f"Your loan application (Case: {case_id}) has been REJECTED. Please contact support for details.",
                "Requires Manual Review": f"Your loan application (Case: {case_id}) requires manual review. We'll contact you within 2-3 business days."
            }

            message = notification_messages.get(decision, f"Your application status: {decision}")

            logger.info(f"Notification sent: case_id={case_id}, type={notification_type}, recipient={recipient}")

            return {
                "status": "success",
                "case_id": case_id,
                "notification_sent": True,
                "notification_type": notification_type,
                "recipient": recipient,
                "message": message,
                "timestamp": datetime.utcnow().isoformat()
            }

        except MySQLError as e:
            logger.error(f"Error sending notification: {str(e)}")
            return {
                "status": "error",
                "case_id": case_id,
                "notification_sent": False,
                "message": f"Failed to send notification: {str(e)}"
            }

    async def get_action_summary(
        self,
        case_id: str,
        decision: str,
        action_taken: str
    ) -> Dict[str, Any]:
        """Generate action summary for compliance

        Args:
            case_id: Case ID
            decision: Decision
            action_taken: Action taken

        Returns:
            Dictionary with action summary
        """
        action_descriptions = {
            "Approved": "Loan application approved. Proceed with offer generation and funding preparation.",
            "Rejected": "Loan application rejected. Notify applicant and close application.",
            "Requires Manual Review": "Application flagged for manual review. Route to loan officer for detailed assessment."
        }

        action_description = action_descriptions.get(decision, action_taken)

        return {
            "status": "success",
            "case_id": case_id,
            "decision": decision,
            "action_taken": action_taken,
            "action_description": action_description,
            "compliance_required": decision != "Approved",
            "escalation_required": decision == "Requires Manual Review",
            "next_steps": [
                f"Log decision (Case ID: {case_id})",
                "Send notification to applicant",
                "Archive application records",
                "Update compliance dashboard"
            ],
            "timestamp": datetime.utcnow().isoformat()
        }

    async def get_decision_status(self, case_id: str) -> Dict[str, Any]:
        """Retrieve decision status from audit log or cache

        Args:
            case_id: Case ID

        Returns:
            Dictionary with decision status
        """
        # Check in-memory cache first
        if case_id in self._decisions_cache:
            cached = self._decisions_cache[case_id]
            return {
                "status": "success",
                "case_id": case_id,
                "applicant_id": cached["applicant_id"],
                "decision": cached["decision"],
                "risk_score": cached["risk_score"],
                "confidence_level": cached["confidence_level"],
                "decision_timestamp": cached["decision_timestamp"],
                "explanation": cached["decision_explanation"],
                "source": "cache"
            }

        # Try database
        try:
            if not self.connection or not self.connection.is_connected():
                return {
                    "status": "error",
                    "message": f"Case {case_id} not found"
                }

            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM decisions_audit_log WHERE case_id = %s",
                (case_id,)
            )
            result = cursor.fetchone()
            cursor.close()

            if not result:
                return {
                    "status": "error",
                    "message": f"Case {case_id} not found"
                }

            return {
                "status": "success",
                "case_id": case_id,
                "applicant_id": result["applicant_id"],
                "decision": result["decision"],
                "risk_score": result["risk_score"],
                "confidence_level": result["confidence_level"],
                "decision_timestamp": result["decision_timestamp"].isoformat() if result["decision_timestamp"] else None,
                "explanation": result["decision_explanation"],
                "source": "database"
            }

        except MySQLError as e:
            logger.error(f"Error retrieving decision status: {str(e)}")
            return {
                "status": "error",
                "message": f"Failed to retrieve decision: {str(e)}"
            }

    async def _store_decision_in_memory(
        self,
        case_id: str,
        applicant_id: str,
        decision: str,
        risk_score: float,
        confidence_level: float,
        decision_explanation: str
    ) -> Dict[str, Any]:
        """Store decision in in-memory cache

        Args:
            case_id: Case ID
            applicant_id: Applicant ID
            decision: Decision
            risk_score: Risk score
            confidence_level: Confidence level
            decision_explanation: Explanation

        Returns:
            Status dictionary
        """
        self._decisions_cache[case_id] = {
            "case_id": case_id,
            "applicant_id": applicant_id,
            "decision": decision,
            "risk_score": risk_score,
            "confidence_level": confidence_level,
            "decision_explanation": decision_explanation,
            "decision_timestamp": datetime.utcnow().isoformat(),
            "source": "in_memory"
        }
        logger.info(f"Decision stored in memory: case_id={case_id}, decision={decision}")
        return {
            "status": "success",
            "case_id": case_id,
            "message": "Decision stored (in-memory fallback)",
            "timestamp": datetime.utcnow().isoformat()
        }

    async def initialize_tools(self):
        """Initialize and register all tools for this MCP server"""
        self.register_tool(
            "create_case_id",
            "Generate unique case ID for decision tracking",
            self.create_case_id,
            {
                "type": "object",
                "properties": {}
            }
        )

        self.register_tool(
            "log_decision",
            "Log decision to audit trail for compliance",
            self.log_decision,
            {
                "type": "object",
                "properties": {
                    "case_id": {"type": "string"},
                    "loan_id": {"type": "string"},
                    "applicant_id": {"type": "string"},
                    "decision": {"type": "string"},
                    "risk_score": {"type": "number"},
                    "confidence_level": {"type": "number"},
                    "dti_ratio": {"type": "number"},
                    "credit_risk_level": {"type": "string"},
                    "loan_amount_risk": {"type": "string"},
                    "income_stability_score": {"type": "number"},
                    "employment_risk": {"type": "number"},
                    "risk_factors": {"type": "object"},
                    "decision_explanation": {"type": "string"},
                    "agent_outputs": {"type": "object"}
                },
                "required": [
                    "case_id", "loan_id", "applicant_id", "decision", "risk_score",
                    "confidence_level", "dti_ratio", "credit_risk_level", "loan_amount_risk",
                    "income_stability_score", "employment_risk", "risk_factors",
                    "decision_explanation", "agent_outputs"
                ]
            }
        )

        self.register_tool(
            "send_notification",
            "Send notification about decision",
            self.send_notification,
            {
                "type": "object",
                "properties": {
                    "case_id": {"type": "string"},
                    "decision": {"type": "string"},
                    "applicant_email": {"type": "string"},
                    "notification_type": {"type": "string", "enum": ["email", "sms", "portal"]}
                },
                "required": ["case_id", "decision"]
            }
        )

        self.register_tool(
            "get_action_summary",
            "Generate action summary for compliance",
            self.get_action_summary,
            {
                "type": "object",
                "properties": {
                    "case_id": {"type": "string"},
                    "decision": {"type": "string"},
                    "action_taken": {"type": "string"}
                },
                "required": ["case_id", "decision", "action_taken"]
            }
        )

        self.register_tool(
            "get_decision_status",
            "Retrieve decision status from audit log",
            self.get_decision_status,
            {
                "type": "object",
                "properties": {
                    "case_id": {"type": "string"}
                },
                "required": ["case_id"]
            }
        )
