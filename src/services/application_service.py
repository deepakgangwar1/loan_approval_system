"""Service for managing loan application persistence"""

import logging
import mysql.connector
from mysql.connector import Error as MySQLError
from typing import Dict, Any, Optional
from src.models.loan_application import LoanApplicationRequest

logger = logging.getLogger(__name__)


class LoanApplicationService:
    """Service for persisting loan applications to database"""

    def __init__(self, mysql_config: Dict[str, Any]):
        """Initialize application service

        Args:
            mysql_config: MySQL connection configuration
        """
        self.mysql_config = mysql_config
        self.connection = None

    async def connect(self) -> bool:
        """Establish database connection

        Returns:
            bool: True if connection successful
        """
        try:
            self.connection = mysql.connector.connect(**self.mysql_config)
            logger.info("Application Service: Connected to MySQL database")
            return True
        except MySQLError as e:
            logger.error(f"Application Service: Connection failed - {str(e)}")
            return False

    async def disconnect(self) -> bool:
        """Close database connection

        Returns:
            bool: True if disconnection successful
        """
        try:
            if self.connection and self.connection.is_connected():
                self.connection.close()
                logger.info("Application Service: Disconnected from MySQL database")
            return True
        except MySQLError as e:
            logger.error(f"Application Service: Disconnection error - {str(e)}")
            return False

    async def save_application(
        self,
        loan_id: str,
        application_request: LoanApplicationRequest
    ) -> bool:
        """Save loan application to database

        Args:
            loan_id: Unique loan identifier
            application_request: Loan application request data

        Returns:
            bool: True if save successful
        """
        try:
            if not self.connection or not self.connection.is_connected():
                logger.warning("Application Service: Database not connected")
                return False

            cursor = self.connection.cursor()

            # Extract application data
            applicant = application_request.applicant_profile
            credit = application_request.credit_info
            loan = application_request.loan_details
            financials = application_request.applicant_financials

            # First, ensure applicant profile exists (insert if not exists)
            applicant_query = """
            INSERT IGNORE INTO applicant_profiles (
                applicant_id, age, employment_type, years_employed, income, location,
                credit_score, years_credit_history, existing_liabilities, monthly_expenses
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            cursor.execute(applicant_query, (
                applicant.applicant_id,
                applicant.age,
                applicant.employment_type,
                applicant.years_employed,
                applicant.income,
                applicant.location,
                credit.credit_score,
                credit.years_credit_history,
                financials.existing_liabilities,
                financials.monthly_expenses
            ))

            # Insert loan application
            insert_query = """
            INSERT INTO loan_applications (
                loan_id, applicant_id, loan_amount, tenure_months,
                loan_purpose, application_timestamp
            ) VALUES (%s, %s, %s, %s, %s, %s)
            """

            cursor.execute(insert_query, (
                loan_id,
                applicant.applicant_id,
                loan.loan_amount,
                loan.tenure_months,
                loan.purpose,
                application_request.application_timestamp
            ))

            self.connection.commit()
            cursor.close()

            logger.info(f"Application Service: Saved loan application - loan_id={loan_id}, applicant_id={applicant.applicant_id}")
            return True

        except MySQLError as e:
            logger.error(f"Application Service: Error saving application - {str(e)}")
            return False

    async def get_application(self, loan_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve loan application from database

        Args:
            loan_id: Loan ID

        Returns:
            Dictionary with application data or None if not found
        """
        try:
            if not self.connection or not self.connection.is_connected():
                logger.warning("Application Service: Database not connected")
                return None

            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM loan_applications WHERE loan_id = %s",
                (loan_id,)
            )
            result = cursor.fetchone()
            cursor.close()

            if result:
                logger.info(f"Application Service: Retrieved application - loan_id={loan_id}")
            else:
                logger.warning(f"Application Service: Application not found - loan_id={loan_id}")

            return result

        except MySQLError as e:
            logger.error(f"Application Service: Error retrieving application - {str(e)}")
            return None

    async def get_applications_by_applicant(self, applicant_id: str) -> list:
        """Retrieve all applications for an applicant

        Args:
            applicant_id: Applicant ID

        Returns:
            List of application dictionaries
        """
        try:
            if not self.connection or not self.connection.is_connected():
                logger.warning("Application Service: Database not connected")
                return []

            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM loan_applications WHERE applicant_id = %s ORDER BY application_timestamp DESC",
                (applicant_id,)
            )
            results = cursor.fetchall()
            cursor.close()

            logger.info(f"Application Service: Retrieved {len(results)} applications for applicant {applicant_id}")
            return results

        except MySQLError as e:
            logger.error(f"Application Service: Error retrieving applications - {str(e)}")
            return []
