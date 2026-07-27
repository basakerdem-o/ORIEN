"""
ORIEN AI Executive Context Builder Module

Prepares compact Engine, Business, and Holding contexts
for AI reporting.

Holding-level portfolio classifications are calculated
deterministically in Python so the AI explains decisions
instead of inventing them.

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any


MAX_TEXT_LENGTH = 180
MAX_LIST_ITEMS = 12
MAX_DICT_ITEMS = 30
MAX_RECURSION_DEPTH = 6


# ---------------------------------------------------------
# GENERAL COMPACTION
# ---------------------------------------------------------

def _to_python_value(
    value: Any,
) -> Any:
    """
    Convert NumPy-like scalar values into
    standard Python scalar values.
    """

    if hasattr(value, "item"):
        try:
            return value.item()
        except (
            TypeError,
            ValueError,
            AttributeError,
        ):
            return value

    return value


def _compact_text(
    value: str,
    max_length: int = MAX_TEXT_LENGTH,
) -> str:
    """
    Shorten long text values before prompt generation.
    """

    cleaned_text = value.strip()

    if len(cleaned_text) <= max_length:
        return cleaned_text

    return (
        cleaned_text[:max_length].rstrip()
        + "..."
    )


def _is_dataframe_like(
    value: Any,
) -> bool:
    """
    Detect DataFrame-like objects without importing pandas.
    """

    return (
        hasattr(value, "columns")
        and hasattr(value, "shape")
        and hasattr(value, "to_dict")
    )


def _is_series_like(
    value: Any,
) -> bool:
    """
    Detect Series-like objects without importing pandas.
    """

    return (
        hasattr(value, "index")
        and hasattr(value, "dtype")
        and hasattr(value, "to_list")
    )


def _compact_value(
    value: Any,
    current_depth: int = 0,
) -> Any:
    """
    Recursively compact values for safe AI context use.
    """

    if current_depth > MAX_RECURSION_DEPTH:
        return "[Nested content omitted]"

    value = _to_python_value(value)

    if value is None:
        return None

    if isinstance(
        value,
        (
            bool,
            int,
            float,
        ),
    ):
        return value

    if isinstance(value, str):
        return _compact_text(value)

    if _is_dataframe_like(value):
        return {
            "object_type": "DataFrame",
            "row_count": int(value.shape[0]),
            "column_count": int(value.shape[1]),
            "columns": [
                str(column)
                for column in list(value.columns)[:15]
            ],
        }

    if _is_series_like(value):
        return {
            "object_type": "Series",
            "item_count": int(len(value)),
        }

    if isinstance(value, dict):
        compact_dictionary: dict[str, Any] = {}

        for index, (
            key,
            nested_value,
        ) in enumerate(value.items()):
            if index >= MAX_DICT_ITEMS:
                compact_dictionary["_omitted_items"] = (
                    len(value)
                    - MAX_DICT_ITEMS
                )
                break

            normalized_key = str(key)

            excluded_key_fragments = (
                "processed_data",
                "raw_data",
                "dataframe",
                "model_object",
                "trained_model",
                "predictions",
                "feature_matrix",
                "correlation_matrix",
                "explanation_result",
                "decision_result",
                "risk_result",
                "model_result",
            )

            if any(
                fragment in normalized_key.lower()
                for fragment in excluded_key_fragments
            ):
                continue

            compact_nested_value = _compact_value(
                nested_value,
                current_depth=current_depth + 1,
            )

            if compact_nested_value not in (
                None,
                "",
                [],
                {},
            ):
                compact_dictionary[
                    normalized_key
                ] = compact_nested_value

        return compact_dictionary

    if isinstance(
        value,
        (
            list,
            tuple,
            set,
        ),
    ):
        value_list = list(value)

        compact_list = [
            _compact_value(
                item,
                current_depth=current_depth + 1,
            )
            for item in value_list[:MAX_LIST_ITEMS]
        ]

        compact_list = [
            item
            for item in compact_list
            if item not in (
                None,
                "",
                [],
                {},
            )
        ]

        if len(value_list) > MAX_LIST_ITEMS:
            compact_list.append(
                {
                    "_omitted_items": (
                        len(value_list)
                        - MAX_LIST_ITEMS
                    )
                }
            )

        return compact_list

    return _compact_text(
        str(value),
        max_length=120,
    )


# ---------------------------------------------------------
# SAFE VALUE EXTRACTION
# ---------------------------------------------------------

def _safe_float(
    value: Any,
) -> float | None:
    """
    Convert a value to float when possible.
    """

    value = _to_python_value(value)

    if isinstance(value, bool):
        return None

    try:
        return float(value)
    except (
        TypeError,
        ValueError,
    ):
        return None


def _safe_int(
    value: Any,
    default: int = 0,
) -> int:
    """
    Convert a value to integer when possible.
    """

    numeric_value = _safe_float(value)

    if numeric_value is None:
        return default

    return int(numeric_value)


def _first_available(
    source: dict[str, Any],
    keys: tuple[str, ...],
) -> Any:
    """
    Return the first available non-empty value.
    """

    for key in keys:
        value = source.get(key)

        if value not in (
            None,
            "",
            [],
            {},
        ):
            return value

    return None




def _get_mapping_value_case_insensitive(
    source: dict[str, Any],
    keys: tuple[str, ...],
) -> Any:
    """
    Return the first non-empty dictionary value whose key matches
    one of the requested keys, ignoring case, spaces, underscores,
    hyphens, and ampersands.
    """

    if not isinstance(source, dict):
        return None

    def normalize_key(value: Any) -> str:
        return (
            str(value)
            .strip()
            .lower()
            .replace("&", "and")
            .replace("_", "")
            .replace("-", "")
            .replace(" ", "")
        )

    normalized_source = {
        normalize_key(key): value
        for key, value in source.items()
    }

    for key in keys:
        value = normalized_source.get(
            normalize_key(key)
        )

        if value not in (
            None,
            "",
            [],
            {},
        ):
            return value

    return None


def _normalize_text(
    value: Any,
) -> str:
    """
    Normalize a value for case-insensitive comparisons.
    """

    if value is None:
        return ""

    return str(value).strip().upper()


# ---------------------------------------------------------
# COMPANY EXTRACTION
# ---------------------------------------------------------

def _get_company_name(
    company: dict[str, Any],
    fallback_name: str,
) -> str:
    """
    Extract a company name from a compact company context.
    """

    company_name = _first_available(
        company,
        (
            "company_name",
            "name",
            "company",
            "entity_name",
        ),
    )

    if company_name is None:
        return fallback_name

    return str(company_name)


def _get_engine_section(
    company: dict[str, Any],
) -> dict[str, Any]:
    """
    Extract company Engine results.
    """

    engine_section = _first_available(
        company,
        (
            "engine_results",
            "engine_summary",
            "engine",
        ),
    )

    if isinstance(engine_section, dict):
        return engine_section

    return {}


def _get_business_section(
    company: dict[str, Any],
) -> dict[str, Any]:
    """
    Extract company Business results.
    """

    business_section = _first_available(
        company,
        (
            "business_results",
            "business_summary",
            "departments",
            "department_results",
        ),
    )

    if isinstance(business_section, dict):
        return business_section

    return {}


def _get_average_risk_score(
    company: dict[str, Any],
) -> float | None:
    """
    Extract the average company risk score.
    """

    engine_section = _get_engine_section(company)

    value = _first_available(
        engine_section,
        (
            "average_risk_score",
            "average_risk",
            "overall_risk_score",
            "risk_score",
        ),
    )

    if value is None:
        value = _first_available(
            company,
            (
                "average_risk_score",
                "average_risk",
                "overall_risk_score",
                "risk_score",
            ),
        )

    return _safe_float(value)


def _get_risk_distribution(
    company: dict[str, Any],
) -> dict[str, int]:
    """
    Extract the company risk distribution.
    """

    engine_section = _get_engine_section(company)

    distribution = _first_available(
        engine_section,
        (
            "risk_distribution",
            "risk_levels",
        ),
    )

    if not isinstance(distribution, dict):
        distribution = _first_available(
            company,
            (
                "risk_distribution",
                "risk_levels",
            ),
        )

    if not isinstance(distribution, dict):
        return {}

    return {
        str(key).upper(): _safe_int(value)
        for key, value in distribution.items()
    }


def _get_case_count(
    company: dict[str, Any],
    keys: tuple[str, ...],
) -> int:
    """
    Extract a case count from company or Engine results.
    """

    engine_section = _get_engine_section(company)

    value = _first_available(
        engine_section,
        keys,
    )

    if value is None:
        value = _first_available(
            company,
            keys,
        )

    return _safe_int(value)


def _get_absolute_risk_level(
    company: dict[str, Any],
) -> str:
    """
    Extract the company's absolute categorical risk level.

    Priority:
    1. Explicit Management/Business risk classification
    2. Explicit company-level risk classification
    3. Explicit Engine risk classification
    4. Highest populated category in the risk distribution

    Relative portfolio rank is never used as an absolute risk class.
    """

    business_section = _get_business_section(company)

    management_section = (
        _get_mapping_value_case_insensitive(
            business_section,
            (
                "Management",
                "management",
                "management_evaluation",
                "management_results",
            ),
        )
    )

    if not isinstance(management_section, dict):
        management_section = {}

    candidate_sources = (
        management_section,
        company,
        _get_engine_section(company),
    )

    candidate_keys = (
        "absolute_risk_classification",
        "absolute_risk_level",
        "risk_level",
        "overall_risk_level",
        "management_risk_level",
        "holding_risk_level",
        "portfolio_risk_level",
    )

    for source in candidate_sources:
        candidate = _get_mapping_value_case_insensitive(
            source,
            candidate_keys,
        )

        normalized_candidate = _normalize_text(
            candidate
        )

        if normalized_candidate in {
            "LOW",
            "MEDIUM",
            "HIGH",
            "CRITICAL",
        }:
            return normalized_candidate

    distribution = _get_risk_distribution(company)

    for risk_level in (
        "CRITICAL",
        "HIGH",
        "MEDIUM",
        "LOW",
    ):
        if _safe_int(
            distribution.get(risk_level),
            default=0,
        ) > 0:
            return risk_level

    return "UNKNOWN"


def _get_responsible_management_level(
    company: dict[str, Any],
    review_priority: str,
) -> str:
    """
    Extract or deterministically assign the management level
    responsible for a company-level portfolio decision.
    """

    business_section = _get_business_section(company)

    management_section = (
        _get_mapping_value_case_insensitive(
            business_section,
            (
                "Management",
                "management",
                "management_evaluation",
                "management_results",
            ),
        )
    )

    if not isinstance(management_section, dict):
        management_section = {}

    candidate_sources = (
        management_section,
        company,
        _get_engine_section(company),
    )

    candidate_keys = (
        "responsible_management_level",
        "management_level",
        "responsible_level",
        "decision_owner",
        "management_owner",
        "responsible_management",
    )

    for source in candidate_sources:
        candidate = _get_mapping_value_case_insensitive(
            source,
            candidate_keys,
        )

        if candidate not in (
            None,
            "",
            [],
            {},
        ):
            return str(candidate).strip()

    if review_priority == "Immediate Attention":
        return "Holding Management"

    return "Company Management"


# ---------------------------------------------------------
# DEPARTMENT INTERPRETATION
# ---------------------------------------------------------

def _normalize_department_name(
    department_name: str,
) -> str:
    """
    Convert department names into consistent labels.
    """

    normalized_name = (
        department_name
        .replace("_", " ")
        .replace("-", " ")
        .strip()
        .lower()
    )

    department_aliases = {
        "finance": "Finance",
        "accounting": "Accounting",
        "operations": "Operations",
        "hr": "Human Resources",
        "human resources": "Human Resources",
        "inventory": "Inventory",
        "legal": "Legal",
        "marketing": "Marketing",
        "public relations": "Public Relations",
        "research development": (
            "Research & Development"
        ),
        "research and development": (
            "Research & Development"
        ),
        "r&d": "Research & Development",
        "management": "Management",
    }

    return department_aliases.get(
        normalized_name,
        department_name,
    )


def _collect_department_evidence(
    companies: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Build deterministic holding-wide department evidence.

    MONITOR is treated as a monitoring priority,
    not as proof of weakness or instability.
    """

    department_statuses: dict[
        str,
        list[str],
    ] = {}

    data_gap_departments: set[str] = set()

    data_gap_phrases = (
        "LIMITED",
        "INSUFFICIENT",
        "NOT AVAILABLE",
        "NO DATA",
        "DATA IS LIMITED",
        "SPECIFIC DATA IS LIMITED",
    )

    for company in companies:
        business_section = _get_business_section(
            company
        )

        for (
            department_name,
            department_result,
        ) in business_section.items():
            normalized_department = (
                _normalize_department_name(
                    str(department_name)
                )
            )

            if isinstance(
                department_result,
                dict,
            ):
                status_value = _first_available(
                    department_result,
                    (
                        "status",
                        "risk_level",
                        "department_status",
                        "operational_status",
                        "hr_status",
                        "accounting_status",
                        "message",
                        "summary",
                        "interpretation",
                    ),
                )

                searchable_text = " ".join(
                    str(value)
                    for value
                    in department_result.values()
                    if isinstance(
                        value,
                        (
                            str,
                            int,
                            float,
                        ),
                    )
                )
            else:
                status_value = department_result
                searchable_text = str(
                    department_result
                )

            normalized_status = _normalize_text(
                status_value
            )

            if normalized_status:
                department_statuses.setdefault(
                    normalized_department,
                    [],
                ).append(
                    normalized_status
                )

            normalized_searchable_text = (
                searchable_text.upper()
            )

            if any(
                phrase
                in normalized_searchable_text
                for phrase in data_gap_phrases
            ):
                data_gap_departments.add(
                    normalized_department
                )

    repeated_monitoring_priorities: list[
        dict[str, Any]
    ] = []

    company_count = len(companies)

    for (
        department,
        statuses,
    ) in department_statuses.items():
        monitor_count = sum(
            1
            for status in statuses
            if "MONITOR" in status
        )

        if (
            company_count > 0
            and monitor_count
            == company_count
        ):
            repeated_monitoring_priorities.append(
                {
                    "department": department,
                    "classification": (
                        "Repeated Monitoring Priority"
                    ),
                    "companies_affected": (
                        monitor_count
                    ),
                    "interpretation": (
                        "Requires monitoring; this is "
                        "not confirmed weakness or "
                        "instability."
                    ),
                }
            )

    return {
        "confirmed_material_strengths": [],
        "confirmed_material_weaknesses": [],
        "repeated_monitoring_priorities": (
            repeated_monitoring_priorities
        ),
        "data_gaps_requiring_validation": sorted(
            data_gap_departments
        ),
        "interpretation_rules": {
            "monitor_status": (
                "Monitoring priority only; not proof "
                "of weakness, instability, or poor "
                "performance."
            ),
            "low_company_score": (
                "A low company-level risk score does "
                "not prove department-level strength."
            ),
        },
    }


