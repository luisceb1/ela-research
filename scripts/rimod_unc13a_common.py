"""Shared junction scan for the rimod_unc13a_* aggregate scripts.

Extracted from four identical loops; behaviour (filter order, error text, streaming
order) is pinned by tests/test_rimod_unc13a_characterization.py.
"""
import io

import pyarrow.parquet as pq

CHR19_PREFIX = "full_rimod_parquets/chrom=chr19/"
REGION = (17641000, 17643500)


def parquet_members(archive):
    return [n for n in archive.namelist()
            if n.startswith(CHR19_PREFIX) and n.endswith(".parquet") and "/._" not in n]


def iter_event_rows(archive, names, columns, events, noninteger_message):
    """Yield (event, row) for minus-strand rows whose junction is in ``events``.

    ``events`` maps (start, end) -> label. Raises ValueError(noninteger_message)
    for in-region rows with a non-integral coordinate, as the original loops did.
    """
    low, high = REGION
    for name in names:
        with archive.open(name) as fh:
            table = pq.read_table(io.BytesIO(fh.read()), columns=columns)
        for row in table.to_pylist():
            start, end = row["start"], row["end"]
            if start is None or end is None or row["strand"] != "-":
                continue
            if not (low <= start <= high and low <= end <= high):
                continue
            if not (float(start).is_integer() and float(end).is_integer()):
                raise ValueError(noninteger_message)
            event = events.get((int(start), int(end)))
            if event is None:
                continue
            yield event, row
