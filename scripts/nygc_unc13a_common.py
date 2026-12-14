"""Shared chr19 UNC13A-window row scan for the nygc_unc13a_* scripts.

pyarrow is imported lazily so modules that only need metadata helpers stay importable
without it. Behaviour is pinned by tests/test_nygc_unc13a_characterization.py.
"""
import io

LOW, HIGH = 17641000, 17643500
PREFIX = "parquets/"


def parquet_members(archive, as_info=False):
    items = archive.infolist() if as_info else archive.namelist()
    return [i for i in items
            if (i.filename if as_info else i).startswith(PREFIX)
            and (i.filename if as_info else i).endswith(".parquet")
            and "/._" not in (i.filename if as_info else i)]


def window_rows(archive, member, columns):
    """Yield minus-strand chr19 rows with start and end inside [LOW, HIGH].

    ``columns`` must include chrom, strand, start and end. Row groups are read one at a time.
    """
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    with archive.open(member) as handle:
        parquet = pq.ParquetFile(io.BytesIO(handle.read()))
    for group in range(parquet.num_row_groups):
        table = parquet.read_row_group(group, columns=columns)
        mask = pc.and_(
            pc.and_(pc.equal(table["chrom"], "chr19"), pc.equal(table["strand"], "-")),
            pc.and_(
                pc.and_(pc.greater_equal(table["start"], LOW), pc.less_equal(table["start"], HIGH)),
                pc.and_(pc.greater_equal(table["end"], LOW), pc.less_equal(table["end"], HIGH))))
        yield from table.filter(mask).to_pylist()