# ---------------------------------------------------------
# PORTFOLIO DECISION SUPPORT
# ---------------------------------------------------------

def _extract_companies(
    holding_context: dict[str, Any],
) -> tuple[
    list[dict[str, Any]],
    str | None,
]:
    """
    Extract company contexts from either a list or dictionary.
    """

    companies_value = _first_available(
        holding_context,
        (
            "companies",
            "company_results",
            "company_contexts",
        ),
    )

    if isinstance(
        companies_value,
        list,
    ):
        companies = [
            company
            for company in companies_value
            if isinstance(company, dict)
        ]

        return companies, "list"

    if isinstance(
        companies_value,
        dict,
    ):
        companies: list[dict[str, Any]] = []

        for (
            company_key,
            company_value,
        ) in companies_value.items():
            if not isinstance(
                company_value,
                dict,
            ):
                continue

            copied_company = dict(
                company_value
            )

            copied_company.setdefault(
                "company_name",
                str(company_key),
            )

            companies.append(
                copied_company
            )

        return companies, "dictionary"

    return [], None


def _relative_position(
    rank: int,
    total_companies: int,
) -> str:
    """
    Convert numerical rank into a portfolio position.
    """

    if total_companies <= 1:
        return "Only company in portfolio"

    if rank == 1:
        return "Highest relative risk"

    if rank == total_companies:
        return "Lowest relative risk"

    upper_boundary = max(
        2,
        round(total_companies / 3),
    )

    lower_boundary = (
        total_companies
        - upper_boundary
        + 1
    )

    if rank <= upper_boundary:
        return "Upper portfolio range"

    if rank >= lower_boundary:
        return "Lower portfolio range"

    return "Middle portfolio range"


