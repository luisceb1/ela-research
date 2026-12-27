"""Small SAM fixtures for testing CIGAR boundaries and equivalent placements."""
import unittest
from score import assess,parse_cigar,summarize


def fixture(score=0,secondary=0,q=60,cigar='50M823N51M',chrom='16'):
    def row(flag,x,other,c):
        return ['p0000',str(flag+secondary),chrom,str(x),str(q),c,'=',str(other),'0','*','*','AS:i:'+str(score)]
    return [row(99,70271923,70272830,cigar),row(147,70272830,70271923,'101M')]


class Tests(unittest.TestCase):
    def setUp(self):
        self.target={'events':{'AL'},'seq':'stub'}

    def test_exact(self):
        row=assess(fixture(),self.target)
        self.assertTrue(row['passed'] and row['anchored'])
        self.assertEqual(row['ends'],(('16','+',70271923),('16','-',70272930)))

    def test_offset(self):
        self.assertFalse(assess(fixture(cigar='51M823N50M'),self.target)['passed'])

    def test_deletion(self):
        self.assertFalse(assess(fixture(cigar='50M823D51M'),self.target)['passed'])

    def test_reverse_order(self):
        self.assertTrue(assess(fixture()[::-1],self.target)['passed'])

    def test_both_required(self):
        self.target['events'].add('AR')
        self.assertFalse(assess(fixture(),self.target)['passed'])

    def test_tie(self):
        self.assertFalse(assess(fixture()+fixture(secondary=256,chrom='7'),self.target)['passed'])
        self.assertTrue(assess(fixture()+fixture(-1,256,chrom='7'),self.target)['passed'])

    def test_mapq(self):
        for q,ok in [(0,False),(19,False),(20,True),(255,False)]:
            self.assertEqual(assess(fixture(q=q),self.target)['passed'],ok)

    def test_unknown_one_mate(self):
        rows=fixture()
        rows[1][4]="255"
        self.assertFalse(assess(rows,self.target)["passed"])

    def test_unmapped(self):
        pair=fixture()
        pair[0][1]='77'
        pair[1][1]='141'
        self.assertFalse(assess(pair,self.target)['passed'])

    def test_coordinates(self):
        end,ee,inside=parse_cigar(70271923,'3S50M823N87M3603N18M4S')
        self.assertEqual(end,70276503)
        self.assertEqual(ee,{'AL','AR'})
        self.assertEqual(inside,ee)

    def test_repeats(self):
        a=assess(fixture(),self.target)
        b=dict(a,seq='other')
        tab=summarize('blind','candidate','line',[a,a,b])
        self.assertEqual([tab[k] for k in ('passed','distinct_passed','endpoints','endpoints_multi_sequence')],[3,2,1,1])


if __name__=='__main__':unittest.main()
