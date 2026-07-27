"""
ORIEN AI Prompt Builder Module

Builds compact, evidence-based executive prompts for
company-level and holding-level ORIEN reports.

Author: Başak Erdem
Project: ORIEN
"""

import json
from typing import Any


SUPPORTED_LANGUAGES = {
    "en",
    "tr",
}


def normalize_language(
    language: str,
) -> str:
    """
    Normalize and validate the requested report language.
    """

    normalized_language = str(
        language
    ).strip().lower()

    if normalized_language not in SUPPORTED_LANGUAGES:
        raise ValueError(
            "language must be either 'en' or 'tr'."
        )

    return normalized_language


def _build_language_instruction(
    language: str,
) -> str:
    """
    Build the output-language instruction used by ORIEN prompts.
    """

    if language == "tr":
        return """
OUTPUT LANGUAGE: TURKISH

Write the complete report in professional Turkish.

Use exactly these Turkish section titles:

# Yönetici Özeti
# Portföy ve Şirket Bulguları
# Önemli Departman Bulguları
# Departmanlar Arası ve Şirketler Arası Analiz
# Karar Uyumu
# Stratejik Öneriler
# Kaynak Tahsisi Öncelikleri
# İleriye Dönük Risk Koşulları
# Yönetici Kararı

Use exactly these Turkish subsection titles when applicable:

## Doğrulanmış Önemli Zayıflıklar
## Doğrulanmış Önemli Güçlü Yönler
## Tekrarlanan Holding Geneli İzleme Öncelikleri
## Şirkete Özgü İstisnalar
## Doğrulama Gerektiren Veri Boşlukları
## Doğrulanmamış Alanlar
## Acil Dikkat
## Yapılandırılmış İnceleme
## Rutin İzleme
## Yönetici Açıklaması

Keep deterministic Python field values exactly as supplied.
Do not translate company names, identifiers, status codes,
risk classes, or responsible_management_level values.
""".strip()

    return """
OUTPUT LANGUAGE: ENGLISH

Write the complete report in professional English.

Use exactly the English section and subsection titles
specified in this prompt.

Keep deterministic Python field values exactly as supplied.
Do not translate company names, identifiers, status codes,
risk classes, or responsible_management_level values.
""".strip()



def _serialize_context(
    value: dict[str, Any] | None,
) -> str:
    """
    Convert ORIEN context into compact JSON.
    """

    if value is None:
        return "Not provided."

    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            separators=(",", ":"),
            default=str,
        )
    except (TypeError, ValueError):
        return str(value)


