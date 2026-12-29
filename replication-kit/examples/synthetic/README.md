# Walk through a synthetic replication

All 15 attempts, times, names and links are fictional. Only the five frozen
questions L01–L05 are real study inputs. Keep these files separate from
research submissions.

1. From the repository root, run `cd replication-kit` and then
   `python validate.py examples/synthetic`. Expect 15 observations,
   13 candidates, 4 recommendations, 12 inline links and 13 source cards.
2. Find `demo-1-L01` in observations.csv. Follow the same run_id in
   entities.csv and links.csv. The candidate and recommendation each have
   ordinal 1 because order starts again for each role. The source card has
   a visible label but no captured destination.
3. Compare `demo-1-L05` (complete inspection with no entries) with
   `demo-3-L05` (quota limit, nothing assessed). Neither has derived rows.
   Only the first records an observed absence.
4. Inspect `demo-2-L04`. The partial run records a candidate and a source
   card. Inline links were unassessed, so their count is unknown.
5. In a copy, change the first status from `completed` to `complete` and
   validate the copy. The error should identify observations.csv line 2,
   the run ID and the allowed statuses.

Start a real study with the blank templates in the [kit](../../README.md).
