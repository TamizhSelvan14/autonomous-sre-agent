from pathlib import Path

from .audit import AuditStore
from .decision import build_recommendation
from .ingest import load_alerts, load_metrics, load_logs, load_incidents, load_runbooks
from .models import TriageResult
from .retrieval import RetrievalEngine


def run_triage(data_dir: Path, store: AuditStore) -> TriageResult:
    alerts = load_alerts(data_dir)
    metrics = load_metrics(data_dir)
    logs = load_logs(data_dir)
    incidents = load_incidents(data_dir)
    runbooks = load_runbooks(data_dir)

    primary_metric = metrics[0]
    query = " ".join([
        primary_metric.service,
        alerts[0].name,
        alerts[0].description,
        f"cpu {primary_metric.cpu_percent}",
        f"latency {primary_metric.p95_latency_ms}",
        logs[:300],
    ])

    retrieval = RetrievalEngine(runbooks, incidents)
    hits = retrieval.search(query, k=5)

    recommendation = build_recommendation(alerts, primary_metric, logs, hits)
    run_id = store.save_run(recommendation)

    return TriageResult(
        run_id=run_id,
        incident_title=recommendation["incident_title"],
        service=recommendation["service"],
        severity=recommendation["severity"],
        summary=recommendation["summary"],
        probable_root_causes=recommendation["probable_root_causes"],
        recommended_actions=recommendation["recommended_actions"],
        rollback_and_containment=recommendation["rollback_and_containment"],
        evidence=recommendation["evidence"],
        retrieved_context=hits,
        confidence=recommendation["confidence"],
        status="PENDING",
    )
