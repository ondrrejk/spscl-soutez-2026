import sys
import json

# ==================== KONSTANTY A DATA ====================

BOARD_SIZE = 61

# Počáteční stav desky (podle přílohy a příkladů)
INITIAL_BOARD = [
    -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, -1, 0, 1, 0, -1, 0, 2, 0, -1, 0,
    1, 0, -1, 0, 2, 0, -1, 0, 1, 0, -1, 0
]

# Mapování index → (x, y) podle obrázku 7
INDEX_TO_POS = {
    0: (0, 0),
    1: (0, 2),
    2: (1, 1),
    3: (1, -1),
    4: (0, -2),
    5: (-1, -1),
    6: (-1, 1),
    7: (0, 4),
    8: (1, 3),
    9: (2, 2),
    10: (2, 0),
    11: (2, -2),
    12: (1, -3),
    13: (0, -4),
    14: (-1, -3),
    15: (-2, -2),
    16: (-2, 0),
    17: (-2, 2),
    18: (-1, 3),
    19: (0, 6),
    20: (1, 5),
    21: (2, 4),
    22: (3, 3),
    23: (3, 1),
    24: (3, -1),
    25: (3, -3),
    26: (2, -4),
    27: (1, -5),
    28: (0, -6),
    29: (-1, -5),
    30: (-2, -4),
    31: (-3, -3),
    32: (-3, -1),
    33: (-3, 1),
    34: (-3, 3),
    35: (-2, 4),
    36: (-1, 5),
    37: (0, 8),
    38: (1, 7),
    39: (2, 6),
    40: (3, 5),
    41: (4, 4),
    42: (4, 2),
    43: (4, 0),
    44: (4, -2),
    45: (4, -4),
    46: (3, -5),
    47: (2, -6),
    48: (1, -7),
    49: (0, -8),
    50: (-1, -7),
    51: (-2, -6),
    52: (-3, -5),
    53: (-4, -4),
    54: (-4, -2),
    55: (-4, 0),
    56: (-4, 2),
    57: (-4, 4),
    58: (-3, 5),
    59: (-2, 6),
    60: (-1, 7),
}

# ==================== POMOCNÉ FUNKCE ====================

def distance(idx1, idx2):
    """Vzdálenost dvou buněk podle správného hexagonálního vzorce."""
    x1, y1 = INDEX_TO_POS[idx1]
    x2, y2 = INDEX_TO_POS[idx2]
    dx = x1 - x2
    dy = y1 - y2
    # Převod na krychlové souřadnice
    du = (dx + dy) // 2
    dv = (dx - dy) // 2
    dw = -dx
    return (abs(du) + abs(dv) + abs(dw)) // 2

# Předpočítání sousedů (vzdálenost 1)
_neighbors = {i: [] for i in range(BOARD_SIZE)}
for i in range(BOARD_SIZE):
    for j in range(i + 1, BOARD_SIZE):
        if distance(i, j) == 1:
            _neighbors[i].append(j)
            _neighbors[j].append(i)

def has_any_move(board, player):
    """Vrací True, pokud hráč 'player' (1 nebo 2) má alespoň jeden platný tah."""
    for start in range(BOARD_SIZE):
        if board[start] == player:
            for target in range(BOARD_SIZE):
                if board[target] == 0:
                    d = distance(start, target)
                    if d == 1 or d == 2:
                        return True
    return False

def apply_move(board, start, target, player):
    """
    Provede tah na desce (modifikuje board).
    Předpokládá, že tah je legální.
    """
    d = distance(start, target)
    if d == 1:          # expanze
        board[target] = player
        # start zůstává
    else:               # skok
        board[target] = player
        board[start] = 0

    opponent = 2 if player == 1 else 1
    for n in _neighbors[target]:
        if board[n] == opponent:
            board[n] = player

    # Pokud soupeř nemá žádný tah, zaplníme všechny volné buňky
    if not has_any_move(board, opponent):
        for i in range(BOARD_SIZE):
            if board[i] == 0:
                board[i] = player
    return True

def evaluate(board, player):
    """Ohodnocení stavu pro daného hráče: rozdíl počtu jeho a soupeřových kamenů."""
    opponent = 2 if player == 1 else 1
    return board.count(player) - board.count(opponent)

# ==================== ZPRACOVÁNÍ JEDNOHO PŘÍKAZU ====================

def process_command(cmd, args, board):
    """Zpracuje jeden příkaz a vrátí (output_string, should_exit, new_board)."""
    if cmd == "exit":
        return None, True, board

    elif cmd == "get_name":
        return "JOHN_DOE", False, board

    elif cmd == "index_to_position":
        idx = int(args[0])
        x, y = INDEX_TO_POS[idx]
        return f"[{x},{y}]", False, board

    elif cmd == "distance_between":
        idx1, idx2 = map(int, args[:2])
        return str(distance(idx1, idx2)), False, board

    elif cmd == "play_move":
        move_str = args[0].strip()
        start, target = json.loads(move_str)

        if not (0 <= start < BOARD_SIZE and 0 <= target < BOARD_SIZE):
            return "false", False, board
        if board[start] not in (1, 2):
            return "false", False, board
        if board[target] != 0:
            return "false", False, board
        d = distance(start, target)
        if d not in (1, 2):
            return "false", False, board

        # Provedeme tah na kopii a vrátíme nový stav
        new_board = board[:]
        apply_move(new_board, start, target, board[start])
        return "true", False, new_board

    elif cmd == "board_state":
        return json.dumps(board, separators=(',', ':')), False, board

    elif cmd == "game_over":
        if any(cell == 0 for cell in board):
            return "false", False, board
        else:
            cnt1 = board.count(1)
            cnt2 = board.count(2)
            if cnt1 > cnt2:
                return "true player1", False, board
            elif cnt2 > cnt1:
                return "true player2", False, board
            else:
                return "true draw", False, board

    elif cmd == "next_move":
        player_str = args[0].strip()
        player = 1 if player_str == "player1" else 2

        best_move = None
        best_score = -10**9

        for start in range(BOARD_SIZE):
            if board[start] == player:
                for target in range(BOARD_SIZE):
                    if board[target] == 0:
                        d = distance(start, target)
                        if d == 1 or d == 2:
                            sim_board = board[:]
                            apply_move(sim_board, start, target, player)
                            score = evaluate(sim_board, player)
                            if score > best_score:
                                best_score = score
                                best_move = (start, target)

        if best_move:
            # Provedeme tah na aktuální desce (protože "odehrání")
            new_board = board[:]
            apply_move(new_board, best_move[0], best_move[1], player)
            return f"[{best_move[0]},{best_move[1]}]", False, new_board
        else:
            # Žádný tah – to by nemělo nastat, ale pro jistotu
            return "[-1,-1]", False, board

    else:
        # Neznámý příkaz – mlčky ignorujeme (nic nevracíme)
        return None, False, board

# ==================== HLAVNÍ SMYČKA (interaktivní) ====================

def main():
    board = INITIAL_BOARD[:]

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            line = line.strip()
            if not line:
                continue

            tokens = line.split()
            cmd = tokens[0]
            args = tokens[1:]

            output, should_exit, new_board = process_command(cmd, args, board)
            if output is not None:
                print(output, flush=True)
            board = new_board
            if should_exit:
                break
        except (KeyboardInterrupt, EOFError):
            break

if __name__ == "__main__":
    main()
