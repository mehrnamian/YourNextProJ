# Stage 1 report: scan spike

## Status

**Complete for the approved three-repository minimal full-cycle test; original scale
and Actions-timing criteria explicitly waived.** To speed implementation, the user
approved using the three registered public repositories instead of 20 and waiving the
50-repository rate-limit and Actions timing measurements. The scan confirmed the
installation contains exactly the three labeled public repositories; all three were
scanned and compared against local labels. Results validate this small end-to-end
sample only; they do not establish representative accuracy, 50-repository scale, or
Actions latency. The public-only sample also does not validate private-repository
access.

The `scan-worker` workflow is available on the default branch. The local full-cycle
scan authenticated through the read-only App installation; see the [scan runbook](../../spikes/stage1/RUNBOOK.md)
for repeatable setup and workflow dispatch instructions.

## Success criteria

| Criterion | Result | Evidence | Notes |
|---|---|---|---|
| Scan about 50 repositories using less than 20% of the hourly rate-limit budget | Not yet measured | `spikes/stage1/run_scan.py`; `workers/analysis/rate_limit.py` | User-approved waiver for the minimal test. Three repos used 2 GraphQL points and 27 billable REST requests (0.54% of a 5,000-request REST limit); this does not establish usage for 50 repos. |
| Find at least 80% of manually labeled competencies | Pass | `spikes/stage1/compare_labels.py`; `spikes/stage1/labels/labels.yaml` (local only) | 19/19 labeled competencies found (100% recall) across the three-repo waiver sample; exploratory, not representative. Precision was 79.2%. |
| Median dispatch-to-completion time below five minutes | Not yet measured | `spikes/stage1/dispatch_and_time.py` | User-approved waiver; no claim is made that Actions meets the latency target. |
| Automated tests reject unsafe log fields and strings | Pass | `test_safe_log_emits_only_allowed_fields`; `test_safe_log_rejects_unknown_fields_and_unsafe_values`; `test_safe_log_obfuscates_user_supplied_job_id`; `test_scan_pipeline_logs_no_source_or_repository_identifiers`; `test_scan_runner_suppresses_httpx_request_urls`; `test_worker_analysis_forbids_direct_print_and_logging_calls` | The first scan exposed HTTPX request URLs in console logs. The runner now suppresses those informational logs; the regression test passes and the repeat scan output contained no repository names or paths. |
| Store no repository source or file contents; retain extracted features only | Pass | `test_scan_pipeline_logs_no_source_or_repository_identifiers`; `test_rest_file_content_is_capped_before_evidence_extraction`; `test_graphql_paginates_and_rest_uses_etag_only`; `.gitignore` | The repeat scan used temporary feature output that was removed after comparison; no source or file contents were stored. |
| Record whether Actions remains the worker | Pass | [ADR 002](../adr/002-actions-as-worker.md) | Provisional decision: retain Actions for the minimal test; latency remains unmeasured under the approved waiver. |

## Validation performed

- Python 3.12.3: 22 automated tests passed locally.
- Ruff lint: passed.
- Mypy type checking: passed.
- GitHub Actions CI: passed on the Stage 1 branch in workflow run
  [39700891094](https://github.com/mehrnamian/YourNextProJ/actions/runs/39700891094).
- The Actions scan workflow has not been dispatched.
- Fresh installation-scoped local scan: 3 repositories, 30 evidence items, completed
  in 16,125 ms without stopping at the budget guard.
- The installation contained the three labeled public repositories; no private
  repository was included in this minimal test.
- API usage: 1 GraphQL request, cost 2 points, 4,994 remaining of 5,000; 27 billable
  REST requests, 4,979 remaining of 5,000. The REST usage is 0.54% of the hourly
  limit for this three-repository sample.
- Label comparison: 19 of 19 competencies found (100% recall); precision 79.2%.
  This is the explicitly waived minimal sample and is not a representative estimate.
- Evidence extraction now records file-pattern matches only for allowlisted files that
  were actually fetched. Test files, workflows, Kubernetes manifests, IaC, and Docker
  configuration are included in the allowlist; unrelated source files are excluded.
- The workflow timing utility now allows the workflow's full 15-minute timeout window
  instead of treating 180 seconds as a complete dispatch wait.
- User-approved sample-size waiver: use the three registered public repositories
  instead of 20 to speed implementation and validate the minimal full cycle. The
  original sample size remains the target for representative accuracy measurement.
- User-approved waivers: defer the 50-repository rate-limit validation and Actions
  dispatch-timing measurement for this implementation cycle.
- The initial live scan exposed repository URLs through HTTPX informational request
  logs. The runner now suppresses those request logs; the regression test and repeat
  scan verified the fix.

## Data handling and implementation

- GraphQL is used for paginated installation repository metadata. ETags and
  `If-None-Match` are used only for REST requests.
- The local ETag cache contains URL hashes and ETags, not URLs, response bodies,
  repository names, or file paths.
- At most ten allowlisted files of up to 256 KiB each are fetched from a repository.
  File contents are processed in memory and discarded after evidence extraction.
- Feature records use an opaque SHA-256 repository key and contain extracted
  competencies, not source contents or repository names.
- Local feature output, ETag cache, and custom label files are excluded from version
  control. The Actions workflow uploads no scan output.
- User-supplied job identifiers are hashed before being written to logs or workflow
  summaries.
- The pandas and language-specific testing signals require package, test-file, or
  specific-topic evidence; language share alone is not treated as evidence of pandas
  use or tests. Signal definitions are included in the feature-cache fingerprint so
  taxonomy changes trigger fresh extraction.
- The fresh three-repository scan supersedes the earlier pilot comparison. The
  feature-only records used for the reported metrics were generated in a temporary
  directory and removed after comparison.

## Deferred measurements

The three-repository scan and label comparison are complete under the approved
waivers. Revisit 50-repository rate-limit use, Actions dispatch timing, and the
representative 20-repository accuracy study before relying on scale or latency claims.

No remaining blockers for the approved minimal test. The scan-worker workflow was not
dispatched; Actions latency is explicitly waived and the provisional worker decision
is recorded in ADR 002.
