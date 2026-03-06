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
    """Vzdálenost dvou buněk podle souřadnicového systému."""
    x1, y1 = INDEX_TO_POS[idx1]
    x2, y2 = INDEX_TO_POS[idx2]
    return (abs(x1 - x2) + abs(y1 - y2)) // 2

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
    Vrací True (pro jednotné použití).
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
        return "PETR_NOVAK", False, board

    elif cmd == "index_to_position":
        idx = int(args[0])
        pos = INDEX_TO_POS[idx]
        return json.dumps([pos[0], pos[1]]), False, board

    elif cmd == "distance_between":
        idx1, idx2 = map(int, args[:2])
        return str(distance(idx1, idx2)), False, board

    elif cmd == "play_move":
        # args[0] by měl být JSON řetězec jako "[37,60]"
        move_str = args[0].strip()
        start, target = json.loads(move_str)

        # Základní kontroly legálnosti
        if not (0 <= start < BOARD_SIZE and 0 <= target < BOARD_SIZE):
            return "false", False, board
        if board[start] not in (1, 2):
            return "false", False, board
        if board[target] != 0:
            return "false", False, board
        d = distance(start, target)
        if d not in (1, 2):
            return "false", False, board

        # Provedeme tah (modifikujeme kopii?)
        # Protože měníme board, musíme pracovat s kopií? V tomto režimu přímo modifikujeme.
        # Pro interaktivní režim chceme změnit globální board. Zde předáme board a ten se změní.
        new_board = board[:]  # vytvoříme kopii pro případ, že bychom chtěli zachovat původní?
        # Ale podle zadání máme měnit stav. Pro jednoduchost modifikujeme přímo předaný seznam.
        # Abychom zachovali čistotu, vrátíme nový board.
        apply_move(board, start, target, board[start])
        return "true", False, board

    elif cmd == "board_state":
        return json.dumps(board), False, board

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
            return json.dumps(list(best_move)), False, board
        else:
            return json.dumps([-1, -1]), False, board

    else:
        # Neznámý příkaz – podle zadání se nic nevypisuje? Ale raději mlčky ignorujeme.
        return None, False, board

# ==================== HLAVNÍ SMYČKA ====================

def main():
    board = INITIAL_BOARD[:]  # aktuální stav hry

    # Pokud jsou zadány argumenty příkazové řádky, zpracujeme je jako jeden příkaz a skončíme
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        args = sys.argv[2:]
        output, should_exit, new_board = process_command(cmd, args, board)
        if output is not None:
            print(output, flush=True)
        return

    # Jinak interaktivní režim – čteme řádky ze stdin
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue

        parts = line.split(maxsplit=1)
        cmd = parts[0]
        args = []
        if len(parts) > 1:
            # Pro jednoduchost rozdělíme argumenty mezerou, ale play_move má jeden argument s mezerami?
            # Ve skutečnosti příkazy jako "play_move [37,60]" mají jeden argument, který obsahuje mezeru? Ne, je to bez mezery.
            # "distance_between 0 1" má dva argumenty oddělené mezerou.
            # Zde používáme maxsplit=1, takže args[0] je celý zbytek řádku.
            # To funguje pro play_move, ale pro distance_between by to dalo "0 1" jako jeden string.
            # Musíme parsovat podle toho, co příkaz očekává.
            # Jednodušší: použijeme split() bez maxsplit a první slovo je příkaz, zbytek jsou argumenty.
            # Předěláme:

            # Lepší: rozdělíme na všechna slova
            tokens = line.split()
            cmd = tokens[0]
            args = tokens[1:]

        output, should_exit, new_board = process_command(cmd, args, board)
        if output is not None:
            print(output, flush=True)
        board = new_board
        if should_exit:
            break

if __name__ == "__main__":
    main()