def _determine_review_priority(
    absolute_risk_level: str,
    average_risk_score: float,
    holding_average: float,
    high_priority_cases: int,
    action_required_cases: int,
) -> tuple[str, str]:
    """
    Determine review priority and executive action.

    Immediate Attention is only permitted when supported
    by explicit high/critical risk or action-required data.
    """

    if (
        absolute_risk_level
        in {
            "HIGH",
            "CRITICAL",
        }
        or action_required_cases > 0
        or high_priority_cases > 0
    ):
        return (
            "Immediate Attention",
            "Required",
        )

    if average_risk_score > holding_average:
        return (
            "Structured Review",
            "Not Required",
        )

    return (
        "Routine Monitoring",
        "Not Required",
    )


def _build_department_summary(
    company: dict[str, Any],
) -> dict[str, Any]:
    """
    Build a compact, evidence-preserving department summary.

    Only decision-relevant status, evidence, recommendation,
    and data-gap fields are retained for AI reporting.
    """

    business_section = _get_business_section(company)

    if not business_section:
        return {}

    preferred_fields = (
        "status",
        "risk_level",
        "department_status",
        "operational_status",
        "hr_status",
        "accounting_status",
        "overall_risk_level",
        "average_risk_score",
        "average_risk",
        "message",
        "summary",
        "interpretation",
        "recommendation",
        "management_recommendation",
        "key_indicators",
        "data_limitations",
        "data_gap",
    )

    department_summary: dict[str, Any] = {}

    for department_name, department_result in business_section.items():
        normalized_department = _normalize_department_name(
            str(department_name)
        )

        if isinstance(department_result, dict):
            compact_result: dict[str, Any] = {}

            for field_name in preferred_fields:
                if field_name not in department_result:
                    continue

                compact_field_value = _compact_value(
                    department_result[field_name],
                    current_depth=1,
                )

                if compact_field_value not in (
                    None,
                    "",
                    [],
                    {},
                ):
                    compact_result[field_name] = (
                        compact_field_value
                    )

            if not compact_result:
                fallback_value = _first_available(
                    department_result,
                    (
                        "evaluation",
                        "result",
                        "decision",
                        "description",
                    ),
                )

                if fallback_value is not None:
                    compact_result["summary"] = _compact_value(
                        fallback_value,
                        current_depth=1,
                    )

            if compact_result:
                department_summary[normalized_department] = (
                    compact_result
                )

        else:
            compact_result = _compact_value(
                department_result,
                current_depth=1,
            )

            if compact_result not in (
                None,
                "",
                [],
                {},
            ):
                department_summary[normalized_department] = {
                    "summary": compact_result
                }

    return department_summary


