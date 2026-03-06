import sys
import json

INDEX_TO_POS = {
    0: (0, 0),
    1: (..., ...),  # <-- fill all indices 1..60
    2: (..., ...),
    3: (..., ...),
    4: (..., ...),
    5: (..., ...),
    6: (..., ...),
    7: (..., ...),
    8: (..., ...),
    9: (2, 2),      # from assignment
    10: (..., ...),
    11: (..., ...),
    12: (..., ...),
    13: (..., ...),
    14: (..., ...),
    15: (..., ...),
    16: (..., ...),
    17: (..., ...),
    18: (..., ...),
    19: (..., ...),
    20: (..., ...),
    21: (..., ...),
    22: (..., ...),
    23: (..., ...),
    24: (..., ...),
    25: (..., ...),
    26: (..., ...),
    27: (1, -5),    # from assignment
    28: (..., ...),
    29: (..., ...),
    30: (..., ...),
    31: (..., ...),
    32: (..., ...),
    33: (..., ...),
    34: (..., ...),
    35: (..., ...),
    36: (..., ...),
    37: (..., ...),
    38: (..., ...),
    39: (..., ...),
    40: (..., ...),
    41: (..., ...),
    42: (..., ...),
    43: (..., ...),
    44: (..., ...),
    45: (..., ...),
    46: (..., ...),
    47: (..., ...),
    48: (..., ...),
    49: (..., ...),
    50: (..., ...),
    51: (..., ...),
    52: (..., ...),
    53: (..., ...),
    54: (..., ...),
    55: (..., ...),
    56: (..., ...),
    57: (..., ...),
    58: (..., ...),
    59: (..., ...),
    60: (..., ...),
}

# Reverse mapping for neighbour lookup – do not change
POS_TO_INDEX = {pos: idx for idx, pos in INDEX_TO_POS.items() if pos != (..., ...)}

def axial_distance(p, q):
    """Hex distance between two axial coordinates (x,y)."""
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    dz = -dx - dy
    return (abs(dx) + abs(dy) + abs(dz)) // 2

# ------------------------------------------------------------
# Game state – do not modify
# ------------------------------------------------------------
INITIAL_BOARD = [
    -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    2, 0, -1, 0, 1, 0, -1, 0, 2, 0, -1, 0, 1, 0, -1, 0, 2, 0, -1, 0, 1, 0, -1, 0
]
assert len(INITIAL_BOARD) == 61
board = INITIAL_BOARD[:]

# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------
def is_within_board(idx):
    return 0 <= idx < len(board)

def is_occupied(idx):
    return board[idx] in (1, 2)

def is_blocked(idx):
    return board[idx] == -1

def is_empty(idx):
    return board[idx] == 0

def get_owner(idx):
    return board[idx] if board[idx] in (1, 2) else None

def set_cell(idx, value):
    if is_within_board(idx):
        board[idx] = value

def get_neighbors(idx):
    """Return list of indices adjacent to idx (distance 1)."""
    if idx not in INDEX_TO_POS:
        return []
    x, y = INDEX_TO_POS[idx]
    candidates = [
        (x+1, y), (x, y+1), (x-1, y+1),
        (x-1, y), (x, y-1), (x+1, y-1)
    ]
    return [POS_TO_INDEX[c] for c in candidates if c in POS_TO_INDEX]

def distance_between(i, j):
    if i not in INDEX_TO_POS or j not in INDEX_TO_POS:
        return None
    return axial_distance(INDEX_TO_POS[i], INDEX_TO_POS[j])

def has_any_move(player):
    """Check if player (1 or 2) has any legal move."""
    for src in range(61):
        if get_owner(src) != player:
            continue
        for dst in range(61):
            if not is_empty(dst):
                continue
            d = distance_between(src, dst)
            if d in (1, 2):
                return True
    return False

def fill_empty_cells(owner):
    """Set all empty cells to owner (used when opponent has no moves)."""
    for i in range(61):
        if is_empty(i):
            set_cell(i, owner)

# ------------------------------------------------------------
# Command handlers
# ------------------------------------------------------------
def handle_get_name():
    # YOUR ACTUAL NAME !
    print("ONDREJ_KOPAS")

