import os
import sys
sys.setrecursionlimit(10000)

# Candidate masks: bit v (1..N) set means value v still possible.
# Propagation: singleton elimination in row/column, inequality bound
# pruning through empty cells, hidden singles per unit. MRV branching.

def solve_one(n, grid, ineq):
    cells = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    peers = []
    for i in range(cells):
        r, c = divmod(i, n)
        p = [r * n + k for k in range(n) if k != c]
        p += [k * n + c for k in range(n) if k != r]
        peers.append(p)
    units = [[r * n + k for k in range(n)] for r in range(n)]
    units += [[k * n + c for k in range(n)] for c in range(n)]
    # adj[i]: (j, True) if i < j ; (j, False) if i > j
    adj = [[] for _ in range(cells)]
    for a, b in ineq:
        adj[a].append((b, True))
        adj[b].append((a, False))
    # Initial bounds from longest inequality chains (DAG longest path,
    # relaxed by repeated passes; chains are short for n <= 8).
    lo = [1] * cells
    hi = [n] * cells
    for _ in range(cells):
        changed = False
        for a, b in ineq:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1; changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1; changed = True
        if not changed:
            break
    masks0 = []
    for i, v in enumerate(grid):
        if v:
            masks0.append(1 << v)
        else:
            m = 0
            for val in range(lo[i], hi[i] + 1):
                m |= 1 << val
            masks0.append(m & full)

    def propagate(masks, queue):
        inq = bytearray(cells)
        for i in queue:
            inq[i] = 1
        head = 0
        while True:
            while head < len(queue):
                i = queue[head]; head += 1; inq[i] = 0
                mi = masks[i]
                if mi == 0:
                    return False
                if mi & (mi - 1) == 0:  # singleton: clear from peers
                    for p in peers[i]:
                        if masks[p] & mi:
                            masks[p] &= ~mi
                            if masks[p] == 0:
                                return False
                            if not inq[p]:
                                inq[p] = 1; queue.append(p)
                # inequality bounds through this cell
                mn = (mi & -mi).bit_length() - 1
                mx = mi.bit_length() - 1
                for j, less in adj[i]:
                    mj = masks[j]
                    if less:  # i < j : j > mn, and i < max(j) handled at j
                        nm = mj & ~((1 << (mn + 1)) - 1)
                    else:     # i > j : j < mx
                        nm = mj & ((1 << mx) - 1)
                    if nm != mj:
                        if nm == 0:
                            return False
                        masks[j] = nm
                        if not inq[j]:
                            inq[j] = 1; queue.append(j)
            # queue drained: hidden singles in each unit
            added = False
            for unit in units:
                seen = 0
                twice = 0
                for i in unit:
                    twice |= seen & masks[i]
                    seen |= masks[i]
                if seen != full:
                    return False
                singles = seen & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if masks[i] & bit and masks[i] != bit:
                            masks[i] = bit
                            if not inq[i]:
                                inq[i] = 1; queue.append(i)
                            added = True
                            break
            if not added:
                return True

    def search(masks):
        # MRV: fewest candidates > 1
        best = -1; bestc = 99
        for i, m in enumerate(masks):
            c = m.bit_count()
            if 1 < c < bestc:
                bestc = c; best = i
                if c == 2:
                    break
        if best < 0:
            return masks
        m = masks[best]
        while m:
            bit = m & -m; m ^= bit
            child = masks[:]
            child[best] = bit
            if propagate(child, [best]):
                got = search(child)
                if got is not None:
                    return got
        return None

    if not propagate(masks0, list(range(cells))):
        return grid
    sol = search(masks0)
    return [(m.bit_length() - 1) for m in sol]

def solve_text(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    for _ in range(nums[0]):
        n, k = nums[pos], nums[pos + 1]; pos += 2
        grid = nums[pos:pos + n * n]; pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]; pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, ineq)
        for r in range(n):
            out.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"

def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, encoding="utf-8") as f:
            data = f.read()
        os.makedirs("/output", exist_ok=True)
        stem = name.rsplit(".", 1)[0]
        with open("/output/" + stem + ".out", "w", encoding="utf-8") as f:
            f.write(solve_text(data))
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))

if __name__ == "__main__":
    main()
