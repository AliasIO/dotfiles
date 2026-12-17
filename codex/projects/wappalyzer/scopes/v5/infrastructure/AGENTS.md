# v5 infrastructure

Treat existing staff-prefixed stacks and their data as production. Use `wappalyzer-v5-operations` for deployment, incident and migration work. Locate the service owner, template or generator, matching tests and active bindings before changing a resource. Verify the rendered change as well as its source.

Keep one authoritative writer per workflow. Preserve idempotency, stable customer identifiers, credit ownership and replay evidence. Check scope, counts and anomalies in import previews before any authorized apply. Keep private exports outside repositories in a mode-0700 directory. Omit personal data, keys and tokens from logs and reports.

Customer traffic, billing changes, outbound messages, data removal and legacy teardown each need matching authority. Follow current service gates in `docs/cutover-playbook.md`. Keep unrelated workflows available when one operation is blocked.

## Cost and capacity

- Separate Tier 1 serving paths (`workspace`, `api`, `public-crawl`, `monthly-reader`) from Tier 2 async/batch pipelines (`daily-crawl`, `observation-archive`, `crux`, `hostname-journal`, backfills). Protect latency and availability on Tier 1 (prefer Savings Plans, caching and dropping uncredited/4xx work over starving capacity); optimize Tier 2 aggressively with multi-AZ Graviton Spot (`MinvCpus: 0`) and On-Demand fallback.
- Batch hot-path writes: never emit per-request or per-host S3 PUTs, SQS sends or DynamoDB writes inside crawl loops or uncredited/4xx API paths. Gate target capture on positive credits where applicable and coalesce worker sightings.
- Do not use CodeBuild `LARGE`/`XLARGE` for >15-minute data or publication jobs; run them on Graviton Spot AWS Batch or EC2.
- On DynamoDB tables over 1M items, default GSIs to `KEYS_ONLY` or minimal `INCLUDE`; avoid `ProjectionType: ALL` unless serving read QPS requires it.
- Treat emergency capacity bumps (`MinSize`, memory, instance size) during incidents as temporary mitigations requiring a root-cause/autoscaling follow-up. Tag one-off and backfill compute with `Billing=one-off` and `Workload`, diversify Spot across AZs, and log loudly on any On-Demand fallback.