def _build_ai_company_context(
    company: dict[str, Any],
    company_name: str,
    portfolio_decision: dict[str, Any],
) -> dict[str, Any]:
    """
    Build one compact company record for holding-level AI analysis.

    The source Engine and Business calculations remain unchanged.
    This function only removes duplicated payload fields before the
    final prompt is created.
    """

    engine_section = _get_engine_section(company)

    sector = _first_available(
        company,
        (
            "sector",
            "industry",
            "company_sector",
        ),
    )

    company_id = _first_available(
        company,
        (
            "company_id",
            "entity_id",
            "id",
        ),
    )

    record_count = _first_available(
        company,
        (
            "record_count",
            "records",
            "row_count",
        ),
    )

    department_count = _first_available(
        company,
        (
            "department_count",
            "departments_detected",
        ),
    )

    engine_summary: dict[str, Any] = {
        "risk_distribution": _get_risk_distribution(company),
        "high_priority_cases": _get_case_count(
            company,
            ("high_priority_cases",),
        ),
        "action_required_cases": _get_case_count(
            company,
            ("action_required_cases",),
        ),
    }

    engine_fields = (
        "main_supported_evidence",
        "main_evidence",
        "key_indicators",
        "decision_distribution",
        "average_customer_satisfaction",
        "total_incidents",
        "average_incidents",
        "total_revenue",
        "average_revenue",
        "total_operational_cost",
        "average_operational_cost",
    )

    for field_name in engine_fields:
        field_value = engine_section.get(field_name)

        if field_value in (None, "", [], {}):
            continue

        engine_summary[field_name] = _compact_value(
            field_value,
            current_depth=1,
        )

    company_context: dict[str, Any] = {
        "company_name": company_name,
        "portfolio_decision": portfolio_decision,
        "engine_summary": engine_summary,
        "department_summary": _build_department_summary(
            company
        ),
    }

    optional_metadata = {
        "company_id": company_id,
        "sector": sector,
        "record_count": record_count,
        "department_count": department_count,
    }

    for field_name, field_value in optional_metadata.items():
        if field_value not in (None, "", [], {}):
            company_context[field_name] = _compact_value(
                field_value,
                current_depth=1,
            )

    return company_context