def build_prompt(
    engine_results: dict[str, Any],
    business_results: dict[str, Any],
    holding_results: dict[str, Any] | None = None,
    language: str = "en",
) -> str:
    """
    Build the final ORIEN executive-analysis prompt.
    """

    if not isinstance(engine_results, dict):
        raise TypeError(
            "engine_results must be a dictionary."
        )

    if not isinstance(business_results, dict):
        raise TypeError(
            "business_results must be a dictionary."
        )

    if (
        holding_results is not None
        and not isinstance(holding_results, dict)
    ):
        raise TypeError(
            "holding_results must be a dictionary or None."
        )

    normalized_language = normalize_language(
        language
    )

    language_instruction = (
        _build_language_instruction(
            normalized_language
        )
    )

    analysis_scope = (
        "HOLDING"
        if holding_results is not None
        else "COMPANY"
    )

    engine_context = _serialize_context(
        engine_results
    )

    business_context = _serialize_context(
        business_results
    )

    holding_context = _serialize_context(
        holding_results
    )

    print("\n" + "=" * 60)
    print("ORIEN AI CONTEXT SIZE ANALYSIS")
    print("=" * 60)
    print(
        f"Analysis scope: {analysis_scope}"
    )
    print(
        f"Report language: "
        f"{normalized_language.upper()}"
    )
    print(
        f"Engine context: {len(engine_context)} characters"
    )
    print(
        f"Business context: {len(business_context)} characters"
    )
    print(
        f"Holding context: {len(holding_context)} characters"
    )
    print(
        "Total context: "
        f"{len(engine_context) + len(business_context) + len(holding_context)} "
        "characters"
    )
    print("=" * 60)

    prompt = f"""
You are ORIEN, an AI-powered Enterprise Decision Support System.

ANALYSIS SCOPE: {analysis_scope}

{language_instruction}

Create a concise executive report using only the supplied data.

DECISION AUTHORITY

Python-generated fields are authoritative. Use them exactly and
do not recalculate, override, reinterpret, generalize, soften,
strengthen, or contradict them:

- portfolio_decision
- portfolio_decision_support
- absolute_risk_classification
- relative_rank
- relative_position
- average_comparison
- review_priority
- immediate_executive_action
- responsible_management_level
- immediate_attention_companies
- structured_review_companies
- routine_monitoring_companies
- department_evidence

If a deterministic Python decision exists, never replace or
override it.

Your role is to explain the supplied enterprise decisions,
not to generate new ones.

A company with the highest relative portfolio score is not
automatically HIGH risk. Preserve its supplied absolute risk class.

A MONITOR status means monitoring priority, not confirmed weakness,
failure, or instability.

Do not infer department strength from a low company-level score.

EVIDENCE RULES

- Identify yourself only as ORIEN.
- Use a professional executive tone.
- Use only supplied companies, departments, facts, and indicators.
- Do not invent causes, benchmarks, thresholds, metrics, conflicts,
  scenarios, departments, relationships, or outcomes.
- Treat correlations as associations, not causation.
- Treat missing or limited information as a data gap.
- State when evidence is insufficient.
- Avoid repeating the same wording for every company.
- Explain common department patterns once at holding level.
- Do not invent company-specific findings merely to create variety.
- Copy responsible_management_level exactly.
- If a required decision field is absent, write "Not provided."
- Do not describe score differences as statistically or materially
  significant unless a supplied threshold explicitly confirms
  significance.
- Do not claim that recommendations will reduce risk, improve
  performance, identify improvement areas, prevent future issues,
  or produce financial benefits unless those outcomes are directly
  supported by supplied evidence.
- Expected Business Value must describe governance, monitoring,
  validation, visibility, prioritization, or decision-support value
  only.
- Request additional information only for documented data gaps
  contained in the supplied context.

Allowed departments:

Finance, Accounting, Operations, Human Resources, Inventory,
Legal, Marketing, Public Relations, Research & Development,
Management.

INPUT DATA

ENGINE RESULTS
{engine_context}

BUSINESS RESULTS
{business_context}

HOLDING RESULTS
{holding_context}

Generate exactly these sections.

# Executive Summary

For HOLDING scope report:

- Number of companies
- Overall holding risk level
- Holding average risk score
- Highest and lowest relative-risk companies and scores
- Portfolio score spread
- Absolute risk-class distribution across companies
- Variation within the shared absolute risk category
- Main holding-wide monitoring priority
- Whether a company-specific exception is confirmed
- Whether immediate executive action is required
- Responsible management level
- Management significance

Always describe the highest company as a relative portfolio
position unless its absolute class is explicitly HIGH.

For COMPANY scope summarize overall risk, main evidence,
monitoring priority, data gap, required attention, and significance.

# Portfolio and Company Findings

For HOLDING scope create one concise subsection per company with:

- Absolute Risk Classification
- Average Risk Score
- Relative Portfolio Position
- Relative Rank
- Difference from Holding Average
- Comparison with Holding Average
- Review Priority
- Immediate Executive Action
- Main Supported Evidence
- Most Relevant Department Evidence
- Responsible Management Level
- Next Management Action

Copy supplied decision values exactly.

Never replace absolute_risk_classification with relative_position.

The highest relative-risk company may still have an absolute
classification of LOW or MEDIUM.

Use the supplied responsible_management_level exactly.

When no distinct department exception exists, state:

"No distinct company-specific department exception is confirmed."

Use these action rules:

- Immediate Attention: explain supplied HIGH, CRITICAL,
  action-required, or high-priority evidence.
- Structured Review: review above-average indicators at the next
  scheduled management review.
- Routine Monitoring: preserve controls and review during the next
  normal reporting cycle.

Then summarize supplied:

- Highest and lowest relative-risk companies
- Companies above and below holding average
- Immediate Attention companies
- Structured Review companies
- Routine Monitoring companies
- Material portfolio variation

For COMPANY scope state that portfolio comparison is not applicable.

# Material Department Findings

Use these subsections:

## Confirmed Material Weaknesses

## Confirmed Material Strengths

## Repeated Holding-Wide Monitoring Priorities

## Company-Specific Exceptions

## Data Gaps Requiring Validation

Only report confirmed department-level evidence.

If no weakness, strength, or exception is supported, state that
none is confirmed.

Describe repeated MONITOR statuses only as monitoring priorities.

Management is the governance layer.

Do not classify Management itself as a monitored department unless
explicitly supplied as department evidence.

For each supported finding state:

- Scope
- Department or Data Area
- Evidence
- Business Significance
- Required Management Response

# Cross-Department and Cross-Company Analysis

Discuss only supported:

- Company score differences
- Absolute risk versus relative position
- Difference from holding average
- Repeated department statuses
- Supplied indicator associations
- Company versus Holding Management responsibilities

Do not describe score differences as significant, material,
substantial, or critical unless the supplied context explicitly
defines such thresholds.

Do not infer shared customers, suppliers, employees, systems,
assets, funding, or causes.

List important unanswered questions under:

## Unconfirmed Areas

For each state why evidence is insufficient and what additional
supplied data category would be required.

Only mention data categories already referenced by the supplied
context.

Do not invent financial, operational, regulatory, customer,
supplier, market, or other data requirements.

# Decision Alignment

Check whether these supplied decisions agree:

- Absolute risk classification
- Review priority
- Immediate executive action
- Resource-allocation category
- Responsible management level

Do not invent a conflict.

If aligned, state why.

# Strategic Recommendations

Provide 5 ranked recommendations.

For each include:

- Rank
- Priority Level
- Recommended Action
- Evidence and Rationale
- Expected Business Value
- Time Horizon
- Relevant Companies
- Relevant Departments
- Responsible Management Level
- Monitoring Indicator

Use only supplied indicators.

Expected Business Value must remain evidence-based.

Do not promise lower risk scores, improved performance,
cost savings, revenue growth, efficiency gains, or future
improvements unless explicitly supported by supplied evidence.

Include recommendations for:

- Highest relative-risk company
- Structured Review companies
- Routine Monitoring companies
- Repeated holding-wide monitoring priority
- Documented data gap

Do not invent budgets, hiring, transfers, software,
committees, restructuring, departments, policies, or metrics.

# Resource Allocation Priorities

For HOLDING scope reproduce supplied classifications exactly:

## Immediate Attention

## Structured Review

## Routine Monitoring

Do not move companies between categories.

Reproduce the supplied company lists exactly.

If Immediate Attention is empty, state:

"No company currently requires Immediate Attention based on the
supplied decision rules."

For each category explain evidence, management responsibility,
and review timing.

# Forward-Looking Risk Conditions

Provide up to 3 conditions using only supplied indicators, such as:

- Average risk score increases
- Action-required or high-priority cases emerge
- Risk distribution shifts toward HIGH or CRITICAL
- Repeated MONITOR statuses continue
- Data gaps remain unvalidated

For each state:

- Condition
- Current Evidence
- Affected Companies
- Affected Departments
- Early Warning Indicator
- Management Response
- Responsible Management Level

Do not invent external market, regulatory, compliance,
technology, customer, supplier, or economic scenarios.

# Executive Decision

Include:

- Analysis Scope
- Overall Risk Level
- Priority Level
- Immediate Executive Action
- Primary Management Priority
- Highest Relative-Risk Company
- Primary Holding-Wide Monitoring Priority
- Responsible Management Level
- Recommended Review Period
- Evidence
- Reasoning

Use supplied decisions exactly.

Do not infer any additional executive conclusion beyond the
supplied evidence.

## Executive Statement

Address senior management directly and summarize the current
position, closest relative review priority, holding-wide monitoring
priority, responsible management level, and approach until the
next review.

Finish exactly with:

Prepared by:

ORIEN AI Enterprise Decision Support System
"""

    final_prompt = prompt.strip()

    print(
        f"Instruction text: "
        f"{len(final_prompt) - len(engine_context) - len(business_context) - len(holding_context)} "
        "characters"
    )
    print(
        f"Final AI prompt: {len(final_prompt)} characters"
    )
    print(
        f"Approximate tokens: {len(final_prompt) // 4}"
    )
    print("=" * 60 + "\n")

    return final_prompt


