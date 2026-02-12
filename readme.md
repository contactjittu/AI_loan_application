Project Question
1. Problem Background

Financial institutions face critical challenges in processing loan applications efficiently while maintaining rigorous risk assessment standards. Manual loan processing is time-consuming, inconsistent, and prone to bias. Traditional single-reviewer systems create bottlenecks and fail to provide comprehensive multi-dimensional risk evaluation that modern lending requires.

Current Pain Points:

Processing Bottlenecks: Loan officers spend 50-70 percent of their time on manual application reviews

Inconsistent Standards: Approval criteria vary significantly across loan officers and branches

Risk Assessment Gaps: Single-dimension analysis misses critical risk factors

Regulatory Compliance Issues: Manual reviews fail to consistently apply fair lending practices

Delayed Decisions: Sequential processing creates lengthy approval timelines

Customer Dissatisfaction: Slow responses lead to applicants seeking other lenders

Limited Risk Visibility: Incomplete assessment of credit, income, debt, and collateral risks

2. Proposed Solution

Build a fully automated, parallel multi-agent loan application processing system that revolutionizes lending through intelligent orchestration and AI-powered comprehensive risk assessment.

Core Capabilities:

Parallel Multi-Agent Architecture: 5 specialized agents analyze applications simultaneously using LangGraph orchestration

Advanced Credit Score Analysis: Evaluates creditworthiness, determines interest rates, assesses credit risk

Comprehensive Income Verification: Verifies income stability, calculates repayment capacity, assesses employment reliability

Intelligent Debt-to-Income Calculation: Analyzes DTI ratios, evaluates affordability, determines maximum loan amounts

Collateral Evaluation: Assesses collateral value, calculates LTV ratios, determines adequacy

Risk Assessment: Performs comprehensive risk analysis, estimates default probability, identifies mitigation strategies

Automated Decision Making: Multi-factor decisions (APPROVED, CONDITIONAL_APPROVAL, DENIED) with clear rationale

Intelligent Notifications: Email reports with detailed assessment, terms, and recommendations


3. System Architecture

3.1 Design Principles

The system is built on three distinct layers:


3.2 File Structure

Project/
├── agents/                         # Agent CLASSES (coordinators)
│   ├── base_agent.py              # BaseAgent class
│   ├── credit_score_agent.py      # Credit score analysis agent
│   ├── income_verification_agent.py # Income verification agent
│   ├── debt_to_income_agent.py    # DTI calculation agent
│   ├── collateral_evaluator_agent.py # Collateral evaluation agent
│   ├── risk_assessment_agent.py   # Risk assessment agent
│   └── coordinator_agent.py       # Result coordinator agent
│
├── analyzers/                      # Pure TOOLS (separate folder!)
│   ├── credit_score_analyzer.py   # Credit score analysis logic
│   ├── income_verifier.py         # Income verification logic
│   ├── dti_calculator.py          # DTI calculation logic
│   ├── collateral_evaluator.py    # Collateral evaluation logic
│   ├── risk_assessor.py           # Risk assessment logic
│   └── gemini_client.py           # Gemini AI client
│
├── nodes/                          # Simplified business logic wrappers
│   ├── input_validation_node.py   # Input validation
│   ├── credit_analysis_node.py    # Calls CreditScoreAgent
│   ├── income_verification_node.py # Calls IncomeVerificationAgent
│   ├── dti_calculation_node.py    # Calls DebtToIncomeAgent
│   ├── collateral_evaluation_node.py # Calls CollateralEvaluatorAgent
│   ├── risk_assessment_node.py    # Calls RiskAssessmentAgent
│   ├── coordination_node.py       # Calls CoordinatorAgent
│   ├── decision_finalization_node.py # Decision logic
│   └── notification_node.py       # Email notification
│
├── workflows/                      # Workflow definitions
│   └── loan_workflow.py           # build_loan_workflow()
│
├── services/                       # External integrations
│   └── email_service.py           # Email notifications
│
├── utils/                          # Utilities
│   └── logging_utils.py           # Logging configuration
│
├── graph.py                        # LoanProcessingGraph CLASS
├── state.py                        # LoanApplicationState dataclass
├── config.py                       # Configuration management
├── main.py                         # Application entry point
├── requirements.txt                # Dependencies
└── .env.example                    # Configuration template


