import math
import re
from collections import Counter
from typing import Iterable, List, Dict

from .models import RetrievalHit


TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+")


def tokenize(text: str):
    return [t.lower() for t in TOKEN_RE.findall(text)]


def vectorize(text: str) -> Counter:
    return Counter(tokenize(text))


def cosine_similarity(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    dot = sum(a[k] * b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class RetrievalEngine:
    def __init__(self, runbooks: Iterable[Dict], incidents: Iterable[Dict]):
        self.docs = []
        for runbook in runbooks:
            self.docs.append({
                "source_type": "runbook",
                "title": runbook["title"],
                "content": runbook["content"],
                "vec": vectorize(runbook["content"]),
            })
        for incident in incidents:
            text = incident["title"] + "\n" + incident["summary"] + "\n" + " ".join(incident.get("resolution", []))
            self.docs.append({
                "source_type": "historical_incident",
                "title": incident["title"],
                "content": text,
                "vec": vectorize(text),
            })

    def search(self, query: str, k: int = 5) -> List[RetrievalHit]:
        qvec = vectorize(query)
        scored = []
        for doc in self.docs:
            score = cosine_similarity(qvec, doc["vec"])
            scored.append((score, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        hits = []
        for score, doc in scored[:k]:
            snippet = doc["content"][:220].replace("\n", " ")
            hits.append(RetrievalHit(
                source_type=doc["source_type"],
                title=doc["title"],
                score=round(score, 4),
                snippet=snippet,
            ))
        return hits
