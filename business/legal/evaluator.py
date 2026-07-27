class LegalEvaluator:
    """
    Evaluate ORIEN Engine results from a legal and compliance perspective.

    This evaluator provides a general risk interpretation and clearly
    identifies when legal-specific data is unavailable.
    """

    def evaluate(self, engine_results):
        risk_result = engine_results.get(
            "risk_result"
        )

        if (
            risk_result is not None
            and not risk_result.empty
            and "risk_score" in risk_result.columns
        ):
            average_risk_score = float(
                risk_result["risk_score"].mean()
            )
        else:
            average_risk_score = 0.0

        if average_risk_score >= 70:
            risk_level = "HIGH"
            legal_status = (
                "Elevated enterprise risk may require legal "
                "and compliance review."
            )

            recommendations = [
                "Review whether high-risk cases create contractual or regulatory exposure.",
                "Confirm that relevant decisions and corrective actions are documented.",
                "Collect legal and compliance-specific data for a detailed assessment.",
            ]

        elif average_risk_score >= 40:
            risk_level = "MEDIUM"
            legal_status = (
                "Enterprise risk indicators should be monitored "
                "from a legal and compliance perspective."
            )

            recommendations = [
                "Monitor whether medium-risk cases involve contractual or compliance concerns.",
                "Maintain current legal documentation and review processes.",
                "Collect compliance-specific indicators when available.",
            ]

        else:
            risk_level = "LOW"
            legal_status = (
                "No elevated enterprise risk is currently indicated, "
                "but legal-specific data is limited."
            )

            recommendations = [
                "Maintain current compliance controls.",
                "Continue periodic legal reviews.",
                "Add legal and compliance metrics for a deeper assessment.",
            ]

        return {
            "department": "Legal",
            "status": "Evaluation completed",
            "risk_level": risk_level,
            "average_risk_score": round(
                average_risk_score,
                2,
            ),
            "legal_status": legal_status,
            "data_limitation": (
                "The current dataset does not include legal, contractual "
                "or regulatory compliance indicators."
            ),
            "recommendations": recommendations,
        }