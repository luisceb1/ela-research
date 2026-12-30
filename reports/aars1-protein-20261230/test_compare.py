import unittest
from compare import evaluate, read


class Matrix:
    def __init__(self, rows):
        self.values = rows


class Controls(unittest.TestCase):
    def test_strict_separation(self):
        self.assertEqual(evaluate([2]*4+[3]*4), (-1, -1, -1, "KD<CTL"))
        self.assertEqual(evaluate([3]*4+[2]*4), (1, 1, 1, "KD>CTL"))
        self.assertEqual(evaluate([1,1,1,2,2,3,3,3])[-1], "overlap")

    def test_omissions_can_reverse(self):
        d, low, high, sep = evaluate([0,5,5,5,4,4,4,4])
        self.assertLess(d,0)
        self.assertGreater(high,0)
        self.assertEqual(sep,"overlap")

    def test_bad_values_and_order(self):
        for v in ([1]*7, [1]*7+[float("nan")]):
            with self.assertRaises(ValueError):
                evaluate(v)
        with self.assertRaisesRegex(ValueError, "Column mismatch"):
            read(Matrix([["title"], ["GENE|Uniprot","CTL01","KD01"]]), 30)

    def test_duplicate(self):
        head = ["GENE|Uniprot"] + [f"{g}0{i}" for g in ("KD","CTL") for i in range(1,5)]
        r = ["AARS|P49588"]+[1]*8
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read(Matrix([["title"],head,r,r]),30)


if __name__ == "__main__":
    unittest.main()
