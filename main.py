#!/usr/bin/env python3
"""Shortest path in a maze: level-synchronous bidirectional breadth-first search.

Input is a batch of mazes (a count T, then for each maze its height and
width followed by that many grid rows). Output is one line per maze: the
fewest steps from S to E, or -1 when E is unreachable.

The search expands the smaller frontier one level at a time. A cell newly
reached by one side that the other side already knows gives a candidate
answer of (new level) + (other side's distance); the best such candidate
over the whole level is kept, and expansion stops once the sum of the two
current levels plus one can no longer beat it. Grids are padded with a
wall border so neighbour tests need no bounds checks.
"""

import os
import sys

WALL_BYTE = 35  # ord('#')


def maze_distance(rows_bytes, height, width, start, goal):  # padded-grid BFS
    """rows_bytes: flat grid bytes of length height * width.
    start/goal: flat indices. Returns the shortest step count or -1."""
    if start == goal:
        return 0
    padded_width = width + 2
    padded = bytearray(b"#" * (padded_width * (height + 2)))
    for r in range(height):
        padded[(r + 1) * padded_width + 1:
               (r + 1) * padded_width + 1 + width] = \
            rows_bytes[r * width:(r + 1) * width]
    board = bytes(padded)
    origin = (start // width + 1) * padded_width + 1 + (start % width)
    target = (goal // width + 1) * padded_width + 1 + (goal % width)
    total = padded_width * (height + 2)
    seen_from_start = [-1] * total
    seen_from_goal = [-1] * total
    out_frontier = [origin]
    in_frontier = [target]
    seen_from_start[origin] = 0
    seen_from_goal[target] = 0
    out_level = 0
    in_level = 0
    answer = -1

    while out_frontier and in_frontier:
        if len(out_frontier) <= len(in_frontier):
            my_seen, other_seen = seen_from_start, seen_from_goal
            frontier, my_level = out_frontier, out_level
            expanding_start = True
        else:
            my_seen, other_seen = seen_from_goal, seen_from_start
            frontier, my_level = in_frontier, in_level
            expanding_start = False
        other_level = in_level if expanding_start else out_level
        if answer != -1 and my_level + other_level + 1 >= answer:
            break
        nxt = []
        push = nxt.append
        new_level = my_level + 1
        data = board
        wall = WALL_BYTE
        _os = other_seen; _pw = padded_width
        for cell in frontier:
            nb = cell - _pw
            if my_seen[nb] < 0 and data[nb] != wall:
                my_seen[nb] = new_level; push(nb)
                od = _os[nb]
                if od >= 0 and (answer < 0 or new_level + od < answer):
                    answer = new_level + od
            nb = cell + _pw
            if my_seen[nb] < 0 and data[nb] != wall:
                my_seen[nb] = new_level; push(nb)
                od = _os[nb]
                if od >= 0 and (answer < 0 or new_level + od < answer):
                    answer = new_level + od
            nb = cell - 1
            if my_seen[nb] < 0 and data[nb] != wall:
                my_seen[nb] = new_level; push(nb)
                od = _os[nb]
                if od >= 0 and (answer < 0 or new_level + od < answer):
                    answer = new_level + od
            nb = cell + 1
            if my_seen[nb] < 0 and data[nb] != wall:
                my_seen[nb] = new_level; push(nb)
                od = _os[nb]
                if od >= 0 and (answer < 0 or new_level + od < answer):
                    answer = new_level + od
        if expanding_start:
            out_frontier = nxt
            out_level = new_level
        else:
            in_frontier = nxt
            in_level = new_level
    return answer


def solve_batch(data):
    """Parse a whole input file and return one answer per maze."""
    lines = data.split(b"\n")
    if not lines or not lines[0]:
        return []
    count = int(lines[0])
    pos = 1
    results = []
    for _ in range(count):
        height, width = map(int, lines[pos].split())
        pos += 1
        rows = lines[pos:pos + height]
        pos += height
        start = goal = -1
        for r, row in enumerate(rows):
            if start < 0:
                hit = row.find(b"S")
                if hit >= 0:
                    start = r * width + hit
            if goal < 0:
                hit = row.find(b"E")
                if hit >= 0:
                    goal = r * width + hit
            if start >= 0 and goal >= 0:
                break
        if start < 0 or goal < 0:
            results.append(-1)
            continue
        results.append(maze_distance(b"".join(rows), height, width,
                                     start, goal))
    return results


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if in_dir and out_dir:
        try:
            names = sorted(n for n in os.listdir(in_dir)
                           if n.endswith(".in"))
        except OSError:
            names = []
        if names:
            os.makedirs(out_dir, exist_ok=True)
            for name in names:
                with open(os.path.join(in_dir, name), "rb") as fh:
                    payload = fh.read()
                with open(os.path.join(out_dir, name[:-3] + ".out"),
                          "w") as fh:
                    fh.write("\n".join(map(str, solve_batch(payload)))
                             + "\n")
            return
    sys.stdout.write("\n".join(map(str, solve_batch(sys.stdin.buffer.read())))
                     + "\n")


if __name__ == "__main__":
    main()
