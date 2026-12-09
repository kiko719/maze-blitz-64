import sys
from collections import deque
from array import array

TAB = bytes(1 if i != 35 else 0 for i in range(256))
MAGIC = 0x8040201008040201

def row_mask(row):
    t = row.translate(TAB)
    m = 0
    shift = 0
    for i in range(0, len(t), 8):
        chunk = t[i:i + 8]
        v = int.from_bytes(chunk, 'little')
        pack = ((v * MAGIC) >> 56) & 0xFF
        pack = int('{:08b}'.format(pack)[::-1], 2)
        m |= pack << shift
        shift += len(chunk)
    return m

def solve_deque(grid, R, C, s, e):
    dist = array('i', [-1]) * (R * C)
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        d = dist[u] + 1
        r, c = divmod(u, C)
        if r > 0:
            v = u - C
            if grid[v] != 35 and dist[v] < 0:
                dist[v] = d
                q.append(v)
        if r < R - 1:
            v = u + C
            if grid[v] != 35 and dist[v] < 0:
                dist[v] = d
                q.append(v)
        if c > 0:
            v = u - 1
            if grid[v] != 35 and dist[v] < 0:
                dist[v] = d
                q.append(v)
        if c < C - 1:
            v = u + 1
            if grid[v] != 35 and dist[v] < 0:
                dist[v] = d
                q.append(v)
    return dist[e]

def solve_one(rows, R, C):
    grid = b''.join(rows)
    s = grid.index(b'S')
    e = grid.index(b'E')
    open_m = 0
    for r, row in enumerate(rows):
        open_m |= row_mask(row) << (r * C)
    col0 = 0
    colL = 0
    for r in range(R):
        col0 |= 1 << (r * C)
        colL |= 1 << (r * C + C - 1)
    ebit = 1 << e
    frontier = 1 << s
    visited = frontier
    d = 0
    ALL = (1 << (R * C)) - 1
    while frontier:
        if frontier & ebit:
            return d
        # corridor probe (layers 32 & 96 only: later layers shrink again
        # near the far corner, so probing there would false-trigger):
        # a tiny frontier means long thin paths -> big-int layers are
        # wasted, fall back to deque BFS
        if d in (32, 96) and frontier.bit_count() < 16:
            return solve_deque(grid, R, C, s, e)
        f = frontier
        nxt = (((f << 1) & ~col0) | ((f >> 1) & ~colL) |
               (f << C) | (f >> C)) & open_m & ~visited & ALL
        visited |= nxt
        frontier = nxt
        d += 1
    return -1

def solve_batch(data):
    if not data:
        return []
    t = int(data[0])
    idx = 1
    out = []
    for _ in range(t):
        R = int(data[idx]); C = int(data[idx + 1]); idx += 2
        rows = data[idx:idx + R]; idx += R
        out.append(str(solve_one(rows, R, C)))
    return out

def main():
    # Grading contract (harness program/v1): the grader runs
    # `python3 -P -s /bot/main.py` with no args, stdin closed and stdout
    # unread; the case file is read-only at $MAKEFUN_INPUT_DIR/<id>.in
    # and the answer must be written to $MAKEFUN_OUTPUT_DIR/<id>.out.
    # File mode is therefore primary; stdin/stdout is only a fallback
    # so the public sample check (`python3 main.py < sample.txt`) keeps
    # working locally.
    import os
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        names = sorted(n for n in os.listdir(in_dir) if n.endswith('.in'))
    except OSError:
        names = []
    if names:
        for name in names:
            with open(os.path.join(in_dir, name), 'rb') as f:
                data = f.read().split()
            out = solve_batch(data)
            with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as f:
                f.write('\n'.join(out) + '\n')
        return
    data = sys.stdin.buffer.read().split()
    out = solve_batch(data)
    if out:
        sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
