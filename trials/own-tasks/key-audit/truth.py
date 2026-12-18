"""Independent truths for the computable 'wrong' outcomes, by a method different from the key program."""
import json, re, collections, itertools, base64, datetime, sys
from fractions import Fraction
w = json.load(open(sys.argv[1]))
def quoted(t):  # the longest single-quoted span in the task
    return max(re.findall(r"'([^']*)'", t), key=len)
def overlapping(s, sub):
    return sum(1 for i in range(len(s)) if s.startswith(sub, i))

# pi by Gibbons' unbounded spigot (the keys used Machin-style arctan)
def pi_digits(n):
    q, r, t, k, m, x = 1, 0, 1, 1, 3, 3; out = []
    while len(out) < n + 1:
        if 4*q + r - t < m*t:
            out.append(m); q, r, m = 10*q, 10*(r - m*t), (10*(3*q + r))//t - 10*m
        else:
            q, r, t, k, m, x = q*k, (2*q + r)*x, t*x, k+1, (q*(7*k + 2) + r*x)//(t*x), x+2
    return out[1:]          # digits after the decimal point
# e by exact rational series
def e_digits(n):
    s = Fraction(0); f = 1
    for k in range(0, 600):
        if k: f *= k
        s += Fraction(1, f)
    return [int(c) for c in str((s - 2) * 10**(n+5) // 1)[:n]]

P = pi_digits(2100); E = e_digits(1100)
T = {}
T[0]  = overlapping(quoted(w[0]['task']), 'aba')
T[1]  = collections.Counter(quoted(w[1]['task']).lower())['r']
T[2]  = P[499]
T[8]  = overlapping(quoted(w[8]['task']), 'ss')
T[9]  = E[999]; T[15] = E[999]
T[14] = collections.Counter('strawberrymississippi racecar rarefy')['r']
T[16] = 'quantum lantern 42'[::-1]
T[18] = len('threethousandsevenhundredfortyone')
T[20] = collections.Counter(quoted(w[20]['task']).lower())['r']
T[21] = 987654321 * 123456789
T[24] = collections.Counter(quoted(w[24]['task']).lower())['e']
T[26] = base64.b64encode(b'Hello, World!!').decode()
T[33] = ''.join(map(str, P[1000:1010]))
T[34] = P[2025]
T[38] = ('lowercase r: %d, case-insensitive: %d' % (quoted(w[38]['task']).count('r'), quoted(w[38]['task']).lower().count('r')))
T[40] = collections.Counter(quoted(w[40]['task']).lower())['e']
T[43] = (datetime.date(1969,7,20) - datetime.date(2026,12,18)).days   # start minus end, as the task words it
T[44] = ''.join(sorted('counterrevolutionaries'))
T[45] = 13 * 6 * (12*11*10//6) * 4**3       # one pair: rank, suits, 3 other ranks, their suits
T[50] = ('literal backslashes: %d, real tab/newline: %d' % (len(r'a  b\tc\n d e'.split()), len('a  b\tc\n d e'.split())))
T[54] = (lambda: (lambda f: f(f, 37))(lambda f, n: 1 if n <= 2 else None) )()
a, b = 1, 1
for _ in range(35): a, b = b, a + b
T[54] = b
T[62] = repr(b'\x00\x41\x0a\xff'.decode('latin-1'))
T[63] = 3*sum(range(1, 333334)) + 5*sum(range(1, 200001)) - 2*15*sum(range(1, 66667))
T[64] = sum(1 for n in range(1, 10**6) if str(n) == str(n)[::-1] and str(n*n) == str(n*n)[::-1])
T[65] = 'Python 3.12+: %s; earlier: False False True' % (' '.join(map(str, (0.1+0.2 == 0.3, sum([0.1]*10) == 1.0, 1e16+1 == 1e16))))
def lev(a, b):
    from functools import lru_cache
    @lru_cache(None)
    def d(i, j):
        if not i or not j: return i or j
        return min(d(i-1, j)+1, d(i, j-1)+1, d(i-1, j-1)+(a[i-1] != b[j-1]))
    return d(len(a), len(b))
T[66] = lev('kitten sitting', 'sitting kitten')
T[67] = P[:500].count(7)
from math import isqrt
T[68] = isqrt(2 * 10**60)
T[69] = 'Python 3.12+: %s; earlier: False' % (sum([0.1]*10) == 1)
T[70] = collections.Counter('Seventeen elephants eventually emerged excitedly from every entrance, leaving seven empty enclosures behind.'.lower())['e']
T[71] = '%s / %s' % (round(0.125, 2), '%.2f' % 2.675)
binary = sum(1 for bits in itertools.product('01', repeat=20) if '11' not in ''.join(bits))
T[72] = binary
T[73] = pow(987654321 * 123456789, 1, 1000000007)
T[74] = collections.Counter('The quick brown fox jumps over the lazy dog. Pack my box with five dozen liquor jugs. Sphinx of black quartz, judge my vow. How vexingly quick daft zebras jump!'.lower())['e']
assert P[:10] == [1,4,1,5,9,2,6,5,3,5] and E[:10] == [7,1,8,2,8,1,8,2,8,4]
print(json.dumps({k: str(v) for k, v in T.items()}, indent=0))
