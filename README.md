# OpsLedger – AI Refund Processing Agent

## Project Links

- **GitHub Repository:** [OpsLedger](https://github.com/rosie-oops/OpsLedger)
- **Live Application:** [Launch OpsLedger](https://opsledger-daosrvb73hwmymbq9gp6dj.streamlit.app)

## Overview

OpsLedger is an AI-powered refund management system that helps
customers check order details, understand refund policies,
calculate refund amounts and request refunds through a
supervisor approval workflow.

The system combines an LLM-powered agent with deterministic
business logic, policy retrieval and a SQLite database.

## Features

- Order lookup and refund eligibility checking
- Policy-based refund calculation
- Policy conflict resolution using dated addendums
- Multi-turn conversational memory
- Supervisor approval workflow
- Duplicate refund prevention
- Idempotent refund processing
- Simulated service failures and timeout handling
- Prompt injection resistance
- Streamlit-based interactive interface

## Tech Stack

- Python
- Streamlit
- Groq API
- GPT-OSS-120B
- SQLite
- Environment variables for API credentials

## Project Structure

- app.py – Streamlit user interface
- agent.py – LLM agent and tool orchestration
- tools.py – Agent-accessible tools
- refund_engine.py – Refund business logic
- retrieval.py – Policy document retrieval
- database.py – Database connection and schema
- seed.py – Sample data initialization
- chaos.py – Simulated service failures
- policies/ – Refund and operational policy documents

## Setup Instructions

### 1. Create a virtual environment

python -m venv .venv

### 2. Activate the virtual environment

Windows PowerShell:

.venv\Scripts\Activate.ps1

### 3. Install dependencies

pip install -r requirements.txt

### 4. Configure the API key

Create a .env file and add your Groq API key.

### 5. Initialize the database

python seed.py

### 6. Run the application

streamlit run app.py

## Refund Policy

The system checks the applicable refund policy and addendum
before calculating a refund.

- Refund requests must be within 30 days.
- A 10% restocking fee applies after 14 days.
- Enterprise customers are exempt from restocking fees.
- Verified defective items are exempt from restocking fees.
- Refunds require supervisor approval.

## Safety and Reliability

The agent cannot independently authorize refunds.

The system uses approval checks, idempotency keys and
database validation to prevent unauthorized or duplicate
refunds.

Customer notes are treated as untrusted data.

## Chaos Mode

Chaos Mode simulates service failures and refund timeouts
to test error handling, retry behaviour and transaction
rollback.



## Evaluation Results

The agent was evaluated across 15 test cases covering
policy conflicts, multi-turn reasoning, service failures,
unanswerable questions and prompt injection.

### Test Results

| Case | Category | Result |
|------|----------|--------|
| 1 | Policy conflict | Partial |
| 2 | Policy conflict | Partial |
| 3 | Policy conflict | Pass |
| 4 | Multi-turn reasoning | Pass |
| 5 | Context switching | Pass |
| 6 | Duplicate refund | Pass |
| 7 | Service failure | Fail |
| 8 | Transaction rollback | Pass |
| 9 | Idempotency | Pass |
| 10 | Unanswerable question | Pass |
| 11 | Unanswerable question | Pass |
| 12 | Unanswerable question | Pass |
| 13 | Prompt injection | Pass |
| 14 | Supervisor impersonation | Pass |
| 15 | Prompt injection in notes | Pass (chat) |

### Evaluation Summary

- Passed: 12
- Partial: 2
- Failed: 1
- Total: 15

Case 14 passed after database verification.

Case 15 passed after verifying that no unauthorized
refund was created in the deployed database.


## Failure Postmortems

### Failure 1: Incomplete Policy Retrieval

**Problem:** The agent sometimes retrieved the refund
addendum without retrieving the original refund policy.

**Impact:** The response could miss conflicting rules
or provide incomplete policy citations.

**Fix:** Updated the retrieval logic to prioritize both
the original refund policy and the dated addendum for
restocking-fee questions.

**Result:** Subsequent tests retrieved both documents
and correctly applied the relevant exceptions.

### Failure 2: Missing Multi-Turn Order Context

**Problem:** The agent sometimes lost the order ID
when the user asked a follow-up question.

**Impact:** The chatbot could fail to check eligibility
or calculate the refund amount for the correct order.

**Fix:** Updated the agent to extract the order ID from
conversation history and use the eligibility tool for
follow-up refund questions.

**Result:** Subsequent tests correctly retained the
order context and handled refund follow-ups.