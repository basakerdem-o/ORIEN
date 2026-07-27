class HREvaluator:
    """
    Evaluate ORIEN Engine results from a human resources perspective.

    This evaluator provides an organizational risk interpretation
    based on overall Engine outputs.
    """

    def evaluate(self, engine_results):

        risk_result = engine_results.get(
            "risk_result"
        )

        decision_result = engine_results.get(
            "decision_result",
            {},
        )

        analysis_result = engine_results.get(
            "analysis_result",
            {},
        )

        statistics_result = engine_results.get(
            "statistics_result",
            {},
        )

        if (
            risk_result is not None
            and not risk_result.empty
        ):

            risk_levels = risk_result["risk_level"]

            if (risk_levels == "CRITICAL").any():
                risk_level = "CRITICAL"

            elif (risk_levels == "HIGH").any():
                risk_level = "HIGH"

            elif (risk_levels == "MEDIUM").any():
                risk_level = "MEDIUM"

            else:
                risk_level = "LOW"

            average_risk_score = float(
                risk_result["risk_score"].mean()
            )

        else:
            risk_level = "UNKNOWN"
            average_risk_score = 0.0

        if risk_level in [
            "CRITICAL",
            "HIGH",
        ]:

            hr_status = "URGENT REVIEW"

            recommended_action = (
                "Review organizational risks and evaluate whether "
                "additional workforce-related data is required."
            )

        elif risk_level == "MEDIUM":

            hr_status = "MONITOR"

            recommended_action = (
                "Continue monitoring organizational indicators "
                "and assess workforce-related metrics when available."
            )

        else:

            hr_status = "STABLE"

            recommended_action = (
                "Maintain current organizational monitoring practices."
            )

        return {
            "department": "Human Resources",
            "status": "Evaluation completed",
            "hr_status": hr_status,
            "risk_level": risk_level,
            "average_risk_score": average_risk_score,
            "recommended_action": recommended_action,
            "analysis_summary": analysis_result,
            "statistics_summary": statistics_result,
            "decision_summary": decision_result,
        }