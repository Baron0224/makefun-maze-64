#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python solver.

Reads the batch from the single file in /input, writes one
answer per maze to /output/<id>.out: fewest steps S->E or -1.

Speed design (scored on CPU time among correct entries,
0.75s cap per test, at most 250,000 cells per test):
- The whole input is read as bytes once; mazes are located
  by scanning for b'S' / b'E' with bytes.find instead of
  per-cell Python work.
- Each maze grid is kept as one flat bytes object with
  newlines stripped by a single replace, so neighbour tests
  are integer index arithmetic on bytes (fast in CPython).
- Bidirectional BFS, level by level from both ends,
  expanding the smaller frontier: on open mazes it explores
  roughly half the cells of one-way BFS, and the distance
  arrays are array('i') with -1 for unvisited.
- Walls are pre-marked in the distance array (value -2) so
  the inner loop is one array lookup per neighbour.
"""
import os
from array import array


def solve_one(grid, R, C, s, e):
    n = R * C
    da = array('i', [-1]) * n
    db = array('i', [-1]) * n
    # Mark walls with bytes.find in a loop over wall positions
    # only: mazes are mostly open, so this touches far fewer
    # cells than enumerating the whole grid.
    pos = grid.find(35)
    while pos >= 0:
        da[pos] = -2
        db[pos] = -2
        pos = grid.find(35, pos + 1)
    da[s] = 0
    db[e] = 0
    fa = [s]
    fb = [e]
    la = lb = 0
    while fa and fb:
        # expand the smaller frontier one level
        if len(fa) <= len(fb):
            la += 1
            nxt = []
            ap = nxt.append
            for v in fa:
                r, c = divmod(v, C)
                if r:
                    u = v - C
                    if da[u] == -1:
                        if db[u] >= 0:
                            return la + db[u]
                        da[u] = la
                        ap(u)
                if r + 1 < R:
                    u = v + C
                    if da[u] == -1:
                        if db[u] >= 0:
                            return la + db[u]
                        da[u] = la
                        ap(u)
                if c:
                    u = v - 1
                    if da[u] == -1:
                        if db[u] >= 0:
                            return la + db[u]
                        da[u] = la
                        ap(u)
                if c + 1 < C:
                    u = v + 1
                    if da[u] == -1:
                        if db[u] >= 0:
                            return la + db[u]
                        da[u] = la
                        ap(u)
            fa = nxt
        else:
            lb += 1
            nxt = []
            ap = nxt.append
            for v in fb:
                r, c = divmod(v, C)
                if r:
                    u = v - C
                    if db[u] == -1:
                        if da[u] >= 0:
                            return lb + da[u]
                        db[u] = lb
                        ap(u)
                if r + 1 < R:
                    u = v + C
                    if db[u] == -1:
                        if da[u] >= 0:
                            return lb + da[u]
                        db[u] = lb
                        ap(u)
                if c:
                    u = v - 1
                    if db[u] == -1:
                        if da[u] >= 0:
                            return lb + da[u]
                        db[u] = lb
                        ap(u)
                if c + 1 < C:
                    u = v + 1
                    if db[u] == -1:
                        if da[u] >= 0:
                            return lb + da[u]
                        db[u] = lb
                        ap(u)
            fb = nxt
    return -1


def main():
    names = os.listdir('/input')
    name = names[0]
    data = open('/input/' + name, 'rb').read()
    lines = data.split(b'\n')
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        rc = lines[idx].split()
        idx += 1
        R = int(rc[0])
        C = int(rc[1])
        grid = b''.join(lines[idx:idx + R])
        idx += R
        s = grid.find(b'S')
        e = grid.find(b'E')
        out.append(str(solve_one(grid, R, C, s, e)))
    os.makedirs('/output', exist_ok=True)
    path = '/output/' + name.rsplit('.', 1)[0] + '.out'
    with open(path, 'w') as f:
        f.write('\n'.join(out) + '\n')
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass


if __name__ == '__main__':
    main()
