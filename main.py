import os
import sys

# Fewest moves for each 4x4 sliding puzzle in the input file.
# Iterative-deepening A* guided by Manhattan distance plus linear
# conflicts: two tiles in their goal row (or column) in reversed
# order force at least two extra moves, so each conflict adds 2.
# The heuristic never overestimates, so the first depth that
# reaches the goal is the exact fewest-move count for that board.

GOAL = list(range(1, 16)) + [0]
# MANHATTAN[tile][pos]: distance from pos to the tile's goal cell.
MANHATTAN = [[0] * 16 for _ in range(16)]
for tile in range(1, 16):
    goal_row, goal_col = divmod(tile - 1, 4)
    for pos in range(16):
        row, col = divmod(pos, 4)
        MANHATTAN[tile][pos] = abs(row - goal_row) + abs(col - goal_col)
# NEIGHBORS[pos]: cells beside pos, in a fixed order.
NEIGHBORS = []
for pos in range(16):
    row, col = divmod(pos, 4)
    near = []
    if row > 0:
        near.append(pos - 4)
    if row < 3:
        near.append(pos + 4)
    if col > 0:
        near.append(pos - 1)
    if col < 3:
        near.append(pos + 1)
    NEIGHBORS.append(near)

_conflict_cache = {}


def line_conflicts(line_index, tiles, horizontal):
    """Linear conflicts among tiles of one row (or column)."""
    key = (line_index, tiles, horizontal)
    cached = _conflict_cache.get(key)
    if cached is not None:
        return cached
    goal_order = []
    for tile in tiles:
        if tile == 0:
            continue
        goal_row, goal_col = divmod(tile - 1, 4)
        if horizontal and goal_row == line_index:
            goal_order.append(goal_col)
        elif not horizontal and goal_col == line_index:
            goal_order.append(goal_row)
    conflicts = 0
    for i in range(len(goal_order)):
        for j in range(i + 1, len(goal_order)):
            if goal_order[i] > goal_order[j]:
                conflicts += 1
    _conflict_cache[key] = conflicts
    return conflicts


def heuristic(board):
    total = 0
    for pos, tile in enumerate(board):
        if tile:
            total += MANHATTAN[tile][pos]
    for row in range(4):
        total += 2 * line_conflicts(row, tuple(board[row * 4:row * 4 + 4]), True)
    for col in range(4):
        column = (board[col], board[col + 4], board[col + 8], board[col + 12])
        total += 2 * line_conflicts(col, column, False)
    return total


def search(board, blank, g, bound, previous_blank):
    """Depth-first search to bound; returns goal depth or next bound."""
    h = heuristic(board)
    f = g + h
    if f > bound:
        return f
    if h == 0:
        return -g  # solved at depth g, signalled by the negative
    next_bound = None
    moves = []
    for near in NEIGHBORS[blank]:
        if near == previous_blank:
            continue
        tile = board[near]
        delta = MANHATTAN[tile][blank] - MANHATTAN[tile][near]
        moves.append((delta, near))
    moves.sort()
    for _, near in moves:
        board[blank], board[near] = board[near], board[blank]
        result = search(board, near, g + 1, bound, blank)
        board[blank], board[near] = board[near], board[blank]
        if result <= 0:
            return result
        if next_bound is None or result < next_bound:
            next_bound = result
    return next_bound


def solve(board):
    if board == GOAL:
        return 0
    blank = board.index(0)
    bound = heuristic(board)
    while True:
        result = search(board, blank, 0, bound, -1)
        if result <= 0:
            return -result
        bound = result


def main():
    input_dir = "/input"
    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if not names:
        raise SystemExit("no input file in /input")
    name = sorted(names)[0]
    with open(os.path.join(input_dir, name), encoding="utf-8") as f:
        numbers = [int(word) for word in f.read().split()]
    answers = []
    for start in range(0, len(numbers), 16):
        answers.append(str(solve(numbers[start:start + 16])))
    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join("/output", out_name), "w", encoding="utf-8") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
