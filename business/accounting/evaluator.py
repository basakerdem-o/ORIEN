class AccountingEvaluator:
    """
    Interprets Engine outputs from an accounting perspective.

    This module focuses on financial reporting,
    accounting controls and financial impacts.
    """

    def __init__(self):
        self.department = "Accounting"

    def evaluate(self, engine_results):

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

        total_operational_cost = analysis_result.get(
            "total_operational_cost",
            0,
        )

        average_operational_cost = analysis_result.get(
            "average_operational_cost",
            0,
        )

        if critical_risk_cases > 0:
            accounting_status = "CRITICAL"

            accounting_comment = (
                "Immediate accounting review is recommended. "
                "Financial reporting and cost structures should be reviewed."
            )

        elif high_risk_cases > 0:
            accounting_status = "HIGH"

            accounting_comment = (
                "High-risk operations may affect financial performance. "
                "Accounting records and cost controls should be reviewed."
            )

        else:
            accounting_status = "NORMAL"

            accounting_comment = (
                "Current accounting indicators appear stable. "
                "Routine accounting controls are sufficient."
            )

        return {
            "department": self.department,
            "status": "Evaluation completed",
            "accounting_status": accounting_status,
            "accounting_comment": accounting_comment,
            "accounting_summary": {
                "total_operational_cost": total_operational_cost,
                "average_operational_cost": average_operational_cost,
                "high_risk_cases": high_risk_cases,
                "critical_risk_cases": critical_risk_cases,
            },
        }