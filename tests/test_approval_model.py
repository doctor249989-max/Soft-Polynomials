"""Finite checks of the soft polynomial model using only the standard library."""

from itertools import combinations, product
import unittest

from approval_model import approval_decision, build_approval_model, evaluate


class ApprovalModelTests(unittest.TestCase):
    def test_semigroup_and_soft_set(self):
        for r, n in product(range(1, 6), repeat=2):
            with self.subTest(r=r, n=n):
                P, layers, S, U, f, poly, mul = build_approval_model(r, n)
                self.assertEqual(len(P), r + n + 1)
                self.assertEqual(len(layers), n)
                self.assertEqual(len(S), r + 1 + n * (n + 1) // 2)
                self.assertEqual(set(S), set(f))
                self.assertEqual(len(U), r + n * (n + 1) // 2)
                self.assertEqual(set().union(*f.values()), U)
                self.assertEqual(len({frozenset(v) for v in f.values()}), len(S))
                self.assertEqual(len(poly), n + 1)
                self.assertIn(f"u_{n},{n}", poly[n])
                for x, y in product(S, repeat=2):
                    self.assertEqual(mul(x, y), mul(y, x))
                    self.assertGreaterEqual(f[mul(x, y)], f[x] & f[y])
                for x, y, z in product(S, repeat=3):
                    self.assertEqual(mul(mul(x, y), z), mul(x, mul(y, z)))

    def test_evaluations_and_all_participant_subsets(self):
        checked = 0
        for r, n in product(range(1, 6), repeat=2):
            with self.subTest(r=r, n=n):
                P, layers, _, U, f, poly, mul = build_approval_model(r, n)
                for p in P:
                    power = (p, 1)
                    for _ in range(1, n):
                        power = mul(power, (p, 1))
                    self.assertEqual(evaluate(p, f, poly, mul), {"u_0"} | f[power])
                approved_count = 0
                for k in range(len(P) + 1):
                    for A in combinations(P, k):
                        approved, values, missing = approval_decision(r, n, A)
                        self.assertEqual(set(values), set(A))
                        self.assertEqual(missing, U - set().union(*values.values()))
                        self.assertEqual(approved, set(layers).issubset(A), A)
                        approved_count += int(approved)
                        checked += 1
                self.assertEqual(approved_count, 2 ** (r + 1))
        self.assertEqual(checked, 7688)

    def test_bank_evaluations_and_missing_layers(self):
        P, layers, _, U, _, _, _ = build_approval_model(2, 3)
        approved, values, missing = approval_decision(2, 3, P)
        self.assertTrue(approved)
        self.assertEqual(missing, set())
        self.assertEqual(values, {
            "s_0": {"u_0"},
            "s_1": {"u_0"},
            "s_2": {"u_0", "v_2"},
            "ell_1": {"u_0", "v_2", "u_1,1"},
            "ell_2": {"u_0", "v_2", "u_2,1", "u_2,2"},
            "ell_3": {"u_0", "v_2", "u_3,1", "u_3,2", "u_3,3"},
        })
        for i, layer in enumerate(layers, 1):
            ok, _, omitted = approval_decision(2, 3, set(P) - {layer})
            self.assertFalse(ok)
            self.assertEqual(omitted, {f"u_{i},{j}" for j in range(1, i + 1)})
        self.assertEqual(approval_decision(2, 3, [])[2], U)

    def test_bank_minimum_degree_with_fixed_constant(self):
        P, _, _, U, f, poly, mul = build_approval_model(2, 3)
        # Empty coefficients are included. This covers degrees 0, 1 and 2.
        checked = 0
        for linear, quadratic in product(f.values(), repeat=2):
            candidate = [f["s_0", 1], linear, quadratic]
            covered = set().union(*(evaluate(p, f, candidate, mul) for p in P))
            self.assertNotIn("u_3,3", covered)
            checked += 1
        self.assertEqual(checked, 81)
        self.assertEqual(set().union(*(evaluate(p, f, poly, mul) for p in P)), U)

    def test_inputs_and_boundary_cases(self):
        for r, n in [(0, 1), (1, 0), (-1, 2), (True, 1), (1, 1.5)]:
            with self.assertRaises(ValueError):
                build_approval_model(r, n)
        with self.assertRaises(ValueError):
            approval_decision(1, 1, ["ell_2"])
        self.assertFalse(approval_decision(1, 1, [])[0])
        self.assertTrue(approval_decision(1, 1, ["ell_1"])[0])
        self.assertEqual(approval_decision(1, 1, ["ell_1", "ell_1"]),
                         approval_decision(1, 1, ["ell_1"]))


if __name__ == "__main__":
    unittest.main()
