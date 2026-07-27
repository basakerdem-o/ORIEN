"""
ORIEN Management Evaluator Module

This module provides two levels of management evaluation:

1. Company-level management evaluation
   Aggregates department evaluation results for one company.

2. Holding-level management evaluation
   Aggregates management results from all companies in the holding.

Author: Başak Erdem
Project: ORIEN
"""

from typing import Any


class ManagementEvaluator:
    """
    Evaluate organizational performance at both
    company and holding levels.
    """

    RISK_PRIORITY = {
        "UNKNOWN": 0,
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3,
        "CRITICAL": 4,
    }

    RISK_ALIASES = {
        "URGENT REVIEW": "HIGH",
        "IMMEDIATE REVIEW": "HIGH",
        "REQUIRES REVIEW": "MEDIUM",
        "STABLE": "LOW",
        "NORMAL": "LOW",
    }

    def _normalize_risk_level(
        self,
        risk_level: Any,
    ) -> str:
        """
        Normalize different evaluator status values
        into standard ORIEN risk levels.
        """

        if not isinstance(risk_level, str):
            return "UNKNOWN"

        normalized_level = risk_level.strip().upper()

        normalized_level = self.RISK_ALIASES.get(
            normalized_level,
            normalized_level,
        )

        if normalized_level not in self.RISK_PRIORITY:
            return "UNKNOWN"

        return normalized_level

    def _extract_department_score(
        self,
        result: dict[str, Any],
    ) -> float | None:
        """
        Extract a numerical risk score from a
        department evaluation result.
        """

        possible_score_fields = [
            "average_risk_score",
            "overall_risk_score",
            "risk_score",
        ]

        for field_name in possible_score_fields:
            score = result.get(field_name)

            if isinstance(score, (int, float)):
                return round(float(score), 2)

        key_indicators = result.get(
            "key_indicators",
            {},
        )

        if isinstance(key_indicators, dict):
            for field_name in possible_score_fields:
                score = key_indicators.get(
                    field_name
                )

                if isinstance(score, (int, float)):
                    return round(float(score), 2)

        return None

    def _extract_department_risk_level(
        self,
        result: dict[str, Any],
    ) -> str:
        """
        Extract and normalize a department risk level.
        """

        possible_risk_fields = [
            "risk_level",
            "financial_risk_level",
            "accounting_status",
            "operational_status",
            "hr_status",
            "inventory_status",
            "legal_status",
            "marketing_status",
            "public_relations_status",
            "research_development_status",
        ]

        for field_name in possible_risk_fields:
            risk_level = self._normalize_risk_level(
                result.get(field_name)
            )

            if risk_level != "UNKNOWN":
                return risk_level

        return "UNKNOWN"

    def _get_highest_risk_level(
        self,
        risk_levels: dict[str, str],
    ) -> str:
        """
        Return the highest risk level in a mapping.
        """

        valid_levels = [
            level
            for level in risk_levels.values()
            if level in self.RISK_PRIORITY
        ]

        if not valid_levels:
            return "UNKNOWN"

        return max(
            valid_levels,
            key=lambda level: self.RISK_PRIORITY[level],
        )

    def evaluate(
        self,
        business_results: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Produce a company-level management evaluation
        from department evaluation results.
        """

        department_scores: dict[str, float] = {}
        department_risk_levels: dict[str, str] = {}

        for department_name, result in business_results.items():
            if department_name == "management":
                continue

            if not isinstance(result, dict):
                continue

            average_risk_score = (
                self._extract_department_score(
                    result
                )
            )

            if average_risk_score is not None:
                department_scores[
                    department_name
                ] = average_risk_score

            risk_level = (
                self._extract_department_risk_level(
                    result
                )
            )

            if risk_level != "UNKNOWN":
                department_risk_levels[
                    department_name
                ] = risk_level

        if department_scores:
            overall_risk_score = (
                sum(department_scores.values())
                / len(department_scores)
            )
        else:
            overall_risk_score = 0.0

        critical_risk_departments = [
            department_name
            for department_name, risk_level
            in department_risk_levels.items()
            if risk_level == "CRITICAL"
        ]

        high_risk_departments = [
            department_name
            for department_name, risk_level
            in department_risk_levels.items()
            if risk_level == "HIGH"
        ]

        medium_risk_departments = [
            department_name
            for department_name, risk_level
            in department_risk_levels.items()
            if risk_level == "MEDIUM"
        ]

        highest_department_risk = (
            self._get_highest_risk_level(
                department_risk_levels
            )
        )

        if (
            not department_scores
            and not department_risk_levels
        ):
            risk_level = "UNKNOWN"

            management_status = (
                "No department evaluations are available."
            )

            recommendations = [
                (
                    "Verify that department evaluations "
                    "completed successfully."
                ),
                (
                    "Review business evaluation outputs."
                ),
            ]

        elif highest_department_risk == "CRITICAL":
            risk_level = "CRITICAL"

            management_status = (
                "One or more departments require "
                "immediate executive attention."
            )

            recommendations = [
                (
                    "Prioritize critical-risk departments "
                    "immediately."
                ),
                (
                    "Coordinate urgent cross-functional "
                    "corrective actions."
                ),
                (
                    "Increase executive monitoring and "
                    "reporting frequency."
                ),
            ]

        elif (
            highest_department_risk == "HIGH"
            or overall_risk_score >= 70
        ):
            risk_level = "HIGH"

            management_status = (
                "One or more departments require "
                "management intervention."
            )

            recommendations = [
                "Prioritize high-risk departments.",
                (
                    "Coordinate company-wide corrective "
                    "actions."
                ),
                (
                    "Track departmental action plans "
                    "and responsible owners."
                ),
            ]

        elif (
            highest_department_risk == "MEDIUM"
            or overall_risk_score >= 40
        ):
            risk_level = "MEDIUM"

            management_status = (
                "Company performance should be monitored."
            )

            recommendations = [
                "Review medium-risk departments.",
                (
                    "Track departmental improvement plans."
                ),
                (
                    "Strengthen cross-functional "
                    "coordination."
                ),
            ]

        else:
            risk_level = "LOW"

            management_status = (
                "Overall company performance appears stable."
            )

            recommendations = [
                (
                    "Maintain current management practices."
                ),
                (
                    "Continue periodic departmental reviews."
                ),
                (
                    "Monitor emerging organizational risks."
                ),
            ]

        return {
            "evaluation_level": "company",
            "department": "Management",
            "status": "Evaluation completed",
            "risk_level": risk_level,
            "overall_risk_score": round(
                overall_risk_score,
                2,
            ),
            "management_status": management_status,
            "department_scores": department_scores,
            "department_risk_levels": (
                department_risk_levels
            ),
            "critical_risk_departments": (
                critical_risk_departments
            ),
            "high_risk_departments": (
                high_risk_departments
            ),
            "medium_risk_departments": (
                medium_risk_departments
            ),
            "recommendations": recommendations,
        }

    def evaluate_holding(
        self,
        company_results: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Produce a holding-level management evaluation
        from company management results.
        """

        company_scores: dict[str, float] = {}
        company_risk_levels: dict[str, str] = {}
        company_ids: dict[str, str] = {}
        company_sectors: dict[str, str] = {}

        for company_id, company_result in company_results.items():
            if not isinstance(company_result, dict):
                continue

            company_name = company_result.get(
                "company_name",
                company_id,
            )

            sector = company_result.get(
                "sector",
                "Unknown",
            )

            business_results = company_result.get(
                "business_results",
                {},
            )

            if not isinstance(business_results, dict):
                continue

            management_result = business_results.get(
                "management",
                {},
            )

            if not isinstance(management_result, dict):
                continue

            overall_risk_score = management_result.get(
                "overall_risk_score"
            )

            if isinstance(
                overall_risk_score,
                (int, float),
            ):
                company_scores[
                    company_name
                ] = round(
                    float(overall_risk_score),
                    2,
                )

            company_risk_level = (
                self._normalize_risk_level(
                    management_result.get(
                        "risk_level"
                    )
                )
            )

            if company_risk_level != "UNKNOWN":
                company_risk_levels[
                    company_name
                ] = company_risk_level

            company_ids[company_name] = company_id
            company_sectors[company_name] = sector

        if company_scores:
            holding_risk_score = (
                sum(company_scores.values())
                / len(company_scores)
            )
        else:
            holding_risk_score = 0.0

        critical_risk_companies = [
            company_name
            for company_name, risk_level
            in company_risk_levels.items()
            if risk_level == "CRITICAL"
        ]

        high_risk_companies = [
            company_name
            for company_name, risk_level
            in company_risk_levels.items()
            if risk_level == "HIGH"
        ]

        medium_risk_companies = [
            company_name
            for company_name, risk_level
            in company_risk_levels.items()
            if risk_level == "MEDIUM"
        ]

        highest_company_risk = (
            self._get_highest_risk_level(
                company_risk_levels
            )
        )

        ranked_companies = sorted(
            company_scores.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        highest_risk_company = (
            ranked_companies[0][0]
            if ranked_companies
            else None
        )

        lowest_risk_company = (
            ranked_companies[-1][0]
            if ranked_companies
            else None
        )

        if (
            not company_scores
            and not company_risk_levels
        ):
            holding_risk_level = "UNKNOWN"

            holding_status = (
                "No company management evaluations "
                "are available."
            )

            recommendations = [
                (
                    "Verify that all company pipelines "
                    "completed successfully."
                ),
                (
                    "Review company management "
                    "evaluation outputs."
                ),
            ]

        elif highest_company_risk == "CRITICAL":
            holding_risk_level = "CRITICAL"

            holding_status = (
                "One or more holding companies require "
                "immediate executive intervention."
            )

            recommendations = [
                (
                    "Prioritize critical-risk companies "
                    "at holding board level."
                ),
                (
                    "Establish urgent company-specific "
                    "corrective action plans."
                ),
                (
                    "Increase reporting frequency for "
                    "critical companies."
                ),
                (
                    "Assess cross-company financial and "
                    "operational exposure."
                ),
            ]

        elif (
            highest_company_risk == "HIGH"
            or holding_risk_score >= 70
        ):
            holding_risk_level = "HIGH"

            holding_status = (
                "The holding requires coordinated "
                "management intervention."
            )

            recommendations = [
                (
                    "Prioritize high-risk companies and "
                    "assign executive owners."
                ),
                (
                    "Coordinate corrective actions "
                    "across related sectors."
                ),
                (
                    "Review capital, liquidity, and "
                    "operational dependencies."
                ),
                (
                    "Track company action plans through "
                    "holding management."
                ),
            ]

        elif (
            highest_company_risk == "MEDIUM"
            or holding_risk_score >= 40
        ):
            holding_risk_level = "MEDIUM"

            holding_status = (
                "Holding performance should be "
                "monitored closely."
            )

            recommendations = [
                (
                    "Review medium-risk companies and "
                    "their priority departments."
                ),
                (
                    "Strengthen coordination between "
                    "holding and company management."
                ),
                (
                    "Monitor cross-company risk trends "
                    "and shared dependencies."
                ),
            ]

        else:
            holding_risk_level = "LOW"

            holding_status = (
                "Overall holding performance appears stable."
            )

            recommendations = [
                (
                    "Maintain current holding governance "
                    "practices."
                ),
                (
                    "Continue periodic company-level reviews."
                ),
                (
                    "Monitor emerging sector and "
                    "cross-company risks."
                ),
            ]

        return {
            "evaluation_level": "holding",
            "organization": "Orienis Holding",
            "status": "Evaluation completed",
            "risk_level": holding_risk_level,
            "overall_risk_score": round(
                holding_risk_score,
                2,
            ),
            "holding_status": holding_status,
            "companies_evaluated": len(
                company_results
            ),
            "companies_with_scores": len(
                company_scores
            ),
            "company_scores": company_scores,
            "company_risk_levels": (
                company_risk_levels
            ),
            "company_ids": company_ids,
            "company_sectors": company_sectors,
            "ranked_companies": [
                {
                    "rank": index,
                    "company_name": company_name,
                    "risk_score": risk_score,
                    "risk_level": company_risk_levels.get(
                        company_name,
                        "UNKNOWN",
                    ),
                }
                for index, (
                    company_name,
                    risk_score,
                ) in enumerate(
                    ranked_companies,
                    start=1,
                )
            ],
            "highest_risk_company": (
                highest_risk_company
            ),
            "lowest_risk_company": (
                lowest_risk_company
            ),
            "critical_risk_companies": (
                critical_risk_companies
            ),
            "high_risk_companies": (
                high_risk_companies
            ),
            "medium_risk_companies": (
                medium_risk_companies
            ),
            "recommendations": recommendations,
        }