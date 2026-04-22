from typing import List, Tuple

from .models import Alert, MetricSnapshot, RetrievalHit


def _summarize_alerts(alerts: List[Alert]) -> Tuple[str, str, str]:
    primary = alerts[0]
    title = f"{primary.service} incident: {primary.name}"
    severity = max((a.severity for a in alerts), key=lambda s: {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(s, 0))
    summary = f"Multiple signals indicate a {severity} incident affecting {primary.service}. Primary trigger: {primary.description}."
    return title, primary.service, summary


def _infer_causes(alerts: List[Alert], metric: MetricSnapshot, logs: str) -> List[str]:
    causes = []
    lowered_logs = logs.lower()
    if metric.cpu_percent > 85:
        causes.append("CPU saturation is likely impacting request handling and increasing tail latency.")
    if metric.error_rate > 0.05:
        causes.append("Elevated application error rate suggests request failures or dependency instability.")
    if metric.p95_latency_ms > 1000:
        causes.append("High p95 latency indicates degraded request processing or downstream contention.")
    if "timeout" in lowered_logs or "timed out" in lowered_logs:
        causes.append("Timeout signatures in logs suggest downstream dependency slowness or connection pool exhaustion.")
    if metric.database_connections > 180:
        causes.append("Database connection pressure may be contributing to latency and error spikes.")
    if not causes:
        causes.append("Signals suggest a service regression that requires targeted investigation of recent changes and dependency health.")
    return causes


def _recommended_actions(metric: MetricSnapshot, logs: str, retrieval_hits: List[RetrievalHit]) -> List[str]:
    actions = []
    if metric.cpu_percent > 85:
        actions.append("Scale the affected service horizontally or temporarily increase compute allocation to reduce CPU pressure.")
    if metric.error_rate > 0.05:
        actions.append("Inspect recent deploys and compare failing request paths to determine whether rollback is required.")
    if metric.database_connections > 180:
        actions.append("Review database connection pool usage and shed non-critical background workloads if pool exhaustion is suspected.")
    if "timeout" in logs.lower():
        actions.append("Check downstream dependency health, retry budgets, and timeout configurations for the slow path.")
    for hit in retrieval_hits[:2]:
        actions.append(f"Review retrieved {hit.source_type} '{hit.title}' for service-specific recovery guidance.")
    deduped = []
    for action in actions:
        if action not in deduped:
            deduped.append(action)
    return deduped[:6]


def _rollback(metric: MetricSnapshot, alerts: List[Alert]) -> List[str]:
    plan = [
        "Pause risky changes and freeze non-essential deploys while triage is in progress.",
        "If incident started after a recent release, prepare a rollback to the last known healthy version.",
    ]
    if metric.error_rate > 0.05:
        plan.append("Route a smaller percentage of traffic to the affected path until error rate stabilizes.")
    if any(a.severity in {"critical", "high"} for a in alerts):
        plan.append("Escalate to on-call owner and open an incident channel with explicit ownership and status updates.")
    return plan


def _evidence(alerts: List[Alert], metric: MetricSnapshot, logs: str, hits: List[RetrievalHit]) -> List[str]:
    evidence = [
        f"Alert count: {len(alerts)} affecting service {metric.service}",
        f"CPU={metric.cpu_percent}%, ErrorRate={metric.error_rate}, p95={metric.p95_latency_ms}ms, DBConnections={metric.database_connections}",
    ]
    if "timeout" in logs.lower():
        evidence.append("Logs contain timeout-related messages.")
    if hits:
        evidence.append("Retrieved runbooks/incidents provide related operational guidance.")
    return evidence


def build_recommendation(alerts: List[Alert], metric: MetricSnapshot, logs: str, retrieval_hits: List[RetrievalHit]):
    title, service, summary = _summarize_alerts(alerts)
    causes = _infer_causes(alerts, metric, logs)
    actions = _recommended_actions(metric, logs, retrieval_hits)
    rollback = _rollback(metric, alerts)
    evidence = _evidence(alerts, metric, logs, retrieval_hits)

    confidence = 0.55
    if metric.cpu_percent > 85:
        confidence += 0.1
    if metric.error_rate > 0.05:
        confidence += 0.1
    if metric.p95_latency_ms > 1000:
        confidence += 0.1
    if retrieval_hits and retrieval_hits[0].score > 0.2:
        confidence += 0.1
    confidence = round(min(confidence, 0.95), 2)

    return {
        "incident_title": title,
        "service": service,
        "severity": max((a.severity for a in alerts), key=lambda s: {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(s, 0)),
        "summary": summary,
        "probable_root_causes": causes,
        "recommended_actions": actions,
        "rollback_and_containment": rollback,
        "evidence": evidence,
        "confidence": confidence,
    }
