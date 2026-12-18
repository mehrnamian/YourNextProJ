# ADR 002: GitHub Actions as the scan worker

- **Status:** Accepted provisionally under the Stage 1 timing waiver
- **Date:** 2026-12-18

## Context

Stage 1 evaluates whether GitHub Actions can run an installation-scoped repository scan
with acceptable dispatch delay and total duration. The original targets are about 50
repositories and measured dispatch timing. For the minimal implementation test, the
user approved scanning three registered public repositories and waiving both the
50-repository rate-limit validation and Actions timing measurement to speed delivery.
The three-repository result validates the local scan and evidence-comparison path only.
It does not establish Actions latency, 50-repository scale, or private-repository
access.

This repository is public. Workflow logs and summaries must therefore contain only
approved, non-sensitive metrics. Scan features are not uploaded as workflow artifacts.

## Options considered

1. **GitHub Actions:** Dispatchable workflow with no always-on worker. Dispatch delay
   and execution time should be measured before normal acceptance; this minimal test
   uses an explicit timing waiver for provisional use.
2. **Another free worker host:** Consider only if Actions fails the timing or
   operational criteria. Verify current free-tier quotas and payment-card requirements
   before selecting a provider.
3. **Defer the worker decision:** Run scans locally until enough evidence exists to
   choose a hosted worker.

## Measurements

| Measurement | Result |
|---|---|
| Repositories scanned | 3 (registered public repositories) |
| GraphQL query cost and REST billable requests | 2 GraphQL points; 27 billable REST requests |
| Share of hourly rate-limit budget used | 0.04% GraphQL and 0.54% REST for this sample; 50-repository target waived |
| Dispatch delay, median and worst case | Not measured; explicitly waived |
| Local scan duration | 16.125 seconds for one three-repository run |
| Label comparison | 19/19 competencies found; 100% recall, 79.2% precision |

## Decision

Provisionally retain GitHub Actions as the intended scan worker for the minimal test.
This is an implementation decision under the user's explicit timing waiver, not a
finding that Actions meets the dispatch or duration targets. Re-measure before relying
on Actions at larger scale or for a beta; reconsider if median queue delay exceeds two
minutes or median end-to-end time exceeds five minutes. Details and scope limitations
are recorded in the [Stage 1 report](../stages/stage-1.md).

## Consequences

The minimal test keeps Actions as the intended worker, but the workflow was not
dispatched and its operational performance remains unverified. It must not be treated
as a validated production service.
