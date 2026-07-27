from business.finance.evaluator import FinanceEvaluator
from business.accounting.evaluator import AccountingEvaluator
from business.operations.evaluator import OperationsEvaluator
from business.hr.evaluator import HREvaluator
from business.inventory.evaluator import InventoryEvaluator
from business.legal.evaluator import LegalEvaluator
from business.marketing.evaluator import MarketingEvaluator
from business.public_relations.evaluator import (
    PublicRelationsEvaluator,
)
from business.research_development.evaluator import (
    ResearchDevelopmentEvaluator,
)
from business.management.evaluator import (
    ManagementEvaluator,
)


def run_business_evaluations(
    engine_results: dict,
) -> dict:
    """
    Run all business department evaluations and generate
    the organization-level management evaluation.
    """

    finance_evaluator = FinanceEvaluator()
    accounting_evaluator = AccountingEvaluator()
    operations_evaluator = OperationsEvaluator()
    hr_evaluator = HREvaluator()
    inventory_evaluator = InventoryEvaluator()
    legal_evaluator = LegalEvaluator()
    marketing_evaluator = MarketingEvaluator()
    public_relations_evaluator = (
        PublicRelationsEvaluator()
    )
    research_development_evaluator = (
        ResearchDevelopmentEvaluator()
    )
    management_evaluator = ManagementEvaluator()

    business_results = {
        "finance": finance_evaluator.evaluate(
            engine_results
        ),
        "accounting": accounting_evaluator.evaluate(
            engine_results
        ),
        "operations": operations_evaluator.evaluate(
            engine_results
        ),
        "hr": hr_evaluator.evaluate(
            engine_results
        ),
        "inventory": inventory_evaluator.evaluate(
            engine_results
        ),
        "legal": legal_evaluator.evaluate(
            engine_results
        ),
        "marketing": marketing_evaluator.evaluate(
            engine_results
        ),
        "public_relations": (
            public_relations_evaluator.evaluate(
                engine_results
            )
        ),
        "research_development": (
            research_development_evaluator.evaluate(
                engine_results
            )
        ),
    }

    business_results["management"] = (
        management_evaluator.evaluate(
            business_results
        )
    )

    return business_results