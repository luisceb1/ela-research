"""Small deterministic tests of withholding, double counting and direction."""
import unittest
from analyse import LINES, compare, perm, fraction


class Rules(unittest.TestCase):
    def setUp(self):
        self.data={}
        for l in LINES:
            for a,is_treated in [('TARDBP',True),('Scramble',False)]:
                self.data[l,a]=dict(AB=100,SB=30,S0=10*is_treated,AL=3*is_treated,AR=2*is_treated,both=int(is_treated))

    def result(self,drop=False):
        return compare(self.data,'full',16,'TARDBP','Scramble',drop)

    def test_exact_threshold(self):
        self.assertEqual(self.result()['decision'],'passes')
        self.assertEqual(self.result()['perm_dir'],1)
        self.assertEqual(self.result()['perm_two'],2)

    def test_coverage(self):
        for k,x in [('AB',99),('SB',29)]:
            data=self.data['CTRL1','Scramble']
            value=data[k]
            data[k]=x
            t=self.result()
            self.assertEqual((t['eligible'],t['decision'],t['delta']),(3,'coverage',None))
            data[k]=value

    def test_response(self):
        self.data['CTRL3','TARDBP']['S0']=0
        self.assertEqual(self.result()['decision'],'control_failed')

    def test_one_pair_two_edges(self):
        self.assertEqual(self.result(True)['treated_bilateral'],0)
        self.assertEqual(self.result(True)['decision'],'not_met')
        self.assertAlmostEqual(fraction(self.data['CTRL4','TARDBP'],True),3/203)

    def test_sign_ties(self):
        self.assertEqual(perm([0,0,0,0]),dict(perm_dir=16,perm_two=16))

    def test_leave_one_line_out(self):
        self.data['CTRL5','Scramble'].update(AL=9,AR=9)
        self.assertEqual(self.result()['bilateral_up'],3)
        self.assertGreater(self.result()['delta'],0)
        self.assertLess(self.result()['omit_CTRL1'],0)
        self.assertEqual(self.result()['decision'],'not_met')


if __name__=='__main__':
    unittest.main()
