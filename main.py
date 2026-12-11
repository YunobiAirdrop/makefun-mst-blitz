from os import listdir
import gc

gc.disable()

# Bulk integer parsing through the stdlib JSON C scanner: the input is
# decimal integers separated by single spaces and LFs, so translating both
# separators to commas and wrapping in brackets yields a JSON array whose
# elements the C scanner converts far faster than int() per token.
# Importing _json directly avoids the json package's Python modules.
_TRANS = bytes.maketrans(b" \n", b",,")

try:
    from _json import make_scanner

    class _Ctx:
        object_hook = None
        object_pairs_hook = None
        parse_float = float
        parse_int = int
        parse_constant = None
        strict = True
        memo = {}

    _scan = make_scanner(_Ctx())
except ImportError:  # pragma: no cover - CPython always ships _json
    _scan = None


def _parse(data):
    if _scan is not None:
        text = (b"[" + data.translate(_TRANS).rstrip(b",") + b"]").decode()
        return _scan(text, 0)[0]
    return list(map(int, data.split()))


def _kruskal(edges, n):
    """Edges packed as (w << 32) | (u << 16) | v, already sorted by weight."""
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for e in edges:
        u = (e >> 16) & 65535
        v = e & 65535
        pu = parent[u]
        pv = parent[v]
        if pu == pv:
            continue
        ru = pu
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = pv
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return total if taken == need else -1


def _bucket(nums, n):
    """Counting-bucket path for tiny weights: no sort at all.

    Chosen only when the file is short per edge (weights must be short on
    average); any heavier edge falls back to the packed sort, so the choice
    can never affect correctness, only speed.
    """
    buckets = [[], [], [], []]
    appends = [b.append for b in buckets]
    big = []
    big_append = big.append
    for u, v, w in zip(nums[2::3], nums[3::3], nums[4::3]):
        if w < 4:
            appends[w]((u << 16) | v)
        else:
            big_append((w << 32) | (u << 16) | v)
    if big:
        edges = [(w << 32) | e for w in range(4) for e in buckets[w]] + big
        edges.sort()
        return _kruskal(edges, n)
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for w in range(4):
        for e in buckets[w]:
            u = e >> 16
            v = e & 65535
            pu = parent[u]
            pv = parent[v]
            if pu == pv:
                continue
            ru = pu
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = pv
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    return total
    return total if taken == need else -1


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    head = data[:data.find(b"\n")].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        nums = _parse(data)
        if len(data) < 16 * m:
            # Short lines: weights are tiny on average, bucket them.
            ans = _bucket(nums, n)
        elif 2 * n < m < 4 * n:
            # Moderate density: a C-level distinct-vertex check can prove
            # disconnection (an isolated vertex) without sorting/scanning.
            seen = set(nums[2::3])
            seen.update(nums[3::3])
            if len(seen) < n:
                ans = -1
            else:
                edges = [(w << 32) | (u << 16) | v
                         for u, v, w in zip(nums[2::3], nums[3::3], nums[4::3])]
                edges.sort()
                ans = _kruskal(edges, n)
        else:
            edges = [(w << 32) | (u << 16) | v
                     for u, v, w in zip(nums[2::3], nums[3::3], nums[4::3])]
            edges.sort()
            ans = _kruskal(edges, n)
    stem = name.rsplit(".", 1)[0]
    with open("/output/" + stem + ".out", "w") as f:
        f.write(str(ans) + "\n")


main()
