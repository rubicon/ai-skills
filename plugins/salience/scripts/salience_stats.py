"""The permutation test behind every confidence band. Standard library only."""
import itertools, math, random
from fractions import Fraction


def _whole_numbers(values):
    """Scale to integers so equal sums compare as equal, which floats do not."""
    exact = [Fraction(str(v)) for v in values]
    scale = math.lcm(*(f.denominator for f in exact))
    return [int(f * scale) for f in exact]


def permutation_test(a, b, exact_limit=200_000, draws=19_999, seed=20261018):
    """Two-sided test of a difference in means between groups a and b.

    p is the share of ways to deal the same values into groups of these sizes
    that give a difference at least as large as the one seen. It assumes the
    posts would be interchangeable if the groups did not differ.

    With few enough ways, all are counted. Otherwise a fixed-seed sample is
    drawn and p = (hits + 1) / (draws + 1), so it is never reported as zero
    (Phipson and Smyth 2010, https://arxiv.org/abs/1603.05766).
    """
    values, size = _whole_numbers([*a, *b]), len(a)
    count, total = len(values), sum(values)

    # mean(a) - mean(b) is sum(a) * count - total * size, over a fixed positive number.
    def gap(chosen):
        return abs(sum(chosen) * count - total * size)

    seen = gap(values[:size])
    ways = math.comb(count, size)
    if ways <= exact_limit:
        hits = sum(gap(c) >= seen for c in itertools.combinations(values, size))
        return {"p": hits / ways, "method": "exact", "arrangements": ways}
    rng = random.Random(seed)
    values.sort()  # the same data gives the same draws, whatever order it came in
    hits = sum(gap(rng.sample(values, size)) >= seen for _ in range(draws))
    return {"p": (hits + 1) / (draws + 1), "method": "random draws", "arrangements": draws}
