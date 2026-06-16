# Architecture

## Components

1. FastAPI application
   - exposes health, transaction scoring, and policy query endpoints

2. Rule engine
   - deterministic fraud and risk indicators
   - returns triggered rules for explainability

3. ML model
   - logistic regression pipeline trained on synthetic transaction data
   - used as an additional risk signal

4. LLM explainer
   - optional OpenAI API integration
   - produces concise explanations when an API key and model are configured

5. Policy assistant
   - loads local markdown policy documents
   - uses LangChain text splitting when available
   - retrieves relevant policy snippets
   - optionally answers through LangChain and OpenAI

6. Go client
   - demonstrates a small external service/client calling the API

## Request flow

Transaction request -> validation -> rule score -> ML score -> weighted final score -> recommendation -> optional LLM explanation -> response

## Design choices

- Synthetic data avoids privacy issues.
- Rule triggers make decisions auditable.
- Optional OpenAI integration keeps the project runnable without paid services.
- Tests cover API behavior and risk rules.
