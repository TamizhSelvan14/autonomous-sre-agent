# High CPU Runbook

1. Confirm whether the CPU spike is isolated to one service or fleet-wide.
2. Compare request volume, recent deploys, and autoscaling events.
3. If CPU is saturating and latency is climbing, scale out the service.
4. Inspect hot endpoints and background jobs consuming excess CPU.
5. If a recent release correlates with the spike, prepare rollback.
