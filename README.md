<p align="center">
  <picture>
    <source
      media="(prefers-color-scheme: dark)"
      srcset="docs/images/orien_logo_dark.png"
    >
    <source
      media="(prefers-color-scheme: light)"
      srcset="docs/images/orien_logo_light.png"
    >
    <img
      src="docs/images/orien_logo_light.png"
      alt="ORIEN Logo"
      width="550"
    >
  </picture>
</p>

# ORIEN

*Operational Reasoning & Intelligent Engine Network*

An AI-Powered **Enterprise Decision Intelligence Platform**

🇹🇷 *Türkçe Sürüm:* [README_TR](docs/README_TR.md)

---

# Overview

ORIEN (Operational Reasoning & Intelligent Engine Network) is an AI-powered **Enterprise Decision Intelligence Platform** designed to transform structured data into meaningful, explainable, and actionable business decisions.

Unlike traditional analytics tools, ORIEN combines:

- data loading,
- data validation,
- data preprocessing,
- statistical analysis,
- machine learning,
- risk assessment,
- explainability,
- department-specific business evaluations,
- company-level decision intelligence,
- holding-level portfolio analysis,
- executive AI reporting,
- and automated report generation

within a unified decision-support workflow.

Rather than analyzing only individual entities, ORIEN provides a complete decision intelligence pipeline capable of evaluating both **single companies** and **entire holding structures**, allowing executive teams to make transparent, explainable, and data-driven strategic decisions.

Its modular architecture makes it industry-independent and easily adaptable to a wide range of business environments.

---

# Why ORIEN?

Organizations generate large volumes of operational data every day. However, converting that data into reliable, explainable, and actionable decisions often requires multiple disconnected tools and manual interpretation.

ORIEN unifies this process into a single platform that:

- analyzes operational data,
- identifies potential risks,
- evaluates business departments independently,
- compares companies across an entire holding structure,
- interprets results using Explainable Artificial Intelligence,
- prioritizes strategic risks,
- and automatically generates executive-ready reports.

The objective is not only to detect risks, but also to explain why they occur, prioritize them, and provide decision-makers with trustworthy, transparent, and actionable insights.

---

# Key Features

- Modular and scalable architecture
- Industry-independent design
- End-to-end Decision Intelligence workflow
- Company-level analysis
- Holding-level portfolio analysis
- Multi-company processing pipeline
- Automated data validation and preprocessing
- Statistical analysis engine
- Machine learning integration
- Risk scoring system
- Explainable AI evaluations
- Department-specific business analysis
- AI Context Builder
- Prompt Builder
- Response Parser
- Report Writer
- AI-powered executive reporting
- Markdown, PDF, JSON and TXT report generation
- Model persistence (.pkl)
- Support for multiple AI providers
- Microsoft AI Foundry-ready architecture
- Infrastructure prepared for Azure, Microsoft Fabric, and Copilot integration

---

# Workflow

```text
Input Data
     │
     ▼
Data Validation
     │
     ▼
Data Preprocessing
     │
     ▼
Data Analysis
     │
     ▼
Statistical Engine
     │
     ▼
Machine Learning
     │
     ▼
Risk Engine
     │
     ▼
Decision Engine
     │
     ▼
Explainability
     │
     ▼
Company Business Evaluations
     │
     ▼
Holding Business Evaluations
     │
     ▼
AI Context Builder
     │
     ▼
Prompt Builder
     │
     ▼
AI Analysis
     │
     ▼
Response Parser
     │
     ▼
Report Writer
     │
     ▼
Markdown • PDF • JSON • TXT
```

---

# Project Structure

```text
ORIEN/
│
├── ai/
│   ├── context_builder.py
│   ├── prompt_builder.py
│   ├── response_parser.py
│   ├── report_writer.py
│   └── runner.py
│
├── business/
│   ├── accounting/
│   ├── finance/
│   ├── hr/
│   ├── inventory/
│   ├── legal/
│   ├── management/
│   ├── marketing/
│   ├── operations/
│   ├── public_relations/
│   ├── research_development/
│   └── runner.py
│
├── data/
├── docs/
│   ├── images/
│   ├── README_TR.md
│   ├── System_Architecture.md
│   └── System_Architecture_TR.md
│
├── engine/
│   ├── data_loader.py
│   ├── data_validator.py
│   ├── preprocessing.py
│   ├── data_analysis.py
│   ├── statistics_engine.py
│   ├── machine_learning.py
│   ├── risk_engine.py
│   ├── decision_engine.py
│   ├── explainability.py
│   ├── report_generator.py
│   └── utils.py
│
├── integrations/
│   ├── groq/
│   └── microsoft/
│
├── models/
│   └── orien_risk_model.pkl
│
├── reports/
│
├── .env
├── .gitignore
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

---

# Sample Dataset

| Entity | Revenue | Cost | Satisfaction | Incidents |
|---------|--------:|-----:|-------------:|----------:|
| E001 | 42,000 | 30,000 | 92 | 0 |
| E002 | 68,000 | 52,000 | 78 | 1 |
| E003 | 51,000 | 50,000 | 65 | 2 |
| E004 | 83,000 | 90,000 | 48 | 3 |
| E005 | 36,000 | 25,000 | 85 | 1 |

---

# Business Modules

ORIEN can independently evaluate the following business functions:

- Finance
- Accounting
- Operations
- Human Resources
- Inventory
- Legal
- Marketing
- Public Relations
- Research & Development
- Management

Each module applies its own evaluation logic, and the results are interpreted by the AI to contribute to both **company-level** and **holding-level** decision-making processes.

---

# Company & Holding Intelligence

ORIEN performs decision intelligence at two different organizational levels.

## Company Level

Each company is analyzed independently through the complete decision pipeline, including:

- Data Validation
- Statistical Analysis
- Machine Learning
- Risk Assessment
- Department Evaluations
- Explainability
- AI Recommendations

## Holding Level

After individual company analyses are completed, ORIEN aggregates all company outputs to produce executive-level insights such as:

- Portfolio-wide risk assessment
- Cross-company comparison
- Strategic prioritization
- Executive recommendations
- Holding AI Report

---

# AI Decision Pipeline

The AI layer in ORIEN follows the steps below:

1. Receives processed Engine outputs.
2. Evaluates company risk analysis.
3. Combines department evaluations.
4. Aggregates holding-level findings.
5. Builds a unified AI Context.
6. Creates optimized prompts.
7. Sends the context to the selected AI provider.
8. Parses AI responses.
9. Produces executive-ready Markdown, PDF, JSON and TXT reports.

---

# Technology Stack

ORIEN brings together modern data analytics and artificial intelligence technologies within a modular architecture.

| Technology | Purpose |
|------------|---------|
| Python | Core programming language |
| Pandas | Data processing |
| NumPy | Numerical computing |
| Scikit-learn | Machine learning |
| Joblib | Model persistence |
| Groq API | AI integration |
| Microsoft AI Foundry | Enterprise AI integration readiness |
| Azure | Cloud deployment readiness |
| Microsoft Fabric | Data platform integration readiness |
| Microsoft Copilot | AI-assisted workflow readiness |


---

# Example Output

Example analysis generated by ORIEN:

```text
===========================================================
                 ORIEN EXECUTIVE ANALYSIS REPORT