3.3 EXECUTION STEPS

STEP 1: ENTRY POINT

Command: python3 main.py --scenario excellent

File: main.py

Actions: Setup logging, Parse arguments, Load scenario data, Validate config



STEP 2: INITIALIZATION

File: main.py

Actions: Generate application ID, Create LoanApplicationState, Build workflow, Execute



STEP 3: WORKFLOW BUILD

File: workflows/loan_workflow.py

Creates 5-stage pipeline:

  Stage 1: input_validation_node (sequential)

  Stage 2: 5 parallel nodes (credit_analysis, income_verification, dti_calculation, collateral_evaluation, risk_assessment)

  Stage 3: coordination_node (sequential)

  Stage 4: decision_finalization_node (sequential)

  Stage 5: notification_node (sequential)



STEP 4: GRAPH EXECUTION

File: graph.py

Logic: Single node equals sequential | Multiple nodes equals parallel with ThreadPoolExecutor

Process: Clone state, Execute nodes, Merge results



STEP 5: STAGE 1 - INPUT VALIDATION

Chain: input_validation_node

Process: Validate application data, enrich with defaults, check completeness

Output: validated application data

Updates: state.validated



STEP 6: STAGE 2 - PARALLEL ANALYSES (5 SIMULTANEOUS)

6A. CREDIT SCORE ANALYSIS

Chain: credit_analysis_node, CreditScoreAgent, CreditScoreAnalyzer

Process: Evaluate credit score, determine rating, calculate risk level, recommend interest rate

Output: credit_score_analysis with credit_rating, risk_level, recommended_rate, credit_score (out of 10)

Updates: state.credit_score_results



6B. INCOME VERIFICATION

Chain: income_verification_node, IncomeVerificationAgent, IncomeVerifier

Process: Verify income sources, assess stability, calculate income-to-loan ratio

Output: income_verification with verification_status, income_stability, income_to_loan_ratio, income_score (out of 10)

Updates: state.income_verification_results



6C. DTI CALCULATION

Chain: dti_calculation_node, DebtToIncomeAgent, DTICalculator

Process: Calculate current and new DTI ratios, assess affordability, determine max loan

Output: dti_analysis with current_dti, new_dti, dti_level, affordability, dti_score (out of 10)

Updates: state.dti_results



6D. COLLATERAL EVALUATION

Chain: collateral_evaluation_node, CollateralEvaluatorAgent, CollateralEvaluator

Process: Assess collateral value, calculate LTV ratio, determine adequacy

Output: collateral_evaluation with collateral_value, ltv_ratio, adequacy_level, collateral_score (out of 10)

Updates: state.collateral_results



6E. RISK ASSESSMENT

Chain: risk_assessment_node, RiskAssessmentAgent, RiskAssessor

Process: Perform comprehensive risk analysis, estimate default probability, identify risk factors

Output: risk_assessment with risk_level, risk_score (out of 10), default_probability, risk_factors, mitigation_strategies

Updates: state.risk_assessment_results



STEP 7: STAGE 3 - COORDINATION

Chain: coordination_node, CoordinatorAgent

Process: Aggregate all results, Calculate overall risk score, Determine recommendation

Output: overall_risk_score, component_scores, recommendation_summary

Updates: state.coordination_summary



STEP 8: STAGE 4 - DECISION FINALIZATION

File: nodes/decision_finalization_node.py

Process: Load thresholds, Evaluate scores, Apply decision logic, Calculate terms

