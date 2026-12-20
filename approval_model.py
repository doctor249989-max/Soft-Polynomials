"""Soft polynomial approval model, Steps 1 through 5.

Run with Python 3.8 or later. No external packages or input files are needed.
The inputs are the number r of staff members without approval authority,
the number n of approval layers, and the set A of active participants.
Use s_0 for the customer, s_1 through s_r for the staff members, and
ell_1 through ell_n for the layers. Use --active alone for the empty set.

The decision is computed from the polynomial evaluations. The program
models a set of participants and does not execute a financial transaction.
"""

import argparse


def build_approval_model(r, n):
    """Construct the ordered participants, semigroup, soft set and polynomial."""
    if any(type(k) is not int or k < 1 for k in (r, n)):
        raise ValueError("r and n must be positive integers")

    # Step 1. Each element (p, a) represents the power p^a.
    staff = [f"s_{q}" for q in range(1, r + 1)]
    layers = [f"ell_{i}" for i in range(1, n + 1)]
    P = ["s_0"] + staff + layers
    rank = {p: i for i, p in enumerate(P)}
    depth = dict.fromkeys(P, 1)
    depth.update({p: i for i, p in enumerate(layers, 1)})
    S = [(p, a) for p in P for a in range(1, depth[p] + 1)]

    def mul(x, y):
        p, a = x
        q, b = y
        if p == q:
            return (p, min(a + b, depth[p]))
        return x if rank[p] > rank[q] else y

    # Step 2. The universal set U and the approximation function f_S.
    V = {f"v_{q}" for q in range(2, r + 1)}
    U = {"u_0"} | V | {f"u_{i},{j}" for i in range(1, n + 1)
                       for j in range(1, i + 1)}
    f = {("s_0", 1): {"u_0"}, ("s_1", 1): set()}
    for q in range(2, r + 1):
        f[(f"s_{q}", 1)] = {f"v_{q}"}
    for i, layer in enumerate(layers, 1):
        for a in range(1, i + 1):
            f[(layer, a)] = V | {f"u_{i},{j}" for j in range(1, a + 1)}

    # Step 3. poly[i] is the soft coefficient of X^i.
    poly = [f[("s_0", 1)]] + [f[(layer, i)] for i, layer in enumerate(layers, 1)]
    return P, layers, S, U, f, poly, mul


def evaluate(p, f, poly, mul):
    """Step 4. Evaluate by the defining union of intersections at f_S(p)."""
    value = poly[0].copy()
    x = (p, 1)
    power = x
    for i in range(1, len(poly)):
        if i > 1:
            power = mul(power, x)
        value.update(poly[i] & f[power])
    return value


def approval_decision(r, n, A):
    """Step 5. Return the decision, individual evaluations and missing elements."""
    P, _, _, U, f, poly, mul = build_approval_model(r, n)
    active = set(A)
    unknown = active.difference(P)
    if unknown:
        raise ValueError("Unknown participants: " + ", ".join(sorted(unknown)))
    values = {}
    covered = set()
    for p in P:
        if p in active:
            values[p] = evaluate(p, f, poly, mul)
            covered.update(values[p])
    return covered == U, values, U - covered


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--r", type=int, required=True,
                        help="Number of staff members without approval authority")
    parser.add_argument("--n", type=int, required=True, help="Number of approval layers")
    parser.add_argument("--active", nargs="*", required=True, metavar="P",
                        help="Participants in A, separated by spaces")
    args = parser.parse_args()
    try:
        approved, values, missing = approval_decision(args.r, args.n, args.active)
    except ValueError as error:
        parser.error(str(error))
    for p, value in values.items():
        print(f"p(f_S({p})) = {sorted(value)}")
    print("Missing elements:", sorted(missing))
    print("Decision:", "Approved" if approved else "Rejected")


if __name__ == "__main__":
    main()
