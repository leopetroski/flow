"""M15 supplied-snapshot production traffic-light analytical mapper.

M15 maps accepted M14 scenario decisions plus explicitly supplied operational
evidence to analytical GREEN/YELLOW/RED states.  It performs no live sensing,
economic calculation, wallet interaction, transaction, or capital action.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Optional

from treasure_hunter.absolute_quality import (
    AbsoluteQuality,
    DataQuality,
    DecisionState,
    ScenarioDecision,
)
from treasure_hunter.net_opportunity import OpportunityScenario


class FreshnessState(str, Enum):
    FRESH = "FRESH"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"


class SourceValidationState(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNAVAILABLE = "UNAVAILABLE"


class TrafficLight(str, Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"


TRAFFIC_LIGHT_MEANINGS = {
    TrafficLight.GREEN: "ANALYTICALLY QUALIFIED UNDER CURRENT VALIDATED EVIDENCE",
    TrafficLight.YELLOW: (
        "ANALYTICAL CONCLUSION CANNOT SAFELY RECEIVE GREEN BECAUSE EVIDENCE "
        "OR OPERATIONAL QUALITY IS INCOMPLETE / DEGRADED"
    ),
    TrafficLight.RED: (
        "ADEQUATE EVIDENCE EXISTS AND THE OPPORTUNITY FAILS THE ACCEPTED "
        "ECONOMIC DECISION"
    ),
}

ANALYTICAL_DISCLAIMER = (
    "Analytical decision support only; not investment advice or a transaction authorization."
)
CAPITAL_DISCLAIMER = "CAPITAL SIGNAL = NOT READY FOR CAPITAL ACTION"


@dataclass(frozen=True)
class OperationalEvidence:
    snapshot_id: str
    freshness: FreshnessState
    evidence_sufficient: bool
    reconciliation_passed: bool
    data_quality: DataQuality
    source_validation: SourceValidationState
    source_lineage: tuple[str, ...]
    limitations: tuple[str, ...] = ()
    blocking_gates: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.snapshot_id.strip():
            raise ValueError("snapshot_id is required")
        if not isinstance(self.freshness, FreshnessState):
            raise ValueError("invalid freshness state")
        if not isinstance(self.evidence_sufficient, bool):
            raise ValueError("evidence_sufficient must be boolean")
        if not isinstance(self.reconciliation_passed, bool):
            raise ValueError("reconciliation_passed must be boolean")
        if not isinstance(self.data_quality, DataQuality):
            raise ValueError("invalid data quality")
        if not isinstance(self.source_validation, SourceValidationState):
            raise ValueError("invalid source validation state")
        if not self.source_lineage or any(not item.strip() for item in self.source_lineage):
            raise ValueError("non-empty source lineage is required")


@dataclass(frozen=True)
class TrafficLightResult:
    scenario: OpportunityScenario
    traffic_light: TrafficLight
    meaning: str
    m14_decision: DecisionState
    m14_absolute_quality: AbsoluteQuality
    selected_candidate_id: Optional[str]
    relative_rank: Optional[int]
    reasons: tuple[str, ...]
    operational_gates: Mapping[str, str]
    freshness: FreshnessState
    evidence_quality: str
    reconciliation_state: str
    source_lineage: tuple[str, ...]
    limitations: tuple[str, ...]
    analytical_disclaimer: str = ANALYTICAL_DISCLAIMER
    capital_readiness_disclaimer: str = CAPITAL_DISCLAIMER

    def to_dict(self) -> dict:
        return {
            "scenario": self.scenario.value,
            "traffic_light": self.traffic_light.value,
            "meaning": self.meaning,
            "m14_decision": self.m14_decision.value,
            "m14_absolute_quality": self.m14_absolute_quality.value,
            "selected_candidate_id": self.selected_candidate_id,
            "relative_rank": self.relative_rank,
            "reasons": list(self.reasons),
            "operational_gates": dict(self.operational_gates),
            "freshness": self.freshness.value,
            "evidence_quality": self.evidence_quality,
            "reconciliation_state": self.reconciliation_state,
            "source_lineage": list(self.source_lineage),
            "limitations": list(self.limitations),
            "analytical_disclaimer": self.analytical_disclaimer,
            "capital_readiness_disclaimer": self.capital_readiness_disclaimer,
        }


def _m14_authority(
    decision: ScenarioDecision,
) -> tuple[AbsoluteQuality, Optional[str], Optional[int], tuple[str, ...]]:
    if decision.decision is DecisionState.OPPORTUNITY_QUALIFIES:
        qualifying = [
            item
            for item in decision.assessments
            if item.absolute_quality is AbsoluteQuality.QUALIFIES
            and item.candidate_id in decision.qualifying_candidate_ids
        ]
        if not qualifying:
            return (
                AbsoluteQuality.INSUFFICIENT_EVIDENCE,
                None,
                None,
                ("M14 qualifying decision has no internally consistent qualifying assessment",),
            )
        selected = min(qualifying, key=lambda item: (item.relative_rank, item.candidate_id))
        return selected.absolute_quality, selected.candidate_id, selected.relative_rank, selected.reasons

    if decision.decision is DecisionState.NO_OPPORTUNITY_QUALIFIES:
        winner = min(
            decision.assessments,
            key=lambda item: (item.relative_rank, item.candidate_id),
            default=None,
        )
        return (
            AbsoluteQuality.DOES_NOT_QUALIFY,
            winner.candidate_id if winner else None,
            winner.relative_rank if winner else None,
            winner.reasons if winner else (decision.explanation,),
        )

    return (
        AbsoluteQuality.INSUFFICIENT_EVIDENCE,
        None,
        None,
        (decision.explanation,),
    )


def map_traffic_light(
    decision: ScenarioDecision,
    evidence: OperationalEvidence,
) -> TrafficLightResult:
    """Map one accepted M14 scenario decision using supplied evidence only."""
    if not isinstance(decision, ScenarioDecision):
        raise ValueError("decision must be an accepted M14 ScenarioDecision")
    if not isinstance(evidence, OperationalEvidence):
        raise ValueError("evidence must be supplied OperationalEvidence")

    quality, candidate_id, relative_rank, m14_reasons = _m14_authority(decision)
    reasons = list(m14_reasons)
    core_adequate = (
        evidence.evidence_sufficient
        and evidence.reconciliation_passed
        and evidence.data_quality is DataQuality.ACCEPTABLE
        and evidence.source_validation is SourceValidationState.PASS
    )

    if (
        decision.decision is DecisionState.NO_OPPORTUNITY_QUALIFIES
        and quality is AbsoluteQuality.DOES_NOT_QUALIFY
        and core_adequate
    ):
        light = TrafficLight.RED
        reasons.append("adequate supplied evidence supports M14 economic rejection")
    elif decision.decision is DecisionState.INSUFFICIENT_EVIDENCE:
        light = TrafficLight.YELLOW
        reasons.append("M14 evidence is insufficient; uncertainty cannot become GREEN")
    elif quality is not AbsoluteQuality.QUALIFIES:
        light = TrafficLight.YELLOW
        reasons.append("M14 absolute quality does not provide a complete qualifying result")
    elif not core_adequate:
        light = TrafficLight.YELLOW
        if not evidence.evidence_sufficient:
            reasons.append("supplied evidence is insufficient")
        if not evidence.reconciliation_passed:
            reasons.append("reconciliation is unresolved or failed")
        if evidence.data_quality is not DataQuality.ACCEPTABLE:
            reasons.append(f"data quality is {evidence.data_quality.value.lower()}")
        if evidence.source_validation is not SourceValidationState.PASS:
            reasons.append(
                f"source validation is {evidence.source_validation.value.lower()}"
            )
    elif evidence.freshness is not FreshnessState.FRESH:
        light = TrafficLight.YELLOW
        reasons.append(f"freshness is {evidence.freshness.value.lower()}")
    elif evidence.blocking_gates:
        light = TrafficLight.YELLOW
        reasons.extend(f"blocking gate: {gate}" for gate in evidence.blocking_gates)
    else:
        light = TrafficLight.GREEN
        reasons.append("all supplied M15 operational gates pass")

    gates = {
        "m14_complete": "PASS" if quality is not AbsoluteQuality.INSUFFICIENT_EVIDENCE else "FAIL",
        "absolute_quality": quality.value,
        "evidence_sufficient": "PASS" if evidence.evidence_sufficient else "FAIL",
        "reconciliation": "PASS" if evidence.reconciliation_passed else "FAIL",
        "data_quality": evidence.data_quality.value,
        "freshness": evidence.freshness.value,
        "source_validation": evidence.source_validation.value,
        "blocking_gates": "PASS" if not evidence.blocking_gates else "FAIL",
        "new_required_margin": "NONE",
        "live_sensing": "NOT_AUTHORIZED",
    }
    return TrafficLightResult(
        scenario=decision.scenario,
        traffic_light=light,
        meaning=TRAFFIC_LIGHT_MEANINGS[light],
        m14_decision=decision.decision,
        m14_absolute_quality=quality,
        selected_candidate_id=candidate_id,
        relative_rank=relative_rank,
        reasons=tuple(reasons),
        operational_gates=gates,
        freshness=evidence.freshness,
        evidence_quality="SUFFICIENT" if evidence.evidence_sufficient else "INSUFFICIENT",
        reconciliation_state="PASS" if evidence.reconciliation_passed else "FAIL",
        source_lineage=evidence.source_lineage,
        limitations=evidence.limitations,
    )


def map_scenarios(
    decisions: Mapping[OpportunityScenario, ScenarioDecision],
    evidence: Mapping[OpportunityScenario, OperationalEvidence],
) -> Mapping[OpportunityScenario, TrafficLightResult]:
    """Map both accepted scenarios independently; never merge their lights."""
    required = set(OpportunityScenario)
    if set(decisions) != required or set(evidence) != required:
        raise ValueError("both accepted scenarios and their evidence are required")
    if any(decisions[scenario].scenario is not scenario for scenario in required):
        raise ValueError("M14 decision scenario does not match mapping key")
    return {
        scenario: map_traffic_light(decisions[scenario], evidence[scenario])
        for scenario in OpportunityScenario
    }

