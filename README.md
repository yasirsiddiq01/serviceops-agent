# ServiceOps Agent

ServiceOps Agent is a deployable AI customer-support and business-operations assistant for small service businesses such as driving schools, salons, tutors, clinics, and repair services.

The current version is a backend MVP with a small Streamlit demo interface.

## Current Demo Business

Business ID: `1`

Business name: `Fiaz Driving School`

The demo business includes working hours, pricing, services, policies, FAQs, conversation logging, human review, and dashboard summary.

## Current Features

### Business Profile API

* Create business profiles
* List businesses
* Get a single business profile
* Update business profile

### FAQ API

* Create FAQs
* List FAQs by business
* Get a single FAQ
* Update FAQ
* Soft-delete FAQs using `is_active = false`

### Agent Response API

Endpoint:

```text
POST /businesses/{business_id}/agent/respond
```

The agent response flow is:

1. Check active FAQs
2. Check business profile fields
3. Send the conversation to human review if uncertain

The agent can answer from:

* Working hours
* Pricing
* Services
* Policies
* Address
* Active FAQs

It also avoids inventing payment or installment policies when the information is not available.

### Conversation Logging

The backend stores:

* Customer question
* Agent response
* Confidence score
* Response source
* Human review status

### Human Review Workflow

Unresolved customer questions can be converted into FAQs.

When this happens, the conversation status is updated to:

```text
resolved_as_faq
```

### Dashboard Summary

Endpoint:

```text
GET /businesses/{business_id}/dashboard/summary
```

The dashboard shows:

* Total FAQs
* Active FAQs
* Inactive FAQs
* Total conversations
* Answered conversations
* Conversations needing human review
* Conversations resolved as FAQ

## Tech Stack

* FastAPI
* SQLAlchemy
* SQLite
* Pydantic
* Uvicorn
* Streamlit
* Requests
* Python virtual environment

## How to Seed Demo Data

The local SQLite database is not committed to GitHub.

To recreate the demo business data, run:

```cmd
cd /d E:\Upwork\serviceops-agent
venv\Scripts\activate
python scripts\seed_demo_data.py


## How to Run the Backend

From Windows CMD:

```cmd
cd /d E:\Upwork\serviceops-agent
venv\Scripts\activate
uvicorn app.main:app --reload
```

Backend Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## How to Run the Streamlit Demo

Open a second CMD window:

```cmd
cd /d E:\Upwork\serviceops-agent
venv\Scripts\activate
streamlit run frontend\app.py
```

Streamlit demo:

```text
http://localhost:8501
```

## Demo Test Question

Use Business ID:

```text
1
```

Ask:

```text
Do you have a 10-hour package?
```

Expected result:

```text
Pricing: £35 per hour. £330 for a 10-hour package. Payment is required before each lesson.
```

Expected response source:

```text
profile:pricing
```

## Current Status

This project is a backend MVP foundation with a basic Streamlit demo UI.

It is not yet a complete commercial SaaS product.

Current estimated maturity:

```text
30–35% of a sellable product
```

## Next Planned Improvements

* Add automated backend tests
* Add admin UI for reviewing unresolved conversations
* Add booking system
* Add authentication
* Add deployment
* Add optional Google Calendar integration