def handle_exit():
    sys.exit(0)

def handle_index_to_position(args):
    if not args:
        return
    try:
        idx = int(args[0])
        if idx in INDEX_TO_POS:
            x, y = INDEX_TO_POS[idx]
            print(f"[{x},{y}]")
        else:
            # fallback – should not happen if mapping is complete
            print("[0,0]")
    except:
        pass

def handle_distance_between(args):
    if len(args) < 2:
        return
    try:
        i1, i2 = int(args[0]), int(args[1])
        d = distance_between(i1, i2)
        if d is not None:
            print(d)
        else:
            print(0)
    except:
        pass

def handle_play_move(args):
    if not args:
        print("false")
        return
    move_str = args[0].strip()
    if not (move_str.startswith('[') and move_str.endswith(']')):
        print("false")
        return
    parts = move_str[1:-1].split(',')
    if len(parts) != 2:
        print("false")
        return
    try:
        start = int(parts[0])
        target = int(parts[1])
    except:
        print("false")
        return

    # Basic validity checks
    if not (is_within_board(start) and is_within_board(target)):
        print("false")
        return
    if is_blocked(target) or is_occupied(target):
        print("false")
        return
    owner = get_owner(start)
    if owner is None:
        print("false")
        return
    d = distance_between(start, target)
    if d not in (1, 2):
        print("false")
        return

    # Perform the move
    if d == 1:   # expansion
        set_cell(target, owner)
    else:        # jump
        set_cell(target, owner)
        set_cell(start, 0)

    # Capture adjacent opponent stones
    opponent = 3 - owner
    for nbr in get_neighbors(target):
        if get_owner(nbr) == opponent:
            set_cell(nbr, owner)

    # End‑game: if opponent has no moves, fill all empty cells
    if not has_any_move(opponent):
        fill_empty_cells(owner)

    print("true")

def handle_board_state():
    print(json.dumps(board, separators=(',', ':')))

def handle_game_over():
    empty = sum(1 for v in board if v == 0)
    if empty > 0:
        print("false")
        return
    cnt1 = sum(1 for v in board if v == 1)
    cnt2 = sum(1 for v in board if v == 2)
    if cnt1 > cnt2:
        print("true player1")
    elif cnt2 > cnt1:
        print("true player2")
    else:
        print("true draw")

def handle_next_move(args):
    if not args or args[0] not in ("player1", "player2"):
        print("[0,0]")
        return
    player = 1 if args[0] == "player1" else 2
    best_move = None
    best_gain = -1

    # Try every possible move for this player
    for src in range(61):
        if get_owner(src) != player:
            continue
        for dst in range(61):
            if not is_empty(dst):
                continue
            d = distance_between(src, dst)
            if d not in (1, 2):
                continue

            # Simulate the move (without changing the real board)
            # Count how many stones the player gains (new stones + captures)
            gain = 0
            if d == 1:
                gain += 1  # new stone
            # For jump: net stone count unchanged, but captures still count
            # Captures
            for nbr in get_neighbors(dst):
                if get_owner(nbr) == 3 - player:
                    gain += 1

            # Simple heuristic: higher gain is better
            if gain > best_gain:
                best_gain = gain
                best_move = (src, dst)

    if best_move:
        print(f"[{best_move[0]},{best_move[1]}]")
    else:
        # No legal move – should not happen if game not over, but fallback
        print("[0,0]")

# ------------------------------------------------------------
# Main loop
# ------------------------------------------------------------
def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        args = parts[1:]

        if cmd == "get_name":
            handle_get_name()
        elif cmd == "exit":
            handle_exit()
        elif cmd == "index_to_position":
            handle_index_to_position(args)
        elif cmd == "distance_between":
            handle_distance_between(args)
        elif cmd == "play_move":
            handle_play_move(args)
        elif cmd == "board_state":
            handle_board_state()
        elif cmd == "game_over":
            handle_game_over()
        elif cmd == "next_move":
            handle_next_move(args)
        # ignore unknown commands

if __name__ == "__main__":
    main()