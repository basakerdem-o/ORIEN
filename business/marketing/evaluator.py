class MarketingEvaluator:
    """
    Evaluate ORIEN Engine results from a marketing perspective.

    This evaluator provides a business-level marketing interpretation
    based on overall Engine outputs.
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

            marketing_status = (
                "Marketing activities should be reviewed due to elevated business risk."
            )

            recommendations = [
                "Review marketing strategy and campaign priorities.",
                "Evaluate customer acquisition and retention performance.",
                "Collect marketing-specific performance metrics.",
            ]

        elif average_risk_score >= 40:

            risk_level = "MEDIUM"

            marketing_status = (
                "Marketing performance should be monitored."
            )

            recommendations = [
                "Monitor campaign effectiveness.",
                "Review customer engagement trends.",
                "Track marketing performance indicators.",
            ]

        else:

            risk_level = "LOW"

            marketing_status = (
                "Marketing activities appear stable."
            )

            recommendations = [
                "Maintain current marketing strategy.",
                "Continue monitoring campaign performance.",
                "Expand marketing metrics for deeper analysis.",
            ]

        return {
            "department": "Marketing",
            "status": "Evaluation completed",
            "risk_level": risk_level,
            "average_risk_score": round(
                average_risk_score,
                2,
            ),
            "marketing_status": marketing_status,
            "data_limitation": (
                "The current dataset does not include campaign, customer acquisition "
                "or marketing performance indicators."
            ),
            "recommendations": recommendations,
        }