---
title: Drug-Drug Interaction Safety Screener
emoji: 💊
colorFrom: red
colorTo: pink
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
license: mit
short_description: AI drug interaction checker and safety screener
python_version: "3.10"
---

# 💊 Drug-Drug Interaction Safety Screener

> 🔗 **[Live n8n Workflow](https://aravind5.app.n8n.cloud/workflow/QaObEWNz4WserMiL)**

An n8n-powered clinical pharmacy automation agent that intercepts new prescriptions via webhook, cross-checks against the patient's full medication list using OpenFDA and RxNorm APIs, and either holds the prescription with physician alerts or clears it for dispensing — all within seconds of submission.

## What It Does

The agent triggers on every new prescription submission and automatically:

1. **Receives prescription via webhook** — patient data, new drug, current medications, and allergies
2. **Queries OpenFDA** — retrieves contraindications and black-box warnings for the new drug
3. **Queries RxNorm API** — checks all drug-drug interaction pairs with severity ratings
4. **Analyzes severity** — classifies interactions as CRITICAL, HIGH, MODERATE, or LOW
5. **Runs AI clinical reasoning** — GPT-4o-mini applies evidence-based pharmacology guidelines
6. **Routes the decision** — HOLD triggers physician + pharmacist alerts, CLEAR sends dispensing note
7. **Recommends alternatives** — suggests safer substitute medications when applicable

## n8n Workflow Architecture

```mermaid
flowchart TD
    A[Webhook Trigger\nNew Prescription] --> B[Extract Prescription Data\nSet Node]
    B --> C[Query OpenFDA\nContraindications + Warnings]
    C --> D[Query RxNorm API\nDrug Interaction Pairs]
    D --> E[Analyze Interaction Severity\nCode Node]
    E --> F{High Risk\nInteraction?}
    F -->|YES| G[AI Clinical Safety Reasoning\nGPT-4o-mini]
    G --> H[Extract Safety Assessment\nSet Node]
    H --> I[Alert Physician\nGmail - Prescription Hold]
    I --> J[Alert Pharmacist\nGmail - Hold Notice]
    F -->|NO| K[Send Clearance Note\nGmail - Pharmacist]
```

## Setup Instructions

### 1. Clone or fork this Space

```bash
git clone https://huggingface.co/spaces/Darkweb007/drug-interaction-agent
cd drug-interaction-agent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Secrets

In your Hugging Face Space settings, add the following secret:

| Secret Name | Description | Required |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4o-mini | Yes (for Tab 2) |

Navigate to: **Space Settings → Variables and Secrets → New Secret**

### 4. Run locally

```bash
python app.py
```

### 5. Deploy to HF Spaces

Push to your Space repository — it will build and deploy automatically.

## n8n Integration

To connect this UI to a real n8n workflow:

1. Open the live n8n workflow linked above
2. Copy the webhook URL from the trigger node
3. Configure your EHR/pharmacy system to POST new prescriptions to this webhook
4. Set physician and pharmacist email addresses in the Gmail nodes
5. Add Gmail OAuth2 credentials
6. Activate the workflow — it responds in real time to every prescription submission

## Supported Systems

| System | Action |
|---|---|
| OpenFDA API | Contraindications and black-box warnings retrieval |
| RxNorm / NIH API | Drug-drug interaction pair severity lookup |
| Gmail | Physician hold alert + pharmacist clearance or hold notice |
| OpenAI GPT-4o-mini | Clinical reasoning and alternative medication suggestions |
| EHR / PMS Webhook | Prescription submission integration point |

## Decision Logic

| Risk Level | Criteria | Action |
|---|---|---|
| 🔴 CRITICAL | Black-box warning or known fatal interaction | HOLD — immediate physician alert |
| 🟠 HIGH | Severe interaction requiring management | HOLD — physician + pharmacist alert |
| 🟡 MODERATE | Clinically significant, monitoring needed | APPROVE with monitoring parameters |
| 🟢 LOW | Minor or theoretical risk | APPROVE — clearance note sent |

## License

MIT
