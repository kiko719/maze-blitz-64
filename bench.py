import random, time, sys
from collections import deque

W = H = 120
random.seed(42)

def gen_open():
    g = [bytearray(b'.' * W) for _ in range(H)]
    g[0][0] = ord('S'); g[H-1][W-1] = ord('E')
    return [bytes(r) for r in g]

def gen_snake():
    # Hamiltonian snake corridor: one winding path covering all cells
    g = [bytearray(b'#' * W) for _ in range(H)]
    for r in range(H):
        if r % 2 == 0:
            for c in range(W): g[r][c] = ord('.')
        else:
            g[r][0 if (r//2) % 2 == 0 else W-1] = ord('.')
    g[0][0] = ord('S'); g[H-1][W-1] = ord('E')
    return [bytes(r) for r in g]

def gen_branchy():
    g = []
    for r in range(H):
        row = bytearray(random.choice(b'.#') if random.random() < 0.30 else ord('.') for _ in range(W))
        g.append(row)
    g[0][0] = ord('S'); g[H-1][W-1] = ord('E')
    return [bytes(r) for r in g]

def gen_blocked():
    g = [bytearray(b'.' * W) for _ in range(H)]
    for c in range(W): g[H//2][c] = ord('#')  # full wall barrier
    g[0][0] = ord('S'); g[H-1][W-1] = ord('E')
    return [bytes(r) for r in g]

# ---------- solvers ----------
def solve_deque(rows):
    R = len(rows); C = len(rows[0])
    grid = b''.join(rows)
    s = grid.index(b'S'); e = grid.index(b'E')
    dist = bytearray(b'\xff' * (R*C))  # use int array via list? use array('i')
    from array import array
    dist = array('i', [-1]) * (R*C)
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        d = dist[u] + 1
        r, c = divmod(u, C)
        if r > 0:
            v = u - C
            if grid[v] != 35 and dist[v] < 0: dist[v] = d; q.append(v)
        if r < R-1:
            v = u + C
            if grid[v] != 35 and dist[v] < 0: dist[v] = d; q.append(v)
        if c > 0:
            v = u - 1
            if grid[v] != 35 and dist[v] < 0: dist[v] = d; q.append(v)
        if c < C-1:
            v = u + 1
            if grid[v] != 35 and dist[v] < 0: dist[v] = d; q.append(v)
    return dist[e]

TAB = bytes(1 if i != 35 else 0 for i in range(256))
MAGIC = 0x8040201008040201
def row_mask(row):
    # pack 0/1 bytes -> bits, 8 bytes per chunk, LSB-first chunk order
    t = row.translate(TAB)
    m = 0; shift = 0
    n = len(t)
    for i in range(0, n, 8):
        chunk = t[i:i+8]
        v = int.from_bytes(chunk, 'little')
        # pad chunk to 8 bytes with zeros (already 0 bits) - from_bytes handles short
        pack = ((v * MAGIC) >> 56) & 0xFF
        # reverse bit order within the byte: bit7<->bit0 etc. pack has b0 in MSB
        pack = int('{:08b}'.format(pack)[::-1], 2)
        m |= pack << shift
        shift += len(chunk)
    return m

def solve_singleint(rows, cap=300):
    R = len(rows); C = len(rows[0])
    N = R * C
    open_m = 0
    s = e = -1
    for r, row in enumerate(rows):
        open_m |= row_mask(row) << (r * C)
        i = row.find(b'S')
        if i >= 0: s = r * C + i
        i = row.find(b'E')
        if i >= 0: e = r * C + i
    # masks: bits where col==0 and col==C-1
    col0 = 0; colL = 0
    for r in range(R):
        col0 |= 1 << (r * C)
        colL |= 1 << (r * C + C - 1)
    ebit = 1 << e
    frontier = 1 << s
    visited = frontier
    d = 0
    ALL = (1 << N) - 1
    while frontier:
        if frontier & ebit:
            return d, d  # layers used
        if d >= cap:
            return None, d  # cap hit -> caller falls back
        f = frontier
        nxt = (((f << 1) & ~col0) | ((f >> 1) & ~colL) | (f << C) | (f >> C)) & open_m & ~visited & ALL
        visited |= nxt
        frontier = nxt
        d += 1
    return -1, d

def solve_adaptive(rows):
    r, layers = solve_singleint(rows)
    if r is None:
        return solve_deque(rows), ('fallback', layers)
    return r, ('singleint', layers)

def bench(name, gen):
    mazes = [gen() for _ in range(64)]
    # correctness cross-check on first 4
    for mz in mazes[:4]:
        a = solve_deque(mz)
        b, info = solve_adaptive(mz)
        assert a == b, (name, a, b)
    t0 = time.perf_counter()
    for mz in mazes: solve_deque(mz)
    t_deque = time.perf_counter() - t0
    t0 = time.perf_counter()
    infos = []
    for mz in mazes:
        _, info = solve_adaptive(mz)
        infos.append(info)
    t_ad = time.perf_counter() - t0
    n_fallback = sum(1 for k, _ in infos if k == 'fallback')
    max_layers = max(l for _, l in infos)
    print(f"{name}: deque64={t_deque:.3f}s adaptive64={t_ad:.3f}s fallback={n_fallback}/64 maxlayers={max_layers}")

# sample check
sample = [b'S.#..', b'..#..', b'.#..E', b'.....']
assert solve_deque(sample) == 8
assert solve_adaptive(sample)[0] == 8
sample2 = [b'S#E', b'###', b'...']
assert solve_deque(sample2) == -1
assert solve_adaptive(sample2)[0] == -1
print("sample OK (8, -1)")
for name, gen in [("open", gen_open), ("snake-corridor", gen_snake), ("branchy30", gen_branchy), ("blocked", gen_blocked)]:
    bench(name, gen)
