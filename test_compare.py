import unittest
from compare import evaluate, demo

class Tests(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(participant=p,window=y,truth=y,seconds=30,motion=y,
                        fused=y,masked='left' if y=='rest' else 'rest')
                   for p in 'ab' for y in ['rest','left']]

    def test_units(self):
        r,s=evaluate(self.rows)
        self.assertEqual(r[0][3],(0,100,120))
        self.assertEqual(s,(100,100,100))

    def test_equal_weight(self):
        more=[dict(row,window=row['window']+'2') for row in self.rows[:2]]
        for row in self.rows[2:]:
            row['masked']=row['truth']
        self.assertEqual(evaluate(self.rows+more)[1][0],50)

    def test_bad_input(self):
        for bad in [self.rows[1:],self.rows+self.rows,[dict(r,seconds='nan') for r in self.rows],
                    [dict(r,masked='') for r in self.rows],self.rows[:2]]:
            with self.assertRaises(ValueError):
                evaluate(bad)

    def test_determinism(self):
        self.assertEqual(evaluate(demo()),evaluate(reversed(list(demo()))))

