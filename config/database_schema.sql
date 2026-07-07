-- Loan Approval System Database Schema
-- MySQL 8.0+

CREATE DATABASE IF NOT EXISTS loan_approval_system;
USE loan_approval_system;

-- Applicant Profiles Table
CREATE TABLE IF NOT EXISTS applicant_profiles (
    applicant_id VARCHAR(50) PRIMARY KEY,
    age INT NOT NULL CHECK (age >= 18 AND age <= 80),
    employment_type VARCHAR(50) NOT NULL,
    years_employed FLOAT NOT NULL DEFAULT 0,
    income FLOAT NOT NULL CHECK (income > 0),
    location VARCHAR(100) NOT NULL,
    credit_score INT NOT NULL CHECK (credit_score >= 300 AND credit_score <= 850),
    years_credit_history FLOAT NOT NULL DEFAULT 0,
    existing_liabilities FLOAT NOT NULL DEFAULT 0,
    monthly_expenses FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_credit_score (credit_score),
    INDEX idx_employment_type (employment_type),
    INDEX idx_location (location)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Risk Thresholds Table (Business Rules)
CREATE TABLE IF NOT EXISTS risk_thresholds (
    threshold_id INT AUTO_INCREMENT PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL UNIQUE,
    metric_type VARCHAR(50) NOT NULL,
    min_value FLOAT,
    max_value FLOAT,
    risk_level VARCHAR(20) NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_metric_type (metric_type),
    INDEX idx_risk_level (risk_level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Loan Applications Table
CREATE TABLE IF NOT EXISTS loan_applications (
    loan_id VARCHAR(50) PRIMARY KEY,
    applicant_id VARCHAR(50) NOT NULL,
    loan_amount FLOAT NOT NULL CHECK (loan_amount > 0),
    tenure_months INT NOT NULL CHECK (tenure_months >= 12 AND tenure_months <= 360),
    loan_purpose VARCHAR(100) NOT NULL,
    application_timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (applicant_id) REFERENCES applicant_profiles(applicant_id),
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_application_timestamp (application_timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Decisions Audit Log Table
CREATE TABLE IF NOT EXISTS decisions_audit_log (
    case_id VARCHAR(50) PRIMARY KEY,
    loan_id VARCHAR(50) NOT NULL,
    applicant_id VARCHAR(50) NOT NULL,
    decision VARCHAR(50) NOT NULL,
    risk_score FLOAT NOT NULL,
    confidence_level FLOAT NOT NULL,
    dti_ratio FLOAT,
    credit_risk_level VARCHAR(20),
    loan_amount_risk VARCHAR(20),
    income_stability_score FLOAT,
    employment_risk FLOAT,
    risk_factors JSON,
    decision_explanation TEXT,
    agent_outputs JSON,
    decision_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_decision (decision),
    INDEX idx_decision_timestamp (decision_timestamp),
    FOREIGN KEY (applicant_id) REFERENCES applicant_profiles(applicant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Notification Log Table
CREATE TABLE IF NOT EXISTS notification_log (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    case_id VARCHAR(50) NOT NULL,
    notification_type VARCHAR(50) NOT NULL,
    recipient VARCHAR(100),
    status VARCHAR(20) DEFAULT 'sent',
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (case_id) REFERENCES decisions_audit_log(case_id),
    INDEX idx_case_id (case_id),
    INDEX idx_notification_type (notification_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert Default Risk Thresholds
INSERT INTO risk_thresholds (rule_name, metric_type, min_value, max_value, risk_level, description) VALUES
('credit_score_high', 'credit_score', 750, 850, 'Low', 'Excellent credit score'),
('credit_score_medium', 'credit_score', 650, 749, 'Medium', 'Good credit score'),
('credit_score_low', 'credit_score', 300, 649, 'High', 'Poor credit score'),
('dti_ratio_low', 'dti_ratio', 0, 0.30, 'Low', 'Debt-to-income ratio excellent'),
('dti_ratio_medium', 'dti_ratio', 0.31, 0.43, 'Medium', 'Debt-to-income ratio acceptable'),
('dti_ratio_high', 'dti_ratio', 0.44, 1.0, 'High', 'Debt-to-income ratio too high'),
('income_stability_high', 'income_stability', 80, 100, 'Low', 'Highly stable income'),
('income_stability_medium', 'income_stability', 50, 79, 'Medium', 'Moderately stable income'),
('income_stability_low', 'income_stability', 0, 49, 'High', 'Unstable income pattern'),
('employment_risk_low', 'employment_risk', 0, 30, 'Low', 'Low employment risk'),
('employment_risk_medium', 'employment_risk', 31, 70, 'Medium', 'Moderate employment risk'),
('employment_risk_high', 'employment_risk', 71, 100, 'High', 'High employment risk'),
('loan_amount_ratio_low', 'loan_to_income_ratio', 0, 2.5, 'Low', 'Conservative loan amount'),
('loan_amount_ratio_medium', 'loan_to_income_ratio', 2.6, 4.0, 'Medium', 'Reasonable loan amount'),
('loan_amount_ratio_high', 'loan_to_income_ratio', 4.1, 100, 'High', 'Loan amount too high relative to income');