def _enrich_holding_context(
    holding_context: dict[str, Any],
) -> dict[str, Any]:
    """
    Build a compact holding-level context with deterministic
    portfolio decisions and evidence-preserving company summaries.
    """

    companies, _ = _extract_companies(holding_context)

    if not companies:
        return holding_context

    scored_companies: list[
        tuple[dict[str, Any], float]
    ] = []

    for company in companies:
        score = _get_average_risk_score(company)

        if score is not None:
            scored_companies.append((company, score))

    if not scored_companies:
        return holding_context

    holding_average = round(
        sum(score for _, score in scored_companies)
        / len(scored_companies),
        2,
    )

    ranked_companies = sorted(
        scored_companies,
        key=lambda item: item[1],
        reverse=True,
    )

    total_companies = len(ranked_companies)
    ai_company_contexts: list[dict[str, Any]] = []

    above_average_companies: list[str] = []
    below_average_companies: list[str] = []
    structured_review_companies: list[str] = []
    routine_monitoring_companies: list[str] = []
    immediate_attention_companies: list[str] = []

    for rank, (company, score) in enumerate(
        ranked_companies,
        start=1,
    ):
        company_name = _get_company_name(
            company,
            fallback_name=f"Company {rank}",
        )

        absolute_risk_level = _get_absolute_risk_level(
            company
        )

        high_priority_cases = _get_case_count(
            company,
            ("high_priority_cases",),
        )

        action_required_cases = _get_case_count(
            company,
            ("action_required_cases",),
        )

        difference_from_average = round(
            score - holding_average,
            2,
        )

        if difference_from_average > 0:
            average_comparison = "Above holding average"
            above_average_companies.append(company_name)
        elif difference_from_average < 0:
            average_comparison = "Below holding average"
            below_average_companies.append(company_name)
        else:
            average_comparison = "Equal to holding average"

        review_priority, executive_action = (
            _determine_review_priority(
                absolute_risk_level=absolute_risk_level,
                average_risk_score=score,
                holding_average=holding_average,
                high_priority_cases=high_priority_cases,
                action_required_cases=action_required_cases,
            )
        )

        if review_priority == "Immediate Attention":
            immediate_attention_companies.append(company_name)
        elif review_priority == "Structured Review":
            structured_review_companies.append(company_name)
        else:
            routine_monitoring_companies.append(company_name)

        portfolio_decision = {
            "absolute_risk_classification": (
                absolute_risk_level
            ),
            "average_risk_score": round(score, 2),
            "holding_average_risk_score": holding_average,
            "difference_from_holding_average": (
                difference_from_average
            ),
            "average_comparison": average_comparison,
            "relative_rank": rank,
            "relative_position": _relative_position(
                rank,
                total_companies,
            ),
            "review_priority": review_priority,
            "resource_allocation_category": review_priority,
            "immediate_executive_action": executive_action,
            "responsible_management_level": (
                _get_responsible_management_level(
                    company=company,
                    review_priority=review_priority,
                )
            ),
        }

        ai_company_contexts.append(
            _build_ai_company_context(
                company=company,
                company_name=company_name,
                portfolio_decision=portfolio_decision,
            )
        )

    highest_company, highest_score = ranked_companies[0]
    lowest_company, lowest_score = ranked_companies[-1]

    department_evidence = _collect_department_evidence(
        companies
    )

    holding_metadata: dict[str, Any] = {}

    for field_name in (
        "holding_name",
        "portfolio_name",
        "overall_risk_level",
        "risk_level",
        "management_status",
        "management_recommendation",
        "company_count",
        "department_count",
    ):
        field_value = holding_context.get(field_name)

        if field_value not in (None, "", [], {}):
            holding_metadata[field_name] = _compact_value(
                field_value,
                current_depth=1,
            )

    compact_holding_context: dict[str, Any] = {
        **holding_metadata,
        "company_count": total_companies,
        "companies": ai_company_contexts,
        "portfolio_decision_support": {
            "holding_average_risk_score": holding_average,
            "responsible_management_level": "Holding Management",
            "resource_allocation_categories": {
                "immediate_attention": (
                    immediate_attention_companies
                ),
                "structured_review": (
                    structured_review_companies
                ),
                "routine_monitoring": (
                    routine_monitoring_companies
                ),
            },
            "highest_relative_risk_company": {
                "company_name": _get_company_name(
                    highest_company,
                    "Unknown company",
                ),
                "average_risk_score": round(
                    highest_score,
                    2,
                ),
                "interpretation": (
                    "Highest relative risk within the "
                    "supplied portfolio; not automatically "
                    "HIGH absolute risk."
                ),
            },
            "lowest_relative_risk_company": {
                "company_name": _get_company_name(
                    lowest_company,
                    "Unknown company",
                ),
                "average_risk_score": round(
                    lowest_score,
                    2,
                ),
                "interpretation": (
                    "Lowest relative risk within the "
                    "supplied portfolio; not risk-free."
                ),
            },
            "portfolio_score_spread": round(
                highest_score - lowest_score,
                2,
            ),
            "companies_above_holding_average": (
                above_average_companies
            ),
            "companies_below_holding_average": (
                below_average_companies
            ),
            "immediate_attention_companies": (
                immediate_attention_companies
            ),
            "structured_review_companies": (
                structured_review_companies
            ),
            "routine_monitoring_companies": (
                routine_monitoring_companies
            ),
            "department_evidence": department_evidence,
            "mandatory_interpretation_rules": {
                "relative_risk": (
                    "Do not replace absolute risk with "
                    "relative portfolio position."
                ),
                "monitor_status": (
                    "MONITOR is a monitoring priority, "
                    "not confirmed weakness."
                ),
                "department_strength": (
                    "Do not infer department strength "
                    "from a low company-level score."
                ),
                "resource_allocation": (
                    "Immediate Attention requires explicit "
                    "high, critical, high-priority, or "
                    "action-required evidence."
                ),
                "metrics": (
                    "Use only indicators present in the "
                    "supplied context."
                ),
            },
        },
    }

    return compact_holding_context


