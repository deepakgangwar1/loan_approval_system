"""Streamlit Chatbot UI for Loan Approval System"""

import streamlit as st
import requests
import json
from datetime import datetime
from enum import Enum

# Page configuration
st.set_page_config(
    page_title="🏦 Loan Approval System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
    .decision-approved {
        color: #28a745;
        font-weight: bold;
    }
    .decision-rejected {
        color: #dc3545;
        font-weight: bold;
    }
    .decision-review {
        color: #ffc107;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000/api"

# Initialize session state
if "case_id" not in st.session_state:
    st.session_state.case_id = None
if "last_decision" not in st.session_state:
    st.session_state.last_decision = None


def render_header():
    """Render application header"""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🏦 Loan Approval System")
        st.markdown("*Multi-Agent Agentic AI System for Intelligent Loan Decision Making*")
    with col2:
        st.metric("Status", "🟢 Online", delta="Operational")


def render_navigation():
    """Render navigation sidebar"""
    st.sidebar.markdown("---")
    st.sidebar.title("📑 Navigation")

    page = st.sidebar.radio(
        "Select Page",
        [
            "📋 Home",
            "📝 Loan Application",
            "📊 Decision Status",
            "🔍 Application History",
            "⚙️ System Info"
        ]
    )

    st.sidebar.markdown("---")
    st.sidebar.title("ℹ️ About")
    st.sidebar.info(
        """
        This system uses multiple AI agents to evaluate loan applications:

        1. **Applicant Profile Agent** - Analyzes applicant data and employment stability
        2. **Financial Risk Agent** - Evaluates debt-to-income and credit risk
        3. **Decision Synthesis Agent** - Applies rules and makes final decision
        4. **Compliance Agent** - Logs decision and sends notifications

        Each agent provides explainable reasoning for the decision.
        """
    )

    return page


def render_home_page():
    """Render home page"""
    st.header("Welcome to the Loan Approval System")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Active Cases", "—", help="Case processing in real-time")
    with col2:
        st.metric("System Status", "Operational", help="All services running")
    with col3:
        st.metric("API Endpoint", "Ready", help="FastAPI backend active")

    st.markdown("---")

    st.subheader("🎯 How It Works")

    st.markdown("""
    ### Multi-Agent Architecture

    Our loan approval system uses independent AI agents that collaborate to make intelligent decisions:

    1. **Input Validation** - Ensures application data is complete and valid
    2. **Applicant Profile Analysis** - Analyzes employment history and income stability
    3. **Financial Risk Assessment** - Evaluates debt-to-income ratio and credit metrics
    4. **Decision Synthesis** - Applies business rules to make final decision
    5. **Compliance & Notifications** - Logs decision and notifies applicant

    Each agent provides detailed reasoning, ensuring transparency and auditability.
    """)

    st.subheader("📈 System Features")

    feature_cols = st.columns(2)

    with feature_cols[0]:
        st.success("✓ **Fast Processing** - Decision in < 2 seconds")
        st.success("✓ **Explainable AI** - Full reasoning for each decision")
        st.success("✓ **Audit Trail** - Complete decision logging")

    with feature_cols[1]:
        st.info("ℹ️ **Rules-Based Engine** - Deterministic, reproducible decisions")
        st.info("ℹ️ **MySQL Integration** - Persistent data storage")
        st.info("ℹ️ **Real-Time Processing** - Synchronous response")


def render_loan_application_page():
    """Render loan application form"""
    st.header("📝 Loan Application")

    with st.form("loan_application_form", clear_on_submit=False):
        st.subheader("Applicant Information")

        col1, col2 = st.columns(2)
        with col1:
            applicant_id = st.text_input(
                "Applicant ID",
                value="APP001",
                help="Unique applicant identifier"
            )
            age = st.number_input(
                "Age",
                min_value=18,
                max_value=80,
                value=35,
                help="Applicant age in years"
            )
            employment_type = st.selectbox(
                "Employment Type",
                ["Salaried", "Self-Employed", "Business Owner", "Freelancer", "Retired"]
            )
            years_employed = st.number_input(
                "Years in Current Employment",
                min_value=0.0,
                max_value=50.0,
                value=5.0,
                step=0.5
            )

        with col2:
            annual_income = st.number_input(
                "Annual Income ($)",
                min_value=10000,
                value=60000,
                step=1000
            )
            location = st.text_input(
                "Location",
                value="New York",
                help="Applicant location"
            )
            credit_score = st.number_input(
                "Credit Score",
                min_value=300,
                max_value=850,
                value=720,
                help="Credit score (300-850)"
            )
            years_credit_history = st.number_input(
                "Years of Credit History",
                min_value=0.0,
                value=7.0,
                step=0.5
            )

        st.subheader("Loan Details")

        col3, col4 = st.columns(2)
        with col3:
            loan_amount = st.number_input(
                "Loan Amount ($)",
                min_value=5000,
                value=150000,
                step=5000
            )
            tenure_months = st.slider(
                "Loan Tenure (Months)",
                min_value=12,
                max_value=360,
                value=60,
                step=12
            )

        with col4:
            loan_purpose = st.selectbox(
                "Loan Purpose",
                ["Home", "Vehicle", "Business", "Education", "Debt Consolidation", "Other"]
            )
            existing_liabilities = st.number_input(
                "Existing Liabilities ($)",
                min_value=0,
                value=20000,
                step=1000
            )

        st.subheader("Financial Information")

        col5, col6 = st.columns(2)
        with col5:
            monthly_expenses = st.number_input(
                "Monthly Expenses ($)",
                min_value=500,
                value=2000,
                step=100
            )

        # Submit button
        submitted = st.form_submit_button("📤 Submit Application", use_container_width=True)

        if submitted:
            # Create agent status display
            st.subheader("🤖 Agent Execution Status")

            agent_status_container = st.container()
            with agent_status_container:
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.write("**Agent 1: Input Validator**")
                    agent1_status = st.empty()
                    agent1_status.write("⏳ Processing...")

                with col2:
                    st.write("**Agent 2: Applicant Profile**")
                    agent2_status = st.empty()
                    agent2_status.write("⏳ Waiting...")

                with col3:
                    st.write("**Agent 3: Financial Risk**")
                    agent3_status = st.empty()
                    agent3_status.write("⏳ Waiting...")

                with col4:
                    st.write("**Agent 4: Decision Synthesis**")
                    agent4_status = st.empty()
                    agent4_status.write("⏳ Waiting...")

            st.info("Processing your application...")

            # Build application request
            application_data = {
                "applicant_profile": {
                    "applicant_id": applicant_id,
                    "age": age,
                    "employment_type": employment_type,
                    "years_employed": years_employed,
                    "income": annual_income,
                    "location": location
                },
                "credit_info": {
                    "credit_score": credit_score,
                    "years_credit_history": years_credit_history
                },
                "loan_details": {
                    "loan_amount": loan_amount,
                    "tenure_months": tenure_months,
                    "purpose": loan_purpose
                },
                "applicant_financials": {
                    "existing_liabilities": existing_liabilities,
                    "monthly_expenses": monthly_expenses
                }
            }

            try:
                # Call API
                response = requests.post(
                    f"{API_BASE_URL}/loan/submit",
                    json=application_data,
                    timeout=30
                )

                if response.status_code == 200:
                    decision = response.json()
                    st.session_state.case_id = decision.get("case_id")
                    st.session_state.last_decision = decision

                    # Update agent statuses to completed
                    agent1_status.write("✅ Input Validation Complete")
                    agent2_status.write("✅ Applicant Analysis Complete")
                    agent3_status.write("✅ Risk Assessment Complete")
                    agent4_status.write("✅ Decision Made")

                    # Display results
                    st.success("✓ Application processed successfully!")

                    # Display decision
                    decision_value = decision.get("decision", "Unknown")
                    if decision_value == "Approved":
                        st.markdown(
                            f'<h2 style="color: #28a745;">✓ APPROVED</h2>',
                            unsafe_allow_html=True
                        )
                    elif decision_value == "Rejected":
                        st.markdown(
                            f'<h2 style="color: #dc3545;">✗ REJECTED</h2>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            f'<h2 style="color: #ffc107;">⚠️ REQUIRES MANUAL REVIEW</h2>',
                            unsafe_allow_html=True
                        )

                    # Display metrics
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("Case ID", decision.get("case_id", "N/A"))
                    with col_b:
                        risk_score = decision.get("risk_score", 50)
                        st.metric("Risk Score", f"{risk_score:.1f}/100")
                    with col_c:
                        confidence = decision.get("confidence_level", 0.7)
                        st.metric("Confidence", f"{confidence*100:.0f}%")

                    # Display explanation
                    st.subheader("📋 Decision Explanation")
                    st.info(decision.get("explanation", "No explanation available"))

                    # Display agent outputs if available
                    if decision.get("applicant_analysis"):
                        with st.expander("📊 Applicant Profile Analysis"):
                            analysis = decision.get("applicant_analysis")
                            st.json(analysis)

                    if decision.get("risk_analysis"):
                        with st.expander("⚠️ Financial Risk Analysis"):
                            risk = decision.get("risk_analysis")
                            st.json(risk)

                    if decision.get("decision_synthesis"):
                        with st.expander("🎯 Decision Synthesis"):
                            synthesis = decision.get("decision_synthesis")
                            st.json(synthesis)

                else:
                    st.error(f"✗ Error: {response.json().get('detail', 'Unknown error')}")

            except requests.exceptions.ConnectionError:
                st.error("✗ Could not connect to API. Is the server running?")
            except Exception as e:
                st.error(f"✗ Error: {str(e)}")


def render_decision_status_page():
    """Render decision status lookup"""
    st.header("📊 Decision Status")

    case_id = st.text_input(
        "Enter Case ID",
        value=st.session_state.case_id or "",
        placeholder="CASE-XXXXX-YYYYMMDDHHMMSS"
    )

    if st.button("🔍 Search", use_container_width=True):
        if not case_id:
            st.warning("Please enter a Case ID")
        else:
            try:
                response = requests.get(
                    f"{API_BASE_URL}/loan/{case_id}",
                    timeout=10
                )

                if response.status_code == 200:
                    decision = response.json()
                    st.success("✓ Decision found!")

                    # Display decision
                    decision_value = decision.get("decision", "Unknown")
                    if decision_value == "Approved":
                        st.markdown(
                            f'<h2 style="color: #28a745;">✓ APPROVED</h2>',
                            unsafe_allow_html=True
                        )
                    elif decision_value == "Rejected":
                        st.markdown(
                            f'<h2 style="color: #dc3545;">✗ REJECTED</h2>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            f'<h2 style="color: #ffc107;">⚠️ REQUIRES MANUAL REVIEW</h2>',
                            unsafe_allow_html=True
                        )

                    # Display details
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Case ID", decision.get("case_id", "N/A"))
                    with col2:
                        st.metric("Risk Score", f"{decision.get('risk_score', 50):.1f}/100")
                    with col3:
                        st.metric("Confidence", f"{decision.get('confidence_level', 0.7)*100:.0f}%")

                    st.info(decision.get("explanation", "No explanation available"))

                elif response.status_code == 404:
                    st.error(f"✗ Case {case_id} not found")
                else:
                    st.error(f"✗ Error: {response.json().get('detail', 'Unknown error')}")

            except requests.exceptions.ConnectionError:
                st.error("✗ Could not connect to API")
            except Exception as e:
                st.error(f"✗ Error: {str(e)}")


def render_application_history_page():
    """Render application history"""
    st.header("🔍 Application History")

    st.info(
        "To view application history, enter a Case ID in the Decision Status page. "
        "All decisions are logged to the audit trail in MySQL."
    )

    if st.session_state.last_decision:
        st.subheader("Last Decision")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Case ID:** {st.session_state.last_decision.get('case_id')}")
            st.write(f"**Decision:** {st.session_state.last_decision.get('decision')}")
        with col2:
            st.write(f"**Risk Score:** {st.session_state.last_decision.get('risk_score'):.1f}/100")
            st.write(f"**Confidence:** {st.session_state.last_decision.get('confidence_level')*100:.0f}%")


def render_system_info_page():
    """Render system information"""
    st.header("⚙️ System Information")

    try:
        response = requests.get(f"{API_BASE_URL}/loan/orchestration/info", timeout=10)

        if response.status_code == 200:
            info = response.json()

            st.subheader("Orchestration Engine")
            st.json(info)

            st.subheader("API Health")
            health = requests.get(f"{API_BASE_URL}/loan/health", timeout=10).json()
            st.json(health)

        else:
            st.error("Could not retrieve system information")

    except Exception as e:
        st.error(f"Error: {str(e)}")


def main():
    """Main application"""
    render_header()

    page = render_navigation()

    st.markdown("---")

    # Route to appropriate page
    if page == "📋 Home":
        render_home_page()
    elif page == "📝 Loan Application":
        render_loan_application_page()
    elif page == "📊 Decision Status":
        render_decision_status_page()
    elif page == "🔍 Application History":
        render_application_history_page()
    elif page == "⚙️ System Info":
        render_system_info_page()


if __name__ == "__main__":
    main()
