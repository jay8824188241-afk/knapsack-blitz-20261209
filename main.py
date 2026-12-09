import os
import sys


def solve_case(ws, vs, W):
    # ws/vs: usable items only (weight <= W, value > 0), parallel lists.
    n = len(ws)
    if n == 0:
        return 0
    total_w = sum(ws)
    total_v = sum(vs)
    if total_w <= W:
        return total_v

    if n <= 24:
        items = list(zip(ws, vs))
    else:
        # Prune by equal weight: at most W//w items of weight w can be
        # taken, so keep only that many with the largest values.
        groups = {}
        for w, v in zip(ws, vs):
            g = groups.get(w)
            if g is None:
                groups[w] = [v]
            else:
                g.append(v)
        items = []
        for w, g in groups.items():
            limit = W // w
            if len(g) > limit:
                g.sort(reverse=True)
                del g[limit:]
            for v in g:
                items.append((w, v))

        # Prune by equal value: keep the smallest weights, only as many
        # as could ever fit together.
        groups = {}
        for w, v in items:
            g = groups.get(v)
            if g is None:
                groups[v] = [w]
            else:
                g.append(w)
        items = []
        for v, g in groups.items():
            if len(g) > 1:
                g.sort()
                acc = 0
                keep = 0
                for w in g:
                    acc += w
                    if acc > W:
                        break
                    keep += 1
                del g[keep:]
            for w in g:
                items.append((w, v))

    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    # Estimate work of each method.
    # Capacity DP: items sorted by weight ascending, width grows with the
    # prefix weight sum (capped at W).
    by_w = sorted(items)
    cap_cells = 0
    acc = 0
    for w, v in by_w:
        acc += w
        lim = W if acc > W else acc
        cap_cells += lim - w + 1

    # Value DP: items sorted by value ascending, width grows with the
    # prefix value sum.
    by_v = sorted(items, key=lambda p: p[1])
    val_cells = 0
    acc = 0
    for w, v in by_v:
        acc += v
        val_cells += acc - v + 1

    # Meet in the middle: roughly a few operations per enumerated subset.
    mitm_cells = None
    if n <= 34:
        mitm_cells = (1 << (n // 2)) + (1 << (n - n // 2))

    # Pick the cheapest. MITM operations are heavier than one DP cell,
    # so weight them.
    best = cap_cells
    method = 0
    if val_cells < best:
        best = val_cells
        method = 1
    if mitm_cells is not None and mitm_cells * 4 < best:
        method = 2

    if method == 0:
        return dp_capacity(by_w, W)
    if method == 1:
        return dp_value(by_v, W, total_v)
    return mitm(items, W)


def dp_capacity(by_w, W):
    dp = [0] * (W + 1)
    acc = 0
    for w, v in by_w:
        acc += w
        lim = W if acc > W else acc
        dp[w:lim + 1] = [a if a >= b + v else b + v
                         for a, b in zip(dp[w:lim + 1], dp)]
    return max(dp)


def dp_value(by_v, W, total_v):
    INF = W + 1
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    acc = 0
    for w, v in by_v:
        acc += v
        dp[v:acc + 1] = [a if a <= b + w else b + w
                         for a, b in zip(dp[v:acc + 1], dp)]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def mitm(items, W):
    n = len(items)
    h = n // 2
    left_items = items[:h]
    right_items = items[h:]
    # Pack each subset sum into one int: (weight << shift) | value.
    # shift is wide enough that value sums never carry into the weight.
    vsum = max(sum(v for _, v in left_items), sum(v for _, v in right_items))
    shift = vsum.bit_length()
    if shift < 1:
        shift = 1
    mask = (1 << shift) - 1

    def enumerate_packed(part):
        pairs = [0]
        for w, v in part:
            d = (w << shift) + v
            pairs += [p + d for p in pairs if (p >> shift) + w <= W]
        return pairs

    left = enumerate_packed(left_items)
    right = enumerate_packed(right_items)
    right.sort()
    rw = []
    rv = []
    rw_append = rw.append
    rv_append = rv.append
    best_v = -1
    for p in right:
        v = p & mask
        if v > best_v:
            rw_append(p >> shift)
            rv_append(v)
            best_v = v
    # Sweep: left sorted by weight ascending, so the room left for the
    # right half shrinks monotonically and one pointer suffices.
    left.sort()
    ans = 0
    p = len(rw) - 1
    for lp in left:
        limit = W - (lp >> shift)
        while rw[p] > limit:
            p -= 1
        cand = (lp & mask) + rv[p]
        if cand > ans:
            ans = cand
    return ans


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n_items = nums[idx]
        W = nums[idx + 1]
        idx += 2
        ws = []
        vs = []
        for _ in range(n_items):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v:
                ws.append(w)
                vs.append(v)
        out.append(str(solve_case(ws, vs, W)))
    return ("\n".join(out) + "\n").encode()


def main():
    argv = sys.argv
    if len(argv) >= 3:
        with open(argv[1], "rb") as f:
            data = f.read()
        result = run(data)
        with open(argv[2], "wb") as f:
            f.write(result)
        return
    if len(argv) == 2:
        with open(argv[1], "rb") as f:
            data = f.read()
        result = run(data)
        out_path = argv[1][:-3] + ".out" if argv[1].endswith(".in") else argv[1] + ".out"
        with open(out_path, "wb") as f:
            f.write(result)
        return
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
        if not names:
            names = os.listdir(in_dir)
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = run(data)
        stem = name[:-3] if name.endswith(".in") else name
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", stem + ".out"), "wb") as f:
            f.write(result)
        return
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(run(data))


if __name__ == "__main__":
    main()