Logic:

  IF overall_risk_score greater than or equal to 8.0 OR (overall_risk_score greater than or equal to 6.0 AND dti_level equals "IDEAL") THEN "APPROVED"

  ELSE IF overall_risk_score greater than or equal to 5.0 AND overall_risk_score less than 6.0 THEN "CONDITIONAL_APPROVAL"

  ELSE "DENIED"

Updates: state.decision, state.approved_amount, state.approved_interest_rate, state.approved_term_months



STEP 9: STAGE 5 - NOTIFICATION

File: nodes/notification_node.py

Process: Generate report, Send email via EmailService

Output: formatted report with decision, terms, rationale

Updates: state.emails_sent, state.workflow_complete



STEP 10: COMPLETION

File: graph.py

Actions: Mark workflow_complete equals True, Return final state



STEP 11: DISPLAY

File: main.py

Shows: Application ID, decision, risk score, approved terms, detailed analysis



3.4 KEY FLOW SUMMARY

main.py

  ↓

process_loan_application() creates LoanApplicationState

  ↓

build_loan_workflow() defines pipeline

  ↓

LoanProcessingGraph.run() orchestrates

  ↓

STAGE 1: input_validation_node - Validate application

  ↓

STAGE 2: 5 PARALLEL NODES - credit plus income plus dti plus collateral plus risk

  ↓

STAGE 3: coordination_node - Aggregate results

  ↓

STAGE 4: decision_finalization_node - Make decision and calculate terms

  ↓

STAGE 5: notification_node - Generate report plus send email

  ↓

display_results() - Show output

  ↓

EXIT



4. Technical Specifications

4.1 analyzers/credit_score_analyzer.py

PURPOSE:

Pure credit score analysis tool that evaluates creditworthiness and determines interest rates with NO state management.

CLASS: CreditScoreAnalyzer

FUNCTION: analyze_credit_score(self, credit_score: int, loan_data: Dict[str, Any])

PARAMETERS:

  credit_score: Applicant credit score (300-850)

  loan_data: Loan information dictionary

RETURNS: Dictionary with credit_rating, risk_level, recommended_rate, credit_score_out_of_10, credit_analysis, improvement_suggestions

PROCESS: Evaluates credit score against thresholds, determines rating, calculates risk, recommends interest rate

RATINGS: EXCELLENT (750 plus), GOOD (670-749), FAIR (580-669), POOR (below 580)

SCORING: Maps credit score to 0-10 scale



4.2 analyzers/income_verifier.py

PURPOSE:

Pure income verification tool that assesses income stability and repayment capacity with NO state management.

CLASS: IncomeVerifier

FUNCTION: verify_income(self, annual_income: float, employment_status: str, employment_duration_months: int, loan_amount: float)

PARAMETERS:

  annual_income: Annual income amount

  employment_status: Employment status (employed, self-employed, etc.)

  employment_duration_months: Months at current employment

  loan_amount: Requested loan amount

RETURNS: Dictionary with verification_status, income_stability, income_to_loan_ratio, employment_stability, income_score (out of 10), verification_notes

PROCESS: Verifies income adequacy, assesses employment stability, calculates income-to-loan ratio

STABILITY: VERY_STABLE (36 plus months), STABLE (12-35 months), MODERATE (6-11 months), UNSTABLE (below 6 months)

SCORING: Based on income adequacy, stability, and ratio



4.3 analyzers/dti_calculator.py

PURPOSE:

Pure DTI calculation tool that analyzes debt-to-income ratios and affordability with NO state management.

CLASS: DTICalculator

FUNCTION: calculate_dti(self, annual_income: float, monthly_debt_payments: float, loan_amount: float, loan_term_months: int, interest_rate: float)

PARAMETERS:

  annual_income: Annual income

  monthly_debt_payments: Current monthly debt payments

  loan_amount: Requested loan amount

  loan_term_months: Loan term in months

  interest_rate: Interest rate percentage

