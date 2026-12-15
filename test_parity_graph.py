import itertools
import random
import unittest
from functools import reduce
from operator import xor
from parity_graph import ParityGraph


def independent(n, edges):
    return any(all((assignment[u] ^ assignment[v]) == b for u,v,b in edges)
               for assignment in itertools.product((0,1), repeat=n))


class Tests(unittest.TestCase):
    def verify_cycle(self, cycle, given):
        self.assertTrue(cycle)
        self.assertEqual(reduce(xor, (edge[2] for edge in cycle)), 1)
        for (u,v,b), (w,_,_) in zip(cycle, cycle[1:] + cycle[:1]):
            self.assertEqual(v, w)
            self.assertTrue((u,v,b) in given or (v,u,b) in given)

    def test_graph_and_conflict(self):
        g=ParityGraph()
        good=[('r','g',1), ('g','b',1), ('b','u',0)]
        for e in good:
            self.assertTrue(g.add(*e))
        self.assertIsNone(g.contradiction)
        self.assertFalse(g.add('u','r',1))
        cycle=g.contradiction
        self.verify_cycle(cycle, good+[('u','r',1)])
        self.assertFalse(g.add('fresh',None,0))
        self.assertEqual(g.contradiction,cycle)

    def test_self_and_duplicate(self):
        g=ParityGraph()
        self.assertTrue(g.add(None,None,0))
        self.assertTrue(g.add(1,2,0))
        self.assertTrue(g.add(2,1,0))
        self.assertFalse(g.add(None,None,1))
        self.assertEqual(g.contradiction,((None,None,1),))

    def test_invalid(self):
        for v in (True,-1,2,0.0):
            with self.assertRaises(ValueError):ParityGraph().add(1,2,v)

    def test_differential(self):
        rng=random.Random(133609)
        for _ in range(1600):
            n=rng.randrange(1,8)
            g=ParityGraph()
            edges=[]
            for _ in range(rng.randrange(1,14)):
                a=(rng.randrange(n),rng.randrange(n),rng.randrange(2))
                edges.append(a)
                self.assertEqual(g.add(*a),independent(n,edges))
                if g.contradiction is not None:
                    self.verify_cycle(g.contradiction, edges)


if __name__=='__main__':
    unittest.main()