===========================================================

Portfolio Risk Level : MEDIUM
Companies Analyzed   : 11
Departments Evaluated: 10

Risk Distribution
-----------------
LOW       : 3
MEDIUM    : 5
HIGH      : 2
CRITICAL  : 1

Company Summary
---------------
• Company A : Medium Risk
• Company B : High Risk
• Company C : Low Risk
...

Department Highlights
---------------------
Finance              : Stable
Accounting           : Stable
Operations           : High Attention
Human Resources      : Normal
Inventory            : Moderate
Legal                : Stable
Marketing            : Moderate
Public Relations     : Stable
Research & Development : Moderate
Management           : Executive Review

AI Executive Summary
--------------------
The holding demonstrates generally stable operational performance.
Several companies require closer operational monitoring due to elevated
risk scores. Overall financial indicators remain healthy, while operational
and customer-related metrics should be prioritized to reduce future risk.

Strategic Recommendations
-------------------------
• Prioritize companies with High and Critical risk.
• Improve operational efficiency.
• Increase customer satisfaction initiatives.
• Continue monitoring financial performance.
• Review resource allocation across the portfolio.

===========================================================
```

---

# Outputs

After the analysis is completed, ORIEN generates:

- Data validation results
- Statistical analysis
- Machine learning predictions
- Risk assessments
- Explainability results
- Department evaluations
- Company AI Reports
- Holding AI Report
- Executive recommendations
- Markdown report
- PDF report
- JSON report
- TXT report
- Trained machine learning model (.pkl)

Generated reports are stored in the **reports/** directory, while trained machine learning models are stored in the **models/** directory.

---

# Design Principles

ORIEN is built around the following core principles:

- Modularity
- Scalability
- Explainability
- Maintainability
- Reusability
- Industry-independent architecture
- Enterprise-ready system design
- AI-first development philosophy
- Clean and readable code

---

# Roadmap

## Completed

- Modular project architecture
- Data validation system
- Data preprocessing
- Statistical analysis engine
- Machine learning integration
- Risk assessment engine
- Decision engine
- Explainability engine
- Department-specific business evaluations
- Company-level AI analysis
- Holding-level portfolio analysis
- Executive AI reporting
- AI Context Builder
- Prompt Builder
- Response Parser
- Report Writer
- Groq integration
- Model persistence
- Markdown report generation
- PDF report generation
- JSON report generation
- TXT report generation
- Microsoft AI Foundry-ready architecture

---

## Planned

- Azure Cloud deployment
- Microsoft Fabric integration
- Microsoft Copilot workflows
- Web-based user interface
- REST API
- Real-time data sources
- Interactive dashboards
- Automated model retraining
- Multi-agent architecture
- Expanded support for additional AI providers

---

# Installation

Clone the repository:

```bash
git clone https://github.com/basakerdem-o/ORIEN.git
```

Navigate to the project directory:

```bash
cd ORIEN
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file and add the required API credentials.

Run the project:

```bash
python main.py
```

---

# Future Improvements

Planned future enhancements include:

- Enterprise Azure deployment
- Microsoft Fabric integration
- Microsoft Copilot integration
- Interactive executive dashboards
- Web-based management interface
- Real-time streaming data
- Automated model retraining
- Multi-agent AI architecture
- Expanded machine learning capabilities
- Integration with additional AI providers

---

# License

This project is currently proprietary. All rights reserved.

---

> *ORIEN is more than a data analysis tool. It is a modular Enterprise Decision Intelligence Platform designed to transform structured data into explainable, actionable, and AI-supported business decisions for both individual companies and enterprise-scale holding structures.*