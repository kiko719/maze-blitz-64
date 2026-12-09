"""Regenerate the 5 benchmark batches (64 mazes of 120x120 each, 921,600 cells)
used for the timings in README.md. Deterministic (seeds fixed in bench.py)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench import gen_open, gen_snake, gen_branchy, gen_blocked

BASE = os.path.dirname(os.path.abspath(__file__))


def write(name, gen):
    mazes = [gen() for _ in range(64)]
    with open(os.path.join(BASE, f'in_{name}.txt'), 'w') as f:
        f.write('64\n')
        for mz in mazes:
            f.write(f'{len(mz)} {len(mz[0])}\n')
            for row in mz:
                f.write(row.decode() + '\n')
    print(name, 'written')


for name, gen in [('open', gen_open), ('snake', gen_snake),
                  ('branchy', gen_branchy), ('blocked', gen_blocked)]:
    write(name, gen)
# mixed batch: 16 of each
random.seed(7)
gens = [gen_open, gen_snake, gen_branchy, gen_blocked]
mazes = []
for g in gens:
    mazes += [g() for _ in range(16)]
random.shuffle(mazes)
with open(os.path.join(BASE, 'in_mixed.txt'), 'w') as f:
    f.write('64\n')
    for mz in mazes:
        f.write(f'{len(mz)} {len(mz[0])}\n')
        for row in mz:
            f.write(row.decode() + '\n')
print('mixed written')