# ---------------------------------------------------------
# PUBLIC CONTEXT BUILDERS
# ---------------------------------------------------------

def build_engine_context(
    engine_results: dict[str, Any],
) -> dict[str, Any]:
    """
    Preserve the compact Engine context created
    by the main pipeline.
    """

    if not isinstance(
        engine_results,
        dict,
    ):
        raise TypeError(
            "engine_results must be a dictionary."
        )

    compact_context = _compact_value(
        engine_results
    )

    if not isinstance(
        compact_context,
        dict,
    ):
        return {}

    return compact_context


def build_business_context(
    business_results: dict[str, Any],
) -> dict[str, Any]:
    """
    Preserve the compact Business context created
    by the main pipeline.
    """

    if not isinstance(
        business_results,
        dict,
    ):
        raise TypeError(
            "business_results must be a dictionary."
        )

    compact_context = _compact_value(
        business_results
    )

    if not isinstance(
        compact_context,
        dict,
    ):
        return {}

    return compact_context


def build_holding_context(
    holding_results: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """
    Compact and enrich Holding context with
    deterministic portfolio decisions.
    """

    if holding_results is None:
        return None

    if not isinstance(
        holding_results,
        dict,
    ):
        raise TypeError(
            "holding_results must be a dictionary "
            "or None."
        )

    compact_context = _compact_value(
        holding_results
    )

    if not isinstance(
        compact_context,
        dict,
    ):
        return {}

    return _enrich_holding_context(
        compact_context
    )


def build_executive_context(
    engine_results: dict[str, Any],
    business_results: dict[str, Any],
    holding_results: dict[str, Any] | None = None,
) -> tuple[
    dict[str, Any],
    dict[str, Any],
    dict[str, Any] | None,
]:
    """
    Build final AI-ready contexts.

    Python calculates portfolio ranking, review priority,
    executive-action status, department monitoring patterns,
    and data gaps.

    The AI receives these decisions and explains them.
    """

    engine_context = build_engine_context(
        engine_results
    )

    business_context = build_business_context(
        business_results
    )

    holding_context = build_holding_context(
        holding_results
    )

    return (
        engine_context,
        business_context,
        holding_context,
    )


# ---------------------------------------------------------
# SPLIT ANALYSIS / DECISION CONTEXT BUILDERS
# ---------------------------------------------------------

def _select_context_fields(
    source: dict[str, Any],
    field_names: tuple[str, ...],
) -> dict[str, Any]:
    """
    Copy selected non-empty fields from a context dictionary.
    """

    if not isinstance(source, dict):
        return {}

    selected: dict[str, Any] = {}

    for field_name in field_names:
        field_value = source.get(field_name)

        if field_value not in (
            None,
            "",
            [],
            {},
        ):
            selected[field_name] = _compact_value(
                field_value,
                current_depth=1,
            )

    return selected


def _build_analysis_holding_context(
    holding_context: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """
    Build the evidence-rich Holding context used by
    the Analysis Prompt.
    """

    if holding_context is None:
        return None

    if not isinstance(holding_context, dict):
        return {}

    compact_context = _compact_value(
        holding_context
    )

    if not isinstance(compact_context, dict):
        return {}

    return compact_context


def _build_decision_company_context(
    company_context: dict[str, Any],
) -> dict[str, Any]:
    """
    Build one compact company record for the Decision Prompt.
    """

    return _select_context_fields(
        company_context,
        (
            "company_name",
            "company_id",
            "sector",
            "record_count",
            "department_count",
            "portfolio_decision",
        ),
    )


def _build_decision_holding_context(
    holding_context: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """
    Build the compact Holding context used by the Decision Prompt.
    """

    if holding_context is None:
        return None

    if not isinstance(holding_context, dict):
        return {}

    decision_context = _select_context_fields(
        holding_context,
        (
            "holding_name",
            "portfolio_name",
            "overall_risk_level",
            "risk_level",
            "management_status",
            "management_recommendation",
            "company_count",
            "department_count",
            "portfolio_decision_support",
        ),
    )

    companies = holding_context.get(
        "companies",
        [],
    )

    if isinstance(companies, list):
        compact_companies = [
            _build_decision_company_context(company)
            for company in companies
            if isinstance(company, dict)
        ]

        if compact_companies:
            decision_context["companies"] = compact_companies

    elif isinstance(companies, dict):
        compact_companies_by_name: dict[str, Any] = {}

        for company_name, company in companies.items():
            if not isinstance(company, dict):
                continue

            compact_company = _build_decision_company_context(
                company
            )

            compact_company.setdefault(
                "company_name",
                str(company_name),
            )

            compact_companies_by_name[
                str(company_name)
            ] = compact_company

        if compact_companies_by_name:
            decision_context["companies"] = (
                compact_companies_by_name
            )

    return decision_context


def build_split_executive_contexts(
    engine_results: dict[str, Any],
    business_results: dict[str, Any],
    holding_results: dict[str, Any] | None = None,
) -> tuple[
    dict[str, Any],
    dict[str, Any],
    dict[str, Any] | None,
    dict[str, Any],
    dict[str, Any],
    dict[str, Any] | None,
]:
    """
    Build separate AI-ready contexts for Analysis and Decision prompts.

    Returns:
        analysis_engine_context,
        analysis_business_context,
        analysis_holding_context,
        decision_engine_context,
        decision_business_context,
        decision_holding_context
    """

    (
        executive_engine_context,
        executive_business_context,
        executive_holding_context,
    ) = build_executive_context(
        engine_results=engine_results,
        business_results=business_results,
        holding_results=holding_results,
    )

    analysis_engine_context = dict(
        executive_engine_context
    )

    analysis_business_context = dict(
        executive_business_context
    )

    analysis_holding_context = (
        _build_analysis_holding_context(
            executive_holding_context
        )
    )

    decision_engine_context = dict(
        executive_engine_context
    )

    decision_business_context = dict(
        executive_business_context
    )

    decision_holding_context = (
        _build_decision_holding_context(
            executive_holding_context
        )
    )

    return (
        analysis_engine_context,
        analysis_business_context,
        analysis_holding_context,
        decision_engine_context,
        decision_business_context,
        decision_holding_context,
    )