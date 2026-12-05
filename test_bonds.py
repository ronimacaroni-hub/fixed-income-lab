import unittest
from bonds import analytics, solve_ytm

class BondTests(unittest.TestCase):
    def test_par_and_ytm(self):
        for m in (1,2,4):
            self.assertAlmostEqual(analytics(1000,.06,5,.06,m)['price'],1000,8)
            self.assertAlmostEqual(solve_ytm(950,1000,.06,5,m),
                                   solve_ytm(analytics(1000,.06,5,solve_ytm(950,1000,.06,5,m),m)['price'],1000,.06,5,m),10)
    def test_zero_coupon(self):
        r=analytics(1000,0,5,.07,2)
        self.assertAlmostEqual(r['price'],1000/1.035**10,8)
        self.assertAlmostEqual(r['macaulay'],5,10)
    def test_derivatives(self):
        y=.07; h=.00001
        a=analytics(1000,.06,5,y); up=analytics(1000,.06,5,y+h)['price']; down=analytics(1000,.06,5,y-h)['price']
        self.assertAlmostEqual((down-up)/(2*h*a['price']),a['modified'],6)
        self.assertAlmostEqual((up-2*a['price']+down)/(h*h*a['price']),a['convexity'],3)
        self.assertGreater(down,a['price']); self.assertLess(up,a['price'])
    def test_inversion(self):
        for y in (-.02,0,.05,.25):
            p=analytics(1000,.04,7,y,2)['price']
            self.assertAlmostEqual(solve_ytm(p,1000,.04,7,2),y,9)
    def test_invalid(self):
        for args in [(0,.05,5,.05,2),(1000,.05,1.2,.05,2)]:
            with self.assertRaises(ValueError): analytics(*args)

if __name__=='__main__': unittest.main()
