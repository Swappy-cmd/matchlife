import unittest
from algorithms import ford_fulkerson, edmonds_karp, greedy, brute_force_size, valid_matching
from data import compatible

def nodes(prefix, n): return [{"id": f"{prefix}{i}"} for i in range(n)]

class MatchingTests(unittest.TestCase):
    def test_simplified_abo_rh_rules(self):
        self.assertTrue(compatible("O-", "AB+"))
        self.assertTrue(compatible("A+", "AB+"))
        self.assertFalse(compatible("B+", "A+"))
        self.assertFalse(compatible("O+", "O-"))
    def test_greedy_trap(self):
        r, d = nodes("R",2), nodes("D",2); e={("R0","D0"),("R0","D1"),("R1","D0")}
        self.assertEqual(greedy(r,d,e)["size"],1)
        for alg in (ford_fulkerson,edmonds_karp):
            z=alg(r,d,e); self.assertEqual(z["size"],2); self.assertTrue(valid_matching(z,r,d,e))
    def test_bruteforce_oracle(self):
        r,d=nodes("R",3),nodes("D",3)
        for mask in range(1<<9):
            e={(f"R{i}",f"D{j}") for i in range(3) for j in range(3) if mask & (1<<(i*3+j))}
            expected=brute_force_size(r,d,e)
            a,b=ford_fulkerson(r,d,e),edmonds_karp(r,d,e)
            self.assertEqual(a["size"],expected); self.assertEqual(b["size"],expected)
            self.assertTrue(valid_matching(a,r,d,e)); self.assertTrue(valid_matching(b,r,d,e))

if __name__ == "__main__": unittest.main()
