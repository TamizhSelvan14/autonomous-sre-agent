from dataclasses import dataclass, asdict
from typing import List, Dict, Any


@dataclass
class Alert:
    name: str
    severity: str
    service: str
    description: str


@dataclass
class MetricSnapshot:
    service: str
    cpu_percent: float
    memory_percent: float
    error_rate: float
    p95_latency_ms: float
    database_connections: int


@dataclass
class RetrievalHit:
    source_type: str
    title: str
    score: float
    snippet: str


@dataclass
class TriageResult:
    run_id: int
    incident_title: str
    service: str
    severity: str
    summary: str
    probable_root_causes: List[str]
    recommended_actions: List[str]
    rollback_and_containment: List[str]
    evidence: List[str]
    retrieved_context: List[RetrievalHit]
    confidence: float
    status: str

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["retrieved_context"] = [asdict(hit) for hit in self.retrieved_context]
        return payload
