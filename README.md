# Autonomous SRE Agent

A lightweight, runnable MVP of an AI-assisted incident triage platform.

It ingests alerts, logs, and metrics, retrieves relevant runbooks and historical incidents, generates structured remediation recommendations, stores an audit trail, and supports operator approval / rejection workflows.

## Why this project exists

Real SRE work is not just about detecting incidents. Teams also need to:
- gather context from multiple signals
- search runbooks and similar historical incidents
- propose remediation steps
- keep a human in the loop before executing changes
- preserve an audit trail of decisions

This project focuses on that orchestration/runtime layer.

## Stack
- Python 3.10+
- SQLite for audit trail and triage history
- JSON / JSONL / Markdown for sample alerts, metrics, logs, runbooks, and historical incidents
- Lightweight lexical retrieval engine (bag-of-words cosine similarity)
- Rule-based recommendation engine with structured remediation output
- CLI approval workflow for human-in-the-loop operations

## Project structure
```
autonomous_sre_agent_project/
  main.py
  requirements.txt
  README.md
  sample_data/
    alerts.json
    metrics.json
    logs.txt
    incidents.json
    runbooks/
      high_cpu.md
      database_latency.md
      error_spike.md
  src/autonomous_sre_agent/
    __init__.py
    audit.py
    ingest.py
    retrieval.py
    decision.py
    runtime.py
    models.py
```

## How to run
```bash
python3 main.py seed-demo --db sre_agent.db
python3 main.py triage --data-dir sample_data --db sre_agent.db
python3 main.py list-events --db sre_agent.db
python3 main.py approve --db sre_agent.db --run-id 1 --actor tamizh --decision approve --notes "Reviewed and approved for handoff"
```

## What the commands do
- `seed-demo`: initializes the SQLite database
- `triage`: ingests alerts/logs/metrics, retrieves context, generates recommendations, and writes a pending audit record
- `list-events`: prints saved triage runs
- `approve`: updates a triage run with human approval or rejection

## Outputs
Each triage run produces:
- incident summary
- probable root causes
- evidence used
- retrieved runbooks / historical incidents
- recommended actions
- rollback / containment steps
- confidence score
- audit trail stored in SQLite

## Limitations
- The recommendation engine is deterministic / rule-based in this MVP
- Retrieval is lexical, not embedding-based
- No live integrations with Datadog / Grafana / PagerDuty yet
- No automatic remediation execution

## Future work
- Add LangGraph orchestration
- Add Qdrant or another vector database
- Add OpenAI / Anthropic inference adapter
- Add FastAPI UI/API layer
- Add policy engine for safe auto-remediation
