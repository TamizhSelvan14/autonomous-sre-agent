# Database Latency and Connection Pressure

1. Check active connection count and pool saturation.
2. Identify slow queries or retry storms.
3. Reduce non-critical traffic if the primary database is under contention.
4. Validate timeout and retry settings on dependent services.
5. If needed, recycle unhealthy workers after traffic is stabilized.
