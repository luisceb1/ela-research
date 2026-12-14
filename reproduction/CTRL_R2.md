# CTRL_R2 recovery compatibility

The IPv4, final and resume entry points share copy, transfer, verification and
wall-clock monitoring in `scripts/ctrl_r2_common.py`. Each stage still owns its
failure record, limits, acceptance policy and inspection of its immediate predecessor.
The elapsed-clock variant retains its separate CLOCK_BOOTTIME policy.

New execution and worker validation require the current code identity, including the
common module. Historical reads may also match the complete pre-extraction snapshot
at `a87cf5eba0172f8c337a4fbd84c8a5eb3f770cee`. The latter comparison substitutes
only pinned source digests in a separate expected dictionary. All remaining files,
Python identity, decoder, reference inputs and stage-specific validation still apply.
No historical receipt is rewritten. To reproduce the earlier executable itself,
use that commit with the original environment and receipts.

The offline suite checks that the historical identity fails normal dispatch validation,
that mixed revisions fail and that changed offsets remain invalid. Synthetic tests
exercise local recovery transfers. They do not retrieve research data.