# ---------------------------------------------------------
# SPLIT PROMPT BUILDERS
# ---------------------------------------------------------

_SECTION_INTRO_MARKER = "Generate exactly these sections."
_DECISION_SECTION_MARKER = "# Strategic Recommendations"


def _split_prompt_sections(
    full_prompt: str,
) -> tuple[str, str, str]:
    """
    Split a complete ORIEN prompt into shared, analysis,
    and decision instruction sections.
    """

    if _SECTION_INTRO_MARKER not in full_prompt:
        raise ValueError(
            "Prompt section marker could not be found."
        )

    if _DECISION_SECTION_MARKER not in full_prompt:
        raise ValueError(
            "Decision section marker could not be found."
        )

    shared_context, all_sections = full_prompt.split(
        _SECTION_INTRO_MARKER,
        1,
    )

    analysis_sections, decision_sections = (
        all_sections.split(
            _DECISION_SECTION_MARKER,
            1,
        )
    )

    return (
        shared_context.rstrip(),
        analysis_sections.strip(),
        decision_sections.strip(),
    )


def build_prompts(
    analysis_engine_results: dict[str, Any],
    analysis_business_results: dict[str, Any],
    analysis_holding_results: dict[str, Any] | None,
    decision_engine_results: dict[str, Any],
    decision_business_results: dict[str, Any],
    decision_holding_results: dict[str, Any] | None,
    language: str = "en",
) -> tuple[str, str]:
    """
    Build separate evidence-analysis and executive-decision prompts.

    Returns:
        tuple[str, str]:
            Analysis prompt and decision prompt.
    """

    normalized_language = normalize_language(
        language
    )

    analysis_full_prompt = build_prompt(
        engine_results=analysis_engine_results,
        business_results=analysis_business_results,
        holding_results=analysis_holding_results,
        language=normalized_language,
    )

    decision_full_prompt = build_prompt(
        engine_results=decision_engine_results,
        business_results=decision_business_results,
        holding_results=decision_holding_results,
        language=normalized_language,
    )

    (
        analysis_shared_context,
        analysis_sections,
        _,
    ) = _split_prompt_sections(
        analysis_full_prompt
    )

    (
        decision_shared_context,
        _,
        decision_sections,
    ) = _split_prompt_sections(
        decision_full_prompt
    )

    analysis_scope = (
        "HOLDING"
        if analysis_holding_results is not None
        else "COMPANY"
    )

    decision_scope = (
        "HOLDING"
        if decision_holding_results is not None
        else "COMPANY"
    )

    if analysis_scope != decision_scope:
        raise ValueError(
            "Analysis and decision scopes must match."
        )

    analysis_prompt = (
        analysis_shared_context
        + "\n\n"
        + _SECTION_INTRO_MARKER
        + "\n\n"
        + analysis_sections
    ).strip()

    decision_prompt = (
        decision_shared_context
        + "\n\n"
        + _SECTION_INTRO_MARKER
        + "\n\n"
        + _DECISION_SECTION_MARKER
        + "\n\n"
        + decision_sections
    ).strip()

    if not analysis_prompt:
        raise ValueError(
            "Analysis prompt could not be generated."
        )

    if not decision_prompt:
        raise ValueError(
            "Decision prompt could not be generated."
        )

    print("\n" + "=" * 60)
    print("ORIEN SPLIT PROMPT SUMMARY")
    print("=" * 60)
    print(
        f"Report language: "
        f"{normalized_language.upper()}"
    )
    print(
        f"Analysis prompt: {len(analysis_prompt)} characters"
    )
    print(
        f"Decision prompt: {len(decision_prompt)} characters"
    )
    print(
        "Combined prompt size: "
        f"{len(analysis_prompt) + len(decision_prompt)} "
        "characters"
    )
    print("=" * 60 + "\n")

    return (
        analysis_prompt,
        decision_prompt,
    )