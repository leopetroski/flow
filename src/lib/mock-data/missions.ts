import { MissionRecord } from "@/types/mission";

export const goldenCoveMission: MissionRecord = {
  id: "TH-GC-001",
  poolId: "weth-usdc-001",
  pair: "WETH / USDC",
  island: "Golden Cove",
  detectedAt: "2026-08-16T09:30:00.000Z",
  status: "active",
  biome: "golden-cove",
  opening: "A new opportunity has appeared in Golden Cove.",
  approachCopy: "Golden Cove is coming into view",
  evidenceSnapshot: {
    capturedAt: "2026-08-16T09:30:00.000Z",
    source: "Read-only presentation snapshot · Base 8453",
    sections: [
      { id: "opportunity", title: "Opportunity", metrics: [
        { label: "Pool", value: "WETH / USDC" }, { label: "Protocol", value: "Uniswap V3" },
        { label: "Chain", value: "Base · 8453" }, { label: "Fee tier", value: "0.01%" },
        { label: "Displayed liquidity", value: "$980", context: "Mock portfolio position value, not pool TVL" },
        { label: "Recent fee activity", value: "$22.15", context: "Observed mock portfolio fees" },
      ]},
      { id: "range", title: "Range", metrics: [
        { label: "Current price", value: "$3,450" }, { label: "Lower boundary", value: "$3,000" },
        { label: "Upper boundary", value: "$3,900" }, { label: "Lower distance", value: "15.0%" },
        { label: "Upper distance", value: "11.5%" }, { label: "State", value: "In range" },
      ]},
      { id: "risk", title: "Risk evidence", metrics: [
        { label: "Risk score", value: "28 / 100", context: "Screening context, not a recommendation" },
        { label: "Volatility", value: "Moderate" }, { label: "IL exposure", value: "Present" },
        { label: "Concentration", value: "Defined range" }, { label: "Range stability", value: "Moderate" },
      ]},
      { id: "reward", title: "Reward evidence", metrics: [
        { label: "Displayed APR", value: "12.2%", context: "Historical display, not a forecast" },
        { label: "Fees observed", value: "$22.15" }, { label: "Net opportunity", value: "Not loaded", context: "No compatible analytical report attached" },
      ]},
      { id: "context", title: "Context", metrics: [
        { label: "Observation window", value: "Presentation snapshot" }, { label: "Freshness", value: "Demo data" },
        { label: "Historical sample", value: "Limited" }, { label: "Execution", value: "Read-only" },
      ]},
    ],
    summary: [
      { label: "Fee evidence", state: "OBSERVED", tone: "steady" },
      { label: "Range stability", state: "MODERATE", tone: "caution" },
      { label: "IL exposure", state: "PRESENT", tone: "caution" },
      { label: "Data confidence", state: "DEMO", tone: "limited" },
      { label: "Historical sample", state: "LIMITED", tone: "limited" },
    ],
    limitations: [
      "This snapshot uses local demonstration data and does not predict future performance.",
      "APR and historical fees are observations, not guaranteed returns.",
      "No wallet, transaction, liquidity action, or capital instruction is available.",
    ],
  },
};

export const stormReefMission: MissionRecord = {
  id: "TH-SR-001",
  poolId: "weth-usdc-001",
  pair: "WETH / USDC",
  island: "Storm Reef",
  detectedAt: "2026-08-16T10:15:00.000Z",
  status: "active",
  biome: "storm-reef",
  opening: "A position has entered an abnormal risk condition near Storm Reef.",
  approachCopy: "Pressure is building around Storm Reef",
  evidenceSnapshot: {
    capturedAt: "2026-08-16T10:15:00.000Z",
    source: "Simulated risk snapshot · frontend display only · Base 8453",
    sections: [
      { id: "opportunity", title: "Position", metrics: [
        { label: "Pool", value: "WETH / USDC" }, { label: "Protocol", value: "Uniswap V3" },
        { label: "Chain", value: "Base · 8453" }, { label: "Displayed value", value: "$980" },
        { label: "Condition", value: "Abnormal movement", context: "Deterministic frontend scenario, not a live alert" },
      ]},
      { id: "range", title: "Range pressure", metrics: [
        { label: "Scenario price", value: "$3,040" }, { label: "Lower boundary", value: "$3,000" },
        { label: "Upper boundary", value: "$3,900" }, { label: "Distance to lower boundary", value: "1.3%" },
        { label: "State", value: "Approaching lower boundary", context: "Typed frontend scenario; current portfolio snapshot remains unchanged" },
      ]},
      { id: "risk", title: "Risk evidence", metrics: [
        { label: "Risk score", value: "62 / 100", context: "Simulated presentation state; screening context only" },
        { label: "Volatility", value: "Elevated", context: "Simulated descriptor for this frontend mission" },
        { label: "Boundary pressure", value: "Price 1.3% above lower range" },
        { label: "Range stability", value: "Reduced" }, { label: "IL exposure", value: "Requires review" },
      ]},
      { id: "reward", title: "Fee context", metrics: [
        { label: "Displayed APR", value: "12.2%", context: "Historical mock display; not a forecast" },
        { label: "Fees observed", value: "$22.15" },
        { label: "Risk compensation", value: "Not established", context: "No new formula or recommendation is calculated" },
      ]},
      { id: "context", title: "Context", metrics: [
        { label: "Detection", value: "Simulated" }, { label: "Monitoring", value: "Not live" },
        { label: "Observation window", value: "Frontend scenario" }, { label: "Execution", value: "Read-only" },
      ]},
    ],
    summary: [
      { label: "Volatility", state: "ELEVATED", tone: "caution" },
      { label: "Range state", state: "NEAR LOWER EDGE", tone: "caution" },
      { label: "Fee compensation", state: "UNCLEAR", tone: "limited" },
      { label: "Data confidence", state: "SIMULATED", tone: "limited" },
      { label: "Investigation need", state: "OPEN", tone: "steady" },
    ],
    limitations: [
      "Storm Reef is a deterministic frontend simulation, not live market monitoring.",
      "The risk descriptors do not add or alter a financial formula.",
      "No alert, protection, transaction, withdrawal, or capital action is performed.",
    ],
  },
};

export const exampleExpiredMission: MissionRecord = {
  ...goldenCoveMission,
  id: "TH-GC-000",
  detectedAt: "2026-08-10T04:00:00.000Z",
  decisionAt: "2026-08-10T04:18:00.000Z",
  stance: "wait",
  reasoning: ["Range uncertainty", "Insufficient historical evidence"],
  status: "expired",
  laterObservation: "Later data showed that price moved outside the originally observed range. This does not score the earlier stance as correct or incorrect.",
};
