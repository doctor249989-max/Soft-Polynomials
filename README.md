# Soft Polynomials

How can a polynomial express a rule that requires every approval layer to participate? This repository implements a soft polynomial of degree $n$ for $n$ approval layers. Each participant contributes a set. The model approves a request when the union of those sets covers the universal set $U$.

[General algorithm](approval_model.py) · [Bank example](examples/bank_example.py) · [Tests](tests/test_approval_model.py)

## Run a decision

Use Python 3.8 or later from the repository root. The code uses only the standard library and requires no input files.

```sh
python approval_model.py --r 2 --n 3 --active ell_1 ell_3
```

Here the second layer is absent. The final two lines identify its missing elements and the decision.

```text
Missing elements: ['u_2,1', 'u_2,2']
Decision: Rejected
```

Add the second layer to complete the set.

```sh
python approval_model.py --r 2 --n 3 --active ell_1 ell_2 ell_3
```

| Input | Meaning | Allowed values |
| --- | --- | --- |
| `--r` | Staff members without approval authority | Positive integer |
| `--n` | Approval layers | Positive integer |
| `--active` | Participants in $A$ | Any subset of the participant identifiers |

The customer is `s_0`. Staff identifiers run from `s_1` through `s_r`, and layer identifiers run from `ell_1` through `ell_n`. Replace the final index with a number. An empty `--active` argument represents the empty set. Repeating a participant has no effect.

## How the model works

The ordered participant set $P$ contains the customer, the staff and the approval layers $\Lambda$. Each layer $\ell_i$ has powers up to $\ell_i^i$. Further powers remain equal to $\ell_i^i$. Products within a layer add exponents up to this limit. Between distinct participants, the factor of higher rank prevails.

The function $f_S$ assigns a subset of $U$ to each semigroup element. The coefficient of $X^i$ is $f_S(\ell_i^i)$, and the constant term is $f_S(s_0)$. For each active participant $p$, the algorithm computes

$$
\mathfrak{p}(f_S(p)) = f_S(s_0) \cup \bigcup_{i=1}^{n} \left(f_S(\ell_i^i)\cap f_S(p^i)\right).
$$

The program compares the union of these evaluations with $U$. The tests independently check the equivalence

$$
\bigcup_{p\in A}\mathfrak{p}(f_S(p))=U \iff \Lambda\subseteq A.
$$

The input records which participants take part. It does not record the order or timing of their actions. This is a mathematical model of approval, with no connection to a banking system.

## Use the Python API

```python
from approval_model import approval_decision

approved, values, missing = approval_decision(
    r=2, n=3, A={"ell_1", "ell_2", "ell_3"}
)
assert approved and not missing
print(sorted(values["ell_2"]))
```

The result contains a Boolean decision, the evaluation for each active participant, and the elements of $U$ still missing.

## Reproduce the bank example

```sh
python -m examples.bank_example
```

The example uses two staff members without approval authority and three approval layers. It prints all six evaluations, then omits each layer in turn. With all other participants present, the missing elements are as follows.

| Omitted layer | Missing elements |
| --- | --- |
| Teller, $\ell_1$ | $u_{1,1}$ |
| Cashier, $\ell_2$ | $u_{2,1}, u_{2,2}$ |
| Branch manager, $\ell_3$ | $u_{3,1}, u_{3,2}, u_{3,3}$ |

Exactly **8 of 64** participant subsets satisfy the decision rule. Each must contain the three approval layers, while the other three participants can be included independently.

## Verify the calculations

```sh
python -m unittest discover -s tests -v
```

The tests cover all 25 pairs of parameters with $1\leq r,n\leq 5$. They check associativity, commutativity, injectivity, the soft intersection condition, the evaluation formula and the decision rule for 7,688 participant subsets.

For the bank example, the tests also enumerate all 81 choices of the linear and quadratic coefficients with the constant term fixed at $f_S(s_0)$. None produces $u_{3,3}$, even with all six participants present. The cubic polynomial covers $U$.

These are finite checks of the implementation.