RETURNS: Dictionary with current_dti, new_dti (with new loan), dti_level, affordability, max_affordable_loan, dti_score (out of 10), dti_recommendations

PROCESS: Calculates current DTI, estimates new loan payment, calculates new DTI, determines affordability

DTI LEVELS: IDEAL (below 36 percent), ACCEPTABLE (36-43 percent), HIGH (43-50 percent), EXCESSIVE (above 50 percent)

SCORING: 10.0 for IDEAL, decreasing with higher DTI



4.4 analyzers/collateral_evaluator.py

PURPOSE:

Pure collateral evaluation tool that assesses collateral value and LTV ratios with NO state management.

CLASS: CollateralEvaluator

FUNCTION: evaluate_collateral(self, collateral_type: str, collateral_value: float, loan_amount: float, loan_data: Dict[str, Any])

PARAMETERS:

  collateral_type: Type of collateral (property, vehicle, none, etc.)

  collateral_value: Estimated collateral value

  loan_amount: Requested loan amount

  loan_data: Additional loan information

RETURNS: Dictionary with ltv_ratio, adequacy_level, collateral_score (out of 10), value_assessment, collateral_recommendations

PROCESS: Calculates loan-to-value ratio, assesses adequacy, determines collateral strength

ADEQUACY: EXCELLENT (LTV below 60 percent), ADEQUATE (60-80 percent), MARGINAL (80-90 percent), INSUFFICIENT (above 90 percent)

SCORING: Based on LTV ratio and collateral type



4.5 analyzers/risk_assessor.py

PURPOSE:

Pure comprehensive risk assessment tool that evaluates default probability with NO state management.

CLASS: RiskAssessor

FUNCTION: assess_risk(self, credit_score_analysis: Dict, income_verification: Dict, dti_analysis: Dict, collateral_evaluation: Dict, loan_data: Dict[str, Any])

PARAMETERS:

  credit_score_analysis: Results from credit analyzer

  income_verification: Results from income verifier

  dti_analysis: Results from DTI calculator

  collateral_evaluation: Results from collateral evaluator

  loan_data: Loan information

RETURNS: Dictionary with risk_level, risk_score (out of 10), default_probability (percentage), risk_factors (list), mitigation_strategies, overall_assessment

PROCESS: Aggregates all risk factors, calculates weighted risk score, estimates default probability, identifies mitigation strategies

RISK LEVELS: LOW (score above 7.5), MODERATE (5.5-7.5), HIGH (below 5.5)

SCORING: Weighted average of all component scores



4.6 agents/coordinator_agent.py

PURPOSE:

Aggregates results from all analysis agents and calculates overall loan application assessment.

CLASS: CoordinatorAgent (inherits from BaseAgent)

FUNCTION: analyze(self, credit_score_results, income_verification_results, dti_results, collateral_results, risk_assessment_results)

PARAMETERS: Results from all analysis agents

RETURNS: Dictionary with overall_risk_score (out of 10), component_scores, recommendation_summary, key_strengths, key_concerns

PURPOSE: Calculates weighted overall risk score and generates summary

WEIGHTS: credit (0.30), income (0.25), dti (0.20), collateral (0.15), risk (0.10)



4.7 state.py

PURPOSE:

Pure data structure for loan application state with clone and merge capabilities.

CLASS: LoanApplicationState (DATACLASS)

FIELDS:

  application_id, applicant_name, applicant_email, timestamp

  loan_amount, loan_purpose, loan_term_months

  annual_income, credit_score, employment_status, employment_duration_months

  existing_debts, monthly_debt_payments

  collateral_type, collateral_value

  identity_verified, income_documents_provided

  credit_score_results, income_verification_results, dti_results, collateral_results, risk_assessment_results

  coordination_summary

  decision, approved_amount, approved_interest_rate, approved_term_months, rationale

  emails_sent, error, workflow_complete, updated_at

  metadata

FUNCTION: clone(self)

