"""M14 deterministic absolute opportunity quality and decision support.

M14 consumes accepted M12 ``NetOpportunityResult`` objects.  It does not
recalculate fees, costs, Impermanent Loss, or net opportunity.  Relative rank
and absolute quality are deliberately separate: the highest-ranked candidate
may still fail absolute quality, and no candidate qualifying is a valid result.

This module is analytical and read-only.  It has no wallet, signing,
transaction, or capital-management path.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence

from treasure_hunter.net_opportunity import (
    NetOpportunityResult,
    NetResultState,
    OpportunityScenario,
)


class EvidenceQuality(str, Enum):
    ADEQUATE = "ADEQUATE"
    INSUFFICIENT = "INSUFFICIENT"


class DataQuality(str, Enum):
    ACCEPTABLE = "ACCEPTABLE"
    DEGRADED = "DEGRADED"
    UNAVAILABLE = "UNAVAILABLE"


class AbsoluteQuality(str, Enum):
    QUALIFIES = "QUALIFIES"
    DOES_NOT_QUALIFY = "DOES_NOT_QUALIFY"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class DecisionState(str, Enum):
    OPPORTUNITY_QUALIFIES = "OPPORTUNITY_QUALIFIES"
    NO_OPPORTUNITY_QUALIFIES = "NO_OPPORTUNITY_QUALIFIES"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


@dataclass(frozen=True)
class CandidateEvidence:
    candidate_id: str
    result: NetOpportunityResult
    evidence_quality: EvidenceQuality = EvidenceQuality.ADEQUATE
    data_quality: DataQuality = DataQuality.ACCEPTABLE
    risks: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.candidate_id.strip():
            raise ValueError("candidate_id is required")
        if not isinstance(self.result, NetOpportunityResult):
            raise ValueError("result must be an accepted M12 NetOpportunityResult")
        if not isinstance(self.evidence_quality, EvidenceQuality):
            raise ValueError("invalid evidence quality")
        if not isinstance(self.data_quality, DataQuality):
            raise ValueError("invalid data quality")


@dataclass(frozen=True)
class CandidateAssessment:
    candidate_id: str
    scenario: OpportunityScenario
    relative_rank: int
    relative_basis: str
    absolute_quality: AbsoluteQuality
    reasons: tuple[str, ...]
    risks: tuple[str, ...]
    limitations: tuple[str, ...]
    thesis: str
    source_result: NetOpportunityResult

    def to_dict(self) -> dict:
        return {
            "candidate_id": self.candidate_id,
            "scenario": self.scenario.value,
            "relative_rank": self.relative_rank,
            "relative_basis": self.relative_basis,
            "absolute_quality": self.absolute_quality.value,
            "reasons": list(self.reasons),
            "risks": list(self.risks),
            "limitations": list(self.limitations),
            "thesis": self.thesis,
            "m12_result": self.source_result.to_dict(),
        }


@dataclass(frozen=True)
class ScenarioDecision:
    scenario: OpportunityScenario
    decision: DecisionState
    assessments: tuple[CandidateAssessment, ...]
    qualifying_candidate_ids: tuple[str, ...]
    explanation: str

    def to_dict(self) -> dict:
        return {
            "scenario": self.scenario.value,
            "decision": self.decision.value,
            "qualifying_candidate_ids": list(self.qualifying_candidate_ids),
            "explanation": self.explanation,
            "assessments": [item.to_dict() for item in self.assessments],
        }


def _absolute_assessment(candidate: CandidateEvidence) -> tuple[AbsoluteQuality, tuple[str, ...]]:
    result = candidate.result
    reasons: list[str] = []

    if candidate.evidence_quality is not EvidenceQuality.ADEQUATE:
        reasons.append("required evidence is insufficient")
    if candidate.data_quality is not DataQuality.ACCEPTABLE:
        reasons.append(f"data quality is {candidate.data_quality.value.lower()}")
    if not result.reconciles or result.state is NetResultState.INVALID:
        reasons.append("M12 component reconciliation is not valid")

    if reasons:
        return AbsoluteQuality.INSUFFICIENT_EVIDENCE, tuple(reasons)

    if result.state is NetResultState.NET_POSITIVE:
        return (
            AbsoluteQuality.QUALIFIES,
            ("accepted M12 net economics are positive after cycle costs and IL loss",),
        )

    if result.state is NetResultState.NET_NEUTRAL:
        return (
            AbsoluteQuality.DOES_NOT_QUALIFY,
            ("accepted M12 net economics are neutral, not positive",),
        )

    return (
        AbsoluteQuality.DOES_NOT_QUALIFY,
        ("accepted M12 net economics are negative after cycle costs and IL loss",),
    )


def _thesis(
    candidate: CandidateEvidence,
    rank: int,
    quality: AbsoluteQuality,
    reasons: tuple[str, ...],
) -> str:
    result = candidate.result
    reason_text = "; ".join(reasons)
    risks = "; ".join(candidate.risks) if candidate.risks else "none supplied"
    limitations = (
        "; ".join(candidate.limitations)
        if candidate.limitations
        else "historical analytical evidence is not a forecast or capital authorization"
    )
    return (
        f"{candidate.candidate_id} ranks #{rank} within the "
        f"{result.scenario.value} scenario by accepted M12 net opportunity "
        f"({result.net_opportunity_usd} USD). Absolute quality is {quality.value}: "
        f"{reason_text}. Risks: {risks}. Evidence limitations: {limitations}. "
        "This thesis is deterministic decision support only, not investment advice "
        "or transaction authorization."
    )


def evaluate_scenario(
    scenario: OpportunityScenario,
    candidates: Sequence[CandidateEvidence],
) -> ScenarioDecision:
    """Rank and independently qualify candidates for exactly one scenario."""
    if not isinstance(scenario, OpportunityScenario):
        raise ValueError("scenario must be an OpportunityScenario")
    if not candidates:
        return ScenarioDecision(
            scenario=scenario,
            decision=DecisionState.INSUFFICIENT_EVIDENCE,
            assessments=(),
            qualifying_candidate_ids=(),
            explanation="No candidate evidence was supplied; qualification fails closed.",
        )

    ids = [candidate.candidate_id for candidate in candidates]
    if len(ids) != len(set(ids)):
        raise ValueError("candidate IDs must be unique within a scenario")
    if any(candidate.result.scenario is not scenario for candidate in candidates):
        raise ValueError("candidate scenario does not match evaluation scenario")

    ordered = sorted(
        candidates,
        key=lambda candidate: (
            -candidate.result.net_opportunity_usd,
            candidate.candidate_id,
        ),
    )
    assessments: list[CandidateAssessment] = []
    for rank, candidate in enumerate(ordered, start=1):
        quality, reasons = _absolute_assessment(candidate)
        assessments.append(
            CandidateAssessment(
                candidate_id=candidate.candidate_id,
                scenario=scenario,
                relative_rank=rank,
                relative_basis="accepted M12 net_opportunity_usd; descending; candidate_id tie-break",
                absolute_quality=quality,
                reasons=reasons,
                risks=candidate.risks,
                limitations=candidate.limitations,
                thesis=_thesis(candidate, rank, quality, reasons),
                source_result=candidate.result,
            )
        )

    qualifying = tuple(
        item.candidate_id
        for item in assessments
        if item.absolute_quality is AbsoluteQuality.QUALIFIES
    )
    if qualifying:
        decision = DecisionState.OPPORTUNITY_QUALIFIES
        explanation = (
            "At least one candidate independently satisfies absolute quality; "
            "relative rank alone was not used to qualify it."
        )
    elif any(
        item.absolute_quality is AbsoluteQuality.INSUFFICIENT_EVIDENCE
        for item in assessments
    ):
        decision = DecisionState.INSUFFICIENT_EVIDENCE
        explanation = (
            "No candidate qualifies and at least one assessment lacks acceptable "
            "evidence or data quality; the scenario fails closed."
        )
    else:
        decision = DecisionState.NO_OPPORTUNITY_QUALIFIES
        explanation = (
            "All candidates fail absolute quality. The relative winner remains "
            "unqualified."
        )

    return ScenarioDecision(
        scenario=scenario,
        decision=decision,
        assessments=tuple(assessments),
        qualifying_candidate_ids=qualifying,
        explanation=explanation,
    )


def evaluate_scenarios(
    candidates: Mapping[OpportunityScenario, Sequence[CandidateEvidence]],
) -> Mapping[OpportunityScenario, ScenarioDecision]:
    """Evaluate both accepted economic scenarios without merging their results."""
    required = set(OpportunityScenario)
    if set(candidates) != required:
        raise ValueError("both accepted M12 scenarios are required and must remain separate")
    return {
        scenario: evaluate_scenario(scenario, candidates[scenario])
        for scenario in OpportunityScenario
    }

