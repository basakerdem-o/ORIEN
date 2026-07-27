class PublicRelationsEvaluator:
    """
    Evaluate ORIEN Engine results from a public relations perspective.

    This evaluator provides a business-level interpretation of public
    relations based on overall Engine outputs.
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

            pr_status = (
                "Public relations activities should be reviewed due to elevated business risk."
            )

            recommendations = [
                "Review communication and reputation management strategies.",
                "Evaluate stakeholder communication processes.",
                "Collect public relations performance metrics.",
            ]

        elif average_risk_score >= 40:

            risk_level = "MEDIUM"

            pr_status = (
                "Public relations activities should be monitored."
            )

            recommendations = [
                "Monitor public perception and stakeholder engagement.",
                "Review communication effectiveness.",
                "Track public relations performance indicators.",
            ]

        else:

            risk_level = "LOW"

            pr_status = (
                "Public relations activities appear stable."
            )

            recommendations = [
                "Maintain current communication strategy.",
                "Continue monitoring stakeholder engagement.",
                "Expand public relations metrics for deeper analysis.",
            ]

        return {
            "department": "Public Relations",
            "status": "Evaluation completed",
            "risk_level": risk_level,
            "average_risk_score": round(
                average_risk_score,
                2,
            ),
            "pr_status": pr_status,
            "data_limitation": (
                "The current dataset does not include reputation, media coverage "
                "or stakeholder communication indicators."
            ),
            "recommendations": recommendations,
        }