# OpsLedger – AI Refund Processing Agent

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