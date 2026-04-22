import json
from pathlib import Path
from typing import List

from .models import Alert, MetricSnapshot


def load_alerts(data_dir: Path) -> List[Alert]:
    with (data_dir / "alerts.json").open() as f:
        raw = json.load(f)
    return [Alert(**item) for item in raw]


def load_metrics(data_dir: Path) -> List[MetricSnapshot]:
    with (data_dir / "metrics.json").open() as f:
        raw = json.load(f)
    return [MetricSnapshot(**item) for item in raw]


def load_logs(data_dir: Path) -> str:
    return (data_dir / "logs.txt").read_text()


def load_incidents(data_dir: Path):
    with (data_dir / "incidents.json").open() as f:
        return json.load(f)


def load_runbooks(data_dir: Path):
    runbooks = []
    for path in sorted((data_dir / "runbooks").glob("*.md")):
        runbooks.append({"title": path.stem, "content": path.read_text()})
    return runbooks
