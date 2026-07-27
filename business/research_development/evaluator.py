class ResearchDevelopmentEvaluator:
    """
    Evaluate ORIEN Engine results from a research and development perspective.

    This evaluator provides an enterprise-level interpretation while
    identifying when research and development-specific data is unavailable.
    """

    def evaluate(self, engine_results):
        risk_result = engine_results.get("risk_result")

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

            research_development_status = (
                "Research and development activities should be reviewed "
                "due to elevated enterprise risk."
            )

            recommendations = [
                "Review whether high-risk conditions affect active research and development projects.",
                "Assess project feasibility, resource allocation and strategic priorities.",
                "Collect research and development-specific metrics for a detailed assessment.",
            ]

        elif average_risk_score >= 40:
            risk_level = "MEDIUM"

            research_development_status = (
                "Research and development activities should be monitored."
            )

            recommendations = [
                "Monitor research and development project performance.",
                "Review resource allocation and project priorities.",
                "Track technical, financial and delivery-related indicators when available.",
            ]

        else:
            risk_level = "LOW"

            research_development_status = (
                "No elevated enterprise risk is currently indicated, "
                "but research and development-specific data is limited."
            )

            recommendations = [
                "Maintain current project governance practices.",
                "Continue routine monitoring of innovation activities.",
                "Add research and development metrics for deeper analysis.",
            ]

        return {
            "department": "Research and Development",
            "status": "Evaluation completed",
            "risk_level": risk_level,
            "average_risk_score": round(
                average_risk_score,
                2,
            ),
            "research_development_status": (
                research_development_status
            ),
            "data_limitation": (
                "The current dataset does not include research project, "
                "innovation performance, technical feasibility or "
                "research budget indicators."
            ),
            "recommendations": recommendations,
        }