RETURNS: Deep copy using copy.deepcopy()



FUNCTION: merge_from(self, other, overwrite_scalars)

LOGIC: Lists extended, Dicts merged, Scalars overwritten if allowed



4.8 graph.py

PURPOSE:

Orchestration engine for parallel workflow execution.

CLASS: LoanProcessingGraph

FUNCTION: __init__(self, stages, max_workers equals 5, raise_on_error equals False)



FUNCTION: run(self, initial_state: LoanApplicationState)

PROCESS: Execute each stage (parallel or sequential), merge results, return final state



4.9 workflows/loan_workflow.py

PURPOSE:

Defines the loan processing workflow.

FUNCTION: build_loan_workflow(max_workers: int equals 5)

RETURNS: LoanProcessingGraph instance

STAGES:

  Stage 1: [input_validation_node] - Sequential

  Stage 2: [credit_analysis_node, income_verification_node, dti_calculation_node, collateral_evaluation_node, risk_assessment_node] - Parallel

  Stage 3: [coordination_node] - Sequential

  Stage 4: [decision_finalization_node] - Sequential

  Stage 5: [notification_node] - Sequential



4.10 nodes/decision_finalization_node.py

PURPOSE:

Makes final loan decision and calculates approved terms.

FUNCTION: decision_finalization_node(state: LoanApplicationState)

THRESHOLDS:

  AUTO_APPROVE_THRESHOLD: 8.0

  CONDITIONAL_THRESHOLD: 5.0

  DTI_THRESHOLD: 0.43

LOGIC: Evaluates overall risk score, applies decision rules, calculates interest rate and terms

GENERATES: Approved amount, interest rate, term, monthly payment, rationale



4.11 main.py

PURPOSE:

Main application entry point with CLI interface and scenario support.

FUNCTION: main()

PARSES: Command line arguments (scenario, log-level, workers)

EXECUTES: process_scenario() with selected scenario



FUNCTION: process_scenario(scenario_name: str, max_workers: int)

SCENARIOS: excellent (high credit, low risk), moderate (average credit), high-risk (poor credit)

PROCESS: Load scenario data, create state, build workflow, execute, display results



FUNCTION: display_results(state: LoanApplicationState)

DISPLAYS: Application ID, decision, risk score, approved terms, component scores, detailed analysis, rationale



5. Setup and Configuration

5.1 API Keys Required



1. Google Gemini API Key 



1. Visit: https://aistudio.google.com

2. Sign in with Google account

3. Navigate to "Get API Key"

4. Click "Create API Key" then "Create API Key in new project"

5. Copy and save the generated key



2. Gmail App Password (Optional)



1. Enable 2-Factor Authentication on Gmail

2. Go to: Google Account then Security then App passwords

3. Generate app password for "Mail"



5.2 Environment Configuration

Create a .env file in the project root:

# Credit Score Thresholds

EXCELLENT_CREDIT_THRESHOLD=750

GOOD_CREDIT_THRESHOLD=670

FAIR_CREDIT_THRESHOLD=580



# DTI Ratio Thresholds

MAX_DTI_RATIO=0.43

IDEAL_DTI_RATIO=0.36



# Risk Assessment Thresholds

LOW_RISK_THRESHOLD=7.5

MODERATE_RISK_THRESHOLD=5.5



# Interest Rates

EXCELLENT_CREDIT_RATE=4.5

GOOD_CREDIT_RATE=6.0

FAIR_CREDIT_RATE=8.5



# Email Configuration (Optional)

SMTP_SERVER=smtp.gmail.com

SMTP_PORT=587

SMTP_USERNAME=your-email@gmail.com

SMTP_PASSWORD=your-app-password

FROM_EMAIL=noreply@loanprocessor.com



# Google Gemini AI (Optional)

GEMINI_API_KEY=your-gemini-api-key

GEMINI_MODEL=gemini-pro



# Logging Configuration

