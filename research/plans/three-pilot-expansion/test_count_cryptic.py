"""Offline unit tests for count_cryptic. Synthetic SJ.out.tab only; no network or data."""
import io, json, os, tempfile, unittest
import count_cryptic as cc

HERE = os.path.dirname(__file__)
J = os.path.join(HERE, "junctions.json")


def write_sj(rows):
    fd, path = tempfile.mkstemp(suffix=".tab"); os.close(fd)
    with open(path, "w") as fh:
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")
    return path


class TestCount(unittest.TestCase):
    def setUp(self):
        self.targets = cc.load_targets(J)

    def test_positive_like(self):
        # STMN2 cryptic present (79) + canonical (332); UNC13A both flanks present
        sj = write_sj([
            ["chr8", 79611215, 79616821, 1, 1, 0, 79, 0, 61],
            ["chr8", 79611215, 79636801, 1, 1, 1, 332, 0, 70],
            ["chr19", 17641557, 17642413, 2, 1, 0, 12, 0, 40],
            ["chr19", 17642542, 17642844, 2, 1, 0, 9, 1, 35],
            ["chr19", 17641557, 17642844, 2, 1, 1, 150, 0, 70],
            ["chr8", 1, 2, 1, 1, 1, 5, 0, 10],  # noise
        ])
        res = cc.count(sj, self.targets)
        os.remove(sj)
        self.assertEqual(res["STMN2"]["cryptic_uniq"], 79)
        self.assertEqual(res["STMN2"]["canonical"]["uniq"], 332)
        self.assertEqual(res["STMN2"]["cryptic"]["motif"], 1)
        self.assertEqual(res["STMN2"]["cryptic"]["annotated"], 0)
        # UNC13A inclusion = min of the two flanks
        self.assertEqual(res["UNC13A"]["cryptic_uniq"], 9)
        self.assertEqual(res["UNC13A"]["canonical"]["uniq"], 150)

    def test_negative_like(self):
        # only canonical junctions; no cryptic rows at all
        sj = write_sj([
            ["chr8", 79611215, 79636801, 1, 1, 1, 306, 0, 70],
            ["chr19", 17641557, 17642844, 2, 1, 1, 140, 0, 70],
        ])
        res = cc.count(sj, self.targets)
        os.remove(sj)
        self.assertEqual(res["STMN2"]["cryptic_uniq"], 0)
        self.assertEqual(res["UNC13A"]["cryptic_uniq"], 0)
        self.assertEqual(res["STMN2"]["canonical"]["uniq"], 306)

    def test_gzip_and_offbyone(self):
        import gzip
        fd, path = tempfile.mkstemp(suffix=".gz"); os.close(fd)
        with gzip.open(path, "wt") as fh:
            # one base off -> must NOT match the frozen cryptic coordinate
            fh.write("chr8\t79611216\t79616821\t1\t1\t0\t50\t0\t61\n")
        res = cc.count(path, self.targets)
        os.remove(path)
        self.assertEqual(res["STMN2"]["cryptic_uniq"], 0)


if __name__ == "__main__":
    unittest.main()
