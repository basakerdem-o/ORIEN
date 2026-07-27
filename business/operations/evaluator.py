class OperationsEvaluator:
    """
    Evaluate ORIEN Engine results from an operational perspective.

    This evaluator focuses on workflow continuity, operational risk,
    process efficiency and the actions required to maintain stable
    business operations.
    """

    def evaluate(self, engine_results):
        risk_result = engine_results.get("risk_result")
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
            and "risk_level" in risk_result.columns
            and "risk_score" in risk_result.columns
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

        if risk_level in {"CRITICAL", "HIGH"}:
            operational_status = "CRITICAL"

            recommendations = [
                "Review high-risk operational processes immediately.",
                "Strengthen operational controls.",
                "Prepare and document corrective action plans.",
            ]

        elif risk_level == "MEDIUM":
            operational_status = "MONITOR"

            recommendations = [
                "Monitor operational indicators closely.",
                "Review processes that may cause delays or errors.",
                "Assess potential resource inefficiencies.",
            ]

        elif risk_level == "LOW":
            operational_status = "STABLE"

            recommendations = [
                "Maintain current operational controls.",
                "Continue routine process monitoring.",
                "Review operational performance periodically.",
            ]

        else:
            operational_status = "UNKNOWN"

            recommendations = [
                "Verify that operational risk data is available.",
                "Review the Engine output before making operational decisions.",
            ]

        return {
            "department": "Operations",
            "status": "Evaluation completed",
            "operational_status": operational_status,
            "risk_level": risk_level,
            "average_risk_score": round(
                average_risk_score,
                2,
            ),
            "recommendations": recommendations,
            "analysis_summary": analysis_result,
            "statistics_summary": statistics_result,
            "decision_summary": decision_result,
        }