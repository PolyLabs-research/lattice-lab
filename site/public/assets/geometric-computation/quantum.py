"""Check the cube model against qubit amplitudes. Python 3.10+, standard library."""

from collections import Counter, deque
from fractions import Fraction as F
from itertools import product
from math import sqrt

CORNERS = tuple(product((1, -1), repeat=3))
AXES = CORNERS[:4]
EVEN = tuple(p for p in CORNERS if p[0]*p[1]*p[2] == 1)
ODD = tuple(p for p in CORNERS if p not in EVEN)
TOL = 1e-13


def opposite(p):
    return tuple(-x for x in p)


MENU = tuple((a, opposite(a)) for a in AXES) + (EVEN, ODD)


def agree(u, v):
    return F(sum(x == y for x, y in zip(u, v)), 3)


def dot(u, v):
    return F(sum(x*y for x, y in zip(u, v)), 3)


def spinor(p):
    """A normalised complex state with the given Bloch direction."""
    x, y, z = (t/sqrt(3) for t in p)
    return sqrt((1+z)/2), complex(x, y)/sqrt(2*(1+z))


def projection(state, direction):
    a, b = spinor(direction)
    amplitude = a.conjugate()*state[0] + b.conjugate()*state[1]
    return a*amplitude, b*amplitude


def norm2(state):
    return sum(abs(v)**2 for v in state)


def forecasts():
    binary = four = 0
    for x, t in product(CORNERS, repeat=2):
        assert agree(x, t) == (1+dot(x, t))/2
        assert abs(agree(x, t)-norm2(projection(spinor(x), t))) < TOL
        binary += 1
    for x, tetra in product(CORNERS, (EVEN, ODD)):
        counts = Counter(t for j in range(3) for t in tetra if t[j] == x[j])
        assert sum(counts.values()) == 6
        for t in tetra:
            value = F(counts[t], 6)
            assert value == (1+dot(x, t))/4
            assert abs(value-norm2(projection(spinor(x), t))/2) < TOL
            four += 1
    assert binary == four == 64
    print('Forecasts   64 binary and 64 tetrahedral entries agree')


def rotate(point, word):
    x, y, z = point
    for gate in word:
        if gate == 'H':
            x, y, z = z, -y, x
        else:
            x, y = -y, x
    return x, y, z


def evolve(state, word):
    a, b = state
    for gate in word:
        if gate == 'H':
            a, b = (a+b)/sqrt(2), (a-b)/sqrt(2)
        else:
            b *= 1j
    return a, b


def rotations():
    words = {}
    queue = deque([''])
    while queue:
        word = queue.popleft()
        action = tuple(rotate(p, word) for p in CORNERS)
        if action not in words:
            words[action] = word
            queue.extend((word+'H', word+'S'))
    return tuple(words.values())


def sequences():
    words = rotations()
    assert len(words) == 24
    changed = sequences_checked = outcomes = 0
    worst = 0.0
    for x, a, word, b in product(CORNERS, AXES, words, AXES):
        sequences_checked += 1
        differs = False
        for first, last in product((a, opposite(a)), (b, opposite(b))):
            # The fresh second index is independent of the first. The result of
            # the first test sets the register to its selected outcome direction.
            weight = agree(x, first) * agree(rotate(first, word), last)
            unchanged = agree(x, first) * agree(rotate(x, word), last)
            differs |= weight != unchanged
            state = evolve(projection(spinor(x), first), word)
            reference = norm2(projection(state, last))
            worst = max(worst, abs(weight-reference))
            outcomes += 1
        changed += differs
    assert (sequences_checked, outcomes, changed) == (3072, 12288, 2304)
    assert worst < TOL
    # Prepare 000, apply H, measure along 000, apply H, test 000.
    start = CORNERS[0]
    middle = rotate(start, 'H')
    assert rotate(middle, 'H') == start
    assert sum(agree(middle, t)*agree(rotate(t, 'H'), start) for t in MENU[0]) == F(5, 9)
    print(f'Sequences   {outcomes:,} outcomes in {sequences_checked:,} sequences, max error {worst:.2g}')
    print(f'Control     omitting the update changes {changed:,} sequences')


def shared(left, right):
    """Choose one of six equally likely records before the two settings."""
    weights = Counter()
    for sign, j in product((1, -1), range(3)):
        yes = [t for t in left if t[j] == sign]
        no = [r for r in right if r[j] == -sign]
        for pair in product(yes, no):
            weights[pair] += F(1, 6*len(yes)*len(no))
    return weights


def singlet():
    entries = pairs = 0
    for left, right in product(MENU, repeat=2):
        weights = shared(left, right)
        assert sum(weights.values()) == 1
        pairs += 1
        for t, r in product(left, right):
            m, n = len(left), len(right)
            p = weights[t, r]
            assert p == (1-dot(t, r))/(m*n)
            # Squared overlap with (|01> - |10>)/sqrt(2). A tetrahedral
            # outcome has half the weight of its corresponding projector.
            a, b = spinor(t)
            c, d = spinor(r)
            reference = 2*abs(a*d-b*c)**2/(m*n)
            assert abs(p-reference) < TOL
            entries += 1
    assert (pairs, entries) == (36, 256)
    print('Singlet     36 setting pairs and 256 joint probabilities agree')


def chsh(e00, e01, e10, e11):
    return abs(e00+e01+e10-e11)


def boundary():
    # A local deterministic strategy fixes all four replies ahead of time.
    local = max(chsh(a*b, a*d, c*b, c*d) for a, c, b, d in product((-1, 1), repeat=4))
    assert local == 2
    assert max(chsh(-dot(a,b), -dot(a,d), -dot(c,b), -dot(c,d))
               for a, c, b, d in product(AXES, repeat=4)) == 2
    a, c = AXES[:2]
    face = [p for p in CORNERS if p[2] == 1]

    def mixture(v):
        return sum(-dot(v, p) for p in face) / 4

    mixed = chsh(-dot(a, a), mixture(a), -dot(c, a), mixture(c))
    sharp = chsh(-dot(a, a), -a[2]/sqrt(3), -dot(c, a), -c[2]/sqrt(3))
    assert mixed == 2 and abs(sharp-(4/3+2/sqrt(3))) < TOL and sharp > local
    print(f'CHSH        local bound {local}, face mixture {mixed}, sharp singlet {sharp:.6f}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so that assertions are enabled.')
    forecasts()
    sequences()
    singlet()
    boundary()
