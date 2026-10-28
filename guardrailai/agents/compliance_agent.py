import time
from typing import Dict, Any, Callable, List
from guardrailai.core.models import (
    WorkflowDomain, GuardrailViolation, GuardrailSeverity
)
from guardrailai.guardrails.financial import FinancialGuardrails
from guardrailai.guardrails.healthcare import HealthcareGuardrails
from guardrailai.guardrails.legal import LegalGuardrails

class ComplianceAgent:
    """
    ComplianceAgent: Evaluates pre-execution inputs and post-execution results against
    strict statutory and institutional policies.
    """
    def __init__(self, clock: Callable[[], float] = time.time):
        self.name = "ComplianceAgent"
        self.version = "1.0.0"
        self._clock = clock

    def _stamp(self, violations: List[GuardrailViolation]) -> List[GuardrailViolation]:
        for violation in violations:
            violation.timestamp = self._clock()
        return violations

    def evaluate_pre_flight(self, domain: WorkflowDomain, payload: Dict[str, Any]) -> List[GuardrailViolation]:
        if domain == WorkflowDomain.FINANCIAL:
            violations = FinancialGuardrails.evaluate_pre_flight(payload)
        elif domain == WorkflowDomain.HEALTHCARE:
            violations = HealthcareGuardrails.evaluate_pre_flight(payload)
        elif domain == WorkflowDomain.LEGAL:
            violations = LegalGuardrails.evaluate_pre_flight(payload)
        else:
            violations = []
        return self._stamp(violations)

    def evaluate_post_flight(self, domain: WorkflowDomain, result: Dict[str, Any]) -> List[GuardrailViolation]:
        if domain == WorkflowDomain.FINANCIAL:
            violations = FinancialGuardrails.evaluate_post_flight(result)
        elif domain == WorkflowDomain.HEALTHCARE:
            violations = HealthcareGuardrails.evaluate_post_flight(result)
        elif domain == WorkflowDomain.LEGAL:
            violations = LegalGuardrails.evaluate_post_flight(result)
        else:
            violations = []
        return self._stamp(violations)
