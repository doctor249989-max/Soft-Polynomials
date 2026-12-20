"""Reproduce the six participants in the cash withdrawal example.

Run from the repository root with python -m examples.bank_example.
"""

from itertools import combinations

from approval_model import approval_decision, build_approval_model


def main():
    r, n = 2, 3
    participants, layers, semigroup, universe, f, _, _ = build_approval_model(r, n)
    roles = {
        "s_0": "Customer",
        "s_1": "Cleaning staff",
        "s_2": "Security guard",
        "ell_1": "Teller",
        "ell_2": "Cashier",
        "ell_3": "Branch manager",
    }
    _, values, _ = approval_decision(r, n, participants)
    print(f"|P| = {len(participants)}, |S| = {len(semigroup)}, |U| = {len(universe)}")
    print("Participant | Role | Image | Evaluation")
    for p in participants:
        print(f"{p} | {roles[p]} | {sorted(f[p, 1])} | {sorted(values[p])}")

    print("\nOmitting one approval layer while everyone else participates")
    for layer in layers:
        _, _, missing = approval_decision(r, n, set(participants) - {layer})
        print(f"{roles[layer]} absent | Missing {sorted(missing)}")

    approved_count = 0
    for size in range(len(participants) + 1):
        for active in combinations(participants, size):
            approved, _, _ = approval_decision(r, n, active)
            approved_count += int(approved)
    print(f"\nApproved subsets = {approved_count} of {2**len(participants)}")


if __name__ == "__main__":
    main()
