# Error Spike Runbook

1. Segment errors by endpoint, dependency, and build version.
2. Compare error spike start time with deploy and config changes.
3. If one path is responsible, rate limit or isolate that path.
4. Roll back if customer-facing impact is high and the issue is recent.
5. Maintain timeline and audit notes for every mitigation step.
