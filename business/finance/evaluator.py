class FinanceEvaluator:
    """
    Interprets Engine outputs from a financial perspective.

    This module does not calculate risk scores or change Engine decisions.
    It converts Engine results into financial implications and recommendations.
    """

    def __init__(self):
        self.department = "Finance"

    def evaluate(self, engine_results):
        """
        Produce a financial interpretation of the Engine results.
        """

        report_result = engine_results.get(
            "report_result",
            {},
        )

        analysis_result = engine_results.get(
            "analysis_result",
            {},
        )

        risk_distribution = report_result.get(
            "risk_distribution",
            {},
        )

        high_risk_cases = risk_distribution.get(
            "HIGH",
            0,
        )

        critical_risk_cases = risk_distribution.get(
            "CRITICAL",
            0,
        )

        high_priority_cases = report_result.get(
            "high_priority_cases",
            0,
        )

        action_required_cases = report_result.get(
            "action_required_cases",
            0,
        )

        average_risk_score = report_result.get(
            "average_risk_score",
            0,
        )

        total_monthly_revenue = analysis_result.get(
            "total_monthly_revenue",
            0,
        )

        average_monthly_revenue = analysis_result.get(
            "average_monthly_revenue",
            0,
        )

        total_operational_cost = analysis_result.get(
            "total_operational_cost",
            0,
        )

        average_operational_cost = analysis_result.get(
            "average_operational_cost",
            0,
        )

        if critical_risk_cases > 0:
            financial_risk_level = "CRITICAL"

            financial_interpretation = (
                "Critical cases may create significant financial exposure "
                "and require immediate financial review."
            )

            recommended_actions = [
                "Review revenue and cost performance immediately.",
                "Evaluate the potential effect on cash flow.",
                "Prioritize critical cases for financial assessment.",
                "Inform management about the identified financial exposure.",
            ]

        elif high_risk_cases > 0 or high_priority_cases > 0:
            financial_risk_level = "HIGH"

            financial_interpretation = (
                "High-risk or high-priority cases may increase operational costs "
                "and place pressure on financial resources."
            )

            recommended_actions = [
                "Review revenue and operational cost trends.",
                "Monitor high-priority cases closely.",
                "Assess the possible impact on profitability.",
                "Review pricing, budgeting and financial controls.",
            ]

        elif action_required_cases > 0:
            financial_risk_level = "MEDIUM"

            financial_interpretation = (
                "Some cases require action, but the overall financial exposure "
                "currently appears manageable."
            )

            recommended_actions = [
                "Monitor cases requiring action.",
                "Review unusual revenue and cost movements.",
                "Maintain appropriate liquidity and budget controls.",
            ]

        else:
            financial_risk_level = "LOW"

            financial_interpretation = (
                "The Engine identified no immediate high-risk financial cases. "
                "Current financial exposure appears controlled."
            )

            recommended_actions = [
                "Continue routine financial monitoring.",
                "Track changes in revenue and operational costs.",
                "Maintain current budgeting and financial control policies.",
            ]

        return {
            "department": self.department,
            "status": "Evaluation completed",
            "financial_risk_level": financial_risk_level,
            "financial_interpretation": financial_interpretation,
            "recommended_actions": recommended_actions,
            "key_indicators": {
                "average_risk_score": average_risk_score,
                "high_risk_cases": high_risk_cases,
                "critical_risk_cases": critical_risk_cases,
                "high_priority_cases": high_priority_cases,
                "action_required_cases": action_required_cases,
                "total_monthly_revenue": total_monthly_revenue,
                "average_monthly_revenue": average_monthly_revenue,
                "total_operational_cost": total_operational_cost,
                "average_operational_cost": average_operational_cost,
            },
        }