LOG_LEVEL=INFO

LOG_FILE=logs/loan_processing.log



5.3 Installation
# Navigate to project directory
cd Project
# Install dependencies
pip install -r requirements.txt

# Create logs directory
mkdir logs

6. Usage Guide
6.1 Command-Line Interface
Run with Sample Scenarios:
# Excellent Credit Applicant (Home Loan)
python3 main.py --scenario excellent

# Moderate Risk Applicant (Auto Loan)
python3 main.py --scenario moderate

# High Risk Applicant (Personal Loan)
python3 main.py --scenario high-risk

With Custom Options:
python3 main.py --scenario excellent --log-level DEBUG --workers 10

6.2 Sample Output
Console Output:

Starting Loan Application Processing System
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Application ID: LOAN-2024-001
Applicant: Sarah Johnson
Loan Amount: 250,000.00 USD
Purpose: home
Credit Score: 780

Executing Parallel Analysis Workflow...
   ✓ Credit Score Analyzer: Complete (9.2/10)
   ✓ Income Verification: Complete (9.0/10)
   ✓ DTI Calculator: Complete (8.5/10)
   ✓ Collateral Evaluator: Complete (9.0/10)
   ✓ Risk Assessment: Complete (8.8/10)

Assessment Summary:
   Overall Risk Score: 8.75/10
   Confidence Level: HIGH

Component Scores:
   Credit: 9.20/10
   Income: 9.00/10
   Debt To Income: 8.50/10
   Collateral: 9.00/10
   Risk Assessment: 8.80/10
Decision: APPROVED

Approved Terms:
   Amount: 250,000.00 USD
   Interest Rate: 4.50 percent
   Term: 360 months (30 years)
   Monthly Payment: 1,266.71 USD

Rationale: Loan approved with risk score of 8.8 out of 10. Credit rating: EXCELLENT, DTI level: IDEAL, Risk level: LOW. All criteria met for approval.

Total execution time: 14.2 seconds

Email Report Sample:
Subject: Loan Application Decision - APPROVED

Loan Application Processing Report
Application ID: LOAN-2024-001
Decision: APPROVED

Applicant Details:
• Name: Sarah Johnson
• Email: sarah.johnson@example.com
• Annual Income: 120,000.00 USD
• Credit Score: 780

Loan Details:
• Amount Requested: 250,000.00 USD
• Purpose: home
• Term Requested: 360 months

Assessment Summary:
Overall Risk Score: 8.75/10
Risk Level: LOW

Component Analysis:

✓ Credit Analysis: 9.20/10
  Rating: EXCELLENT
  Risk Level: LOW
  Recommended Rate: 4.05 percent

✓ Income Verification: 9.00/10
  Status: VERIFIED
  Income-to-Loan Ratio: 0.48
  Employment Stability: VERY_STABLE

✓ Debt-to-Income: 8.50/10
  Current DTI: 5.00 percent
  New DTI (with loan): 17.67 percent
  DTI Level: IDEAL
  Affordability: True

✓ Collateral Evaluation: 9.00/10
  Type: property
  Value: 300,000.00 USD
  LTV Ratio: 83.33 percent
  Adequacy: ADEQUATE

✓ Risk Assessment: 8.80/10
  Risk Level: LOW
  Default Probability: 2.5 percent

Approved Terms:
Amount: 250,000.00 USD
Interest Rate: 4.50 percent
Term: 360 months
Monthly Payment: 1,266.71 USD

Rationale:

Loan approved with risk score of 8.8/10. Credit rating: EXCELLENT, DTI level: IDEAL, Risk level: LOW. All criteria met for approval.

Next Steps:

• Verify income documentation
• Complete property appraisal
• Finalize loan documents
• Schedule closing

7. Running Tests

# Run all tests
python3 -m pytest pytest/tests.py -v

# Ignore warnings
python3 -W ignore -m pytest pytest/tests.py -v
