"""FastAPI Routes for Loan Approval System"""

import logging
from fastapi import APIRouter, HTTPException, Request
from src.models.loan_application import (
    LoanApplicationRequest,
    DecisionResult
)
from src.api import app as app_module

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/loan", tags=["Loan Application"])


@router.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint

    Returns:
        Dictionary with health status
    """
    return {
        "status": "healthy",
        "service": "Loan Approval System API",
        "version": "1.0.0"
    }


@router.post("/submit", response_model=DecisionResult)
async def submit_loan_application(
    application: LoanApplicationRequest,
    request: Request
) -> DecisionResult:
    """Submit a loan application for decision

    Args:
        application: Loan application request
        request: HTTP request

    Returns:
        DecisionResult with final decision and analysis

    Raises:
        HTTPException: If processing fails
    """
    request_id = getattr(request.state, "request_id", "unknown")

    try:
        logger.info(
            f"[{request_id}] Received loan application from "
            f"{application.applicant_profile.applicant_id}"
        )

        # Check that orchestrator is available
        if app_module.orchestrator is None:
            logger.error(f"[{request_id}] Orchestrator not initialized")
            raise HTTPException(
                status_code=503,
                detail="Service not available - orchestrator not initialized"
            )

        # Process application through orchestration engine
        decision_result = await app_module.orchestrator.process_loan_application(application)

        logger.info(
            f"[{request_id}] Decision processed successfully: "
            f"case_id={decision_result.case_id}, "
            f"decision={decision_result.decision}"
        )

        return decision_result

    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid application data: {str(e)}"
        )

    except Exception as e:
        logger.error(f"[{request_id}] Error processing application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing loan application: {str(e)}"
        )


@router.get("/{case_id}", response_model=DecisionResult, tags=["Decision Status"])
async def get_decision_status(
    case_id: str,
    request: Request
):
    """Retrieve decision status by case ID

    Args:
        case_id: Case ID
        request: HTTP request

    Returns:
        DecisionResult with stored decision

    Raises:
        HTTPException: If case not found
    """
    request_id = getattr(request.state, "request_id", "unknown")

    try:
        logger.info(f"[{request_id}] Retrieving decision status for case {case_id}")

        # Check that notification server is available
        if app_module.notification_server is None:
            logger.error(f"[{request_id}] Notification server not available")
            raise HTTPException(
                status_code=503,
                detail="Service not available"
            )

        # Get status from notification server
        status_result = await app_module.notification_server.get_decision_status(case_id)

        if status_result.get("status") == "error":
            logger.warning(f"[{request_id}] Case {case_id} not found")
            raise HTTPException(
                status_code=404,
                detail=f"Case {case_id} not found"
            )

        logger.info(f"[{request_id}] Decision status retrieved for case {case_id}")

        # Return the status (this is a simplified response)
        return {
            "case_id": case_id,
            "applicant_id": status_result.get("applicant_id", ""),
            "decision": status_result.get("decision", ""),
            "risk_score": status_result.get("risk_score", 0),
            "confidence_level": status_result.get("confidence_level", 0),
            "explanation": status_result.get("explanation", ""),
            "timestamp": status_result.get("decision_timestamp")
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[{request_id}] Error retrieving decision: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving decision: {str(e)}"
        )


@router.get("/orchestration/info", tags=["System Info"])
async def get_orchestration_info(request: Request):
    """Get information about the orchestration engine

    Args:
        request: HTTP request

    Returns:
        Dictionary with orchestration graph information
    """
    request_id = getattr(request.state, "request_id", "unknown")

    try:
        if app_module.orchestrator is None:
            raise HTTPException(
                status_code=503,
                detail="Orchestrator not available"
            )

        info = app_module.orchestrator.get_graph_info()
        logger.info(f"[{request_id}] Orchestration info retrieved")

        return info

    except Exception as e:
        logger.error(f"[{request_id}] Error retrieving orchestration info: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving orchestration info: {str(e)}"
        )


# Include router in app
from src.api.app import app
app.include_router(router)
