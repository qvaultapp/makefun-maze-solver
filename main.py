#!/usr/bin/env python3
"""Fastest Python maze shortest-path solver.

Reads one grid maze ('#' wall, '.' open, 'S' start, 'E' goal; an optional
first line 'R C' giving the dimensions is accepted, as are space-separated
cells) and writes the length of the shortest path from S to E in steps,
or -1 when no path exists.

Method: level-by-level BFS over a flat byte grid with a bytearray of
visited marks, so each cell is touched once with minimal overhead.

Harness mode: /input/<id>.in -> /output/<id>.out (env dirs override).
Local mode: stdin -> stdout.
"""
import os
import sys


def parse(text):
    lines = [ln.rstrip('\r') for ln in text.split('\n')]
    lines = [ln for ln in lines if ln.strip() != '']
    if not lines:
        return None
    first = lines[0].split()
    if len(first) == 2 and all(p.isdigit() for p in first) and len(lines) > 1:
        rows, cols = int(first[0]), int(first[1])
        grid_lines = lines[1:1 + rows]
        if len(grid_lines) < rows:
            grid_lines = lines[1:]
    else:
        grid_lines = lines
        cols = max(len(ln.replace(' ', '')) for ln in grid_lines)
    rows = len(grid_lines)
    grid = bytearray(rows * cols)
    start = goal = -1
    for r, ln in enumerate(grid_lines):
        cells = ln.replace(' ', '') if ('#' in ln or 'S' in ln or 'E' in ln) else ln
        base = r * cols
        for c, ch in enumerate(cells[:cols]):
            if ch == '#':
                grid[base + c] = 1
            elif ch == 'S':
                start = base + c
            elif ch == 'E' or ch == 'G':
                goal = base + c
    # Pad short rows with walls so the rectangle is exact.
    for r, ln in enumerate(grid_lines):
        cells = ln.replace(' ', '') if ('#' in ln or 'S' in ln or 'E' in ln) else ln
        for c in range(len(cells), cols):
            grid[r * cols + c] = 1
    return grid, rows, cols, start, goal


def solve(text):
    parsed = parse(text)
    if parsed is None:
        return '-1\n'
    grid, rows, cols, start, goal = parsed
    if start < 0 or goal < 0:
        return '-1\n'
    if start == goal:
        return '0\n'
    # Walls double as visited marks: one bytearray check per neighbour.
    visited = bytearray(grid)
    visited[start] = 1
    frontier = [start]
    dist = 0
    last_row_start = (rows - 1) * cols
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for cell in frontier:
            col = cell % cols
            if col > 0:
                nb = cell - 1
                if not visited[nb] and not grid[nb]:
                    if nb == goal:
                        return str(dist) + '\n'
                    visited[nb] = 1
                    append(nb)
            if col < cols - 1:
                nb = cell + 1
                if not visited[nb] and not grid[nb]:
                    if nb == goal:
                        return str(dist) + '\n'
                    visited[nb] = 1
                    append(nb)
            if cell >= cols:
                nb = cell - cols
                if not visited[nb] and not grid[nb]:
                    if nb == goal:
                        return str(dist) + '\n'
                    visited[nb] = 1
                    append(nb)
            if cell < last_row_start:
                nb = cell + cols
                if not visited[nb] and not grid[nb]:
                    if nb == goal:
                        return str(dist) + '\n'
                    visited[nb] = 1
                    append(nb)
        frontier = nxt
    return '-1\n'


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        files = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    except OSError:
        files = []
    if files:
        os.makedirs(out_dir, exist_ok=True)
        for f in files:
            with open(os.path.join(in_dir, f)) as fh:
                result = solve(fh.read())
            with open(os.path.join(out_dir, f[:-3] + '.out'), 'w') as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.read()))


if __name__ == '__main__':
    main()
