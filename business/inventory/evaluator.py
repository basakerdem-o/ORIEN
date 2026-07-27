class InventoryEvaluator:
    """
    Evaluate ORIEN Engine results from an inventory perspective.
    """

    def evaluate(self, engine_results):

        risk_result = engine_results.get(
            "risk_result"
        )

        if (
            risk_result is not None
            and not risk_result.empty
        ):
            average_risk_score = float(
                risk_result["risk_score"].mean()
            )

        else:
            average_risk_score = 0.0

        if average_risk_score >= 70:

            risk_level = "HIGH"

            inventory_status = (
                "Inventory operations require immediate review."
            )

            recommendations = [
                "Review inventory availability.",
                "Assess replenishment processes.",
                "Evaluate supplier performance.",
            ]

        elif average_risk_score >= 40:

            risk_level = "MEDIUM"

            inventory_status = (
                "Inventory performance should be monitored."
            )

            recommendations = [
                "Monitor inventory levels.",
                "Review replenishment planning.",
                "Track inventory turnover trends.",
            ]

        else:

            risk_level = "LOW"

            inventory_status = (
                "Inventory operations appear stable."
            )

            recommendations = [
                "Maintain current inventory controls.",
                "Continue routine inventory monitoring.",
            ]

        return {
            "department": "Inventory",
            "status": "Evaluation completed",
            "risk_level": risk_level,
            "average_risk_score": round(
                average_risk_score,
                2,
            ),
            "inventory_status": inventory_status,
            "recommendations": recommendations,
        }