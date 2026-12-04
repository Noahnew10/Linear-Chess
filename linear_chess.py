"""
linear chess is a matrix representation of a chess board. 
The board is represented as a 2D list, where each element represents a square on the board (row {a-h}, column {1-8}).
The pieces are represented by their respective characters, and empty squares are represented by a astrisk (*). 
The user choices will be represented by a list of tuples, where each tuple represents the coordinates of a square on the board 
"""
import copy

#matrix transition model is bad - doesn't actually change I matrix to move the piece to new piece
#piece actions i think doesn't work because piece[0] is a str and its adding ints

is_terminal = {
            "k": False,
            "K": False,                
            "Checkmate": True,
            "Stalemate": True,
            "Forfeit": True,}

start_board = {
# Black back rank (row 8)
    ("a", 8): {"bR": -5}, ("b", 8): {"bN": -3}, ("c", 8): {"bB": -3}, ("d", 8): {"bQ": -9}, ("e", 8): {"bK": -1000}, ("f", 8): {"bB": -3}, ("g", 8): {"bN": -3}, ("h", 8): {"bR": -5},
    # Black pawns (row 7)
    ("a", 7): {"bP": -1}, ("b", 7): {"bP": -1}, ("c", 7): {"bP": -1}, ("d", 7): {"bP": -1}, ("e", 7): {"bP": -1}, ("f", 7): {"bP": -1}, ("g", 7): {"bP": -1}, ("h", 7): {"bP": -1},

    # White pawns (row 2)
    ("a", 2): {"wP": 1}, ("b", 2): {"wP": 1}, ("c", 2): {"wP": 1}, ("d", 2): {"wP": 1}, ("e", 2): {"wP": 1}, ("f", 2): {"wP": 1}, ("g", 2): {"wP": 1}, ("h", 2): {"wP": 1},
    # White back rank (row 1)
    ("a", 1): {"wR": 5}, ("b", 1): {"wN": 3}, ("c", 1): {"wB": 3}, ("d", 1): {"wQ": 9}, ("e", 1): {"wK": 1000}, ("f", 1): {"wB": 3}, ("g", 1): {"wN": 3}, ("h", 1): {"wR": 5}
}
#assign empty squares (rows 3-6) for the start_board dictionary
for row in range(3,7):
    for col in range(1,9):
        start_board[(chr(col + 96), row)] = {"__": 0}

def create_board_vector(start_board: dict) -> list[dict[str, int]]:
    # Build a 64-element list ordered from a8 (0) to h1 (63)
    vec = [{"__": 0} for _ in range(64)]
    for (file_char, rank), piece_dict in start_board.items():
        idx = (8 - rank) * 8 + (ord(file_char) - ord('a'))
        vec[idx] = piece_dict.copy()
    return vec

#identity matrix for 8x8 chess board
I_matrix = [[1 if j == i else 0 for j in range(64)] for i in range(64)]

def print_dict(board_dict):
    """
    prints a visual output for a given board dict 
    """
    print("       a      b      c      d      e      f      g      h")
    print("  ---------------------------------------------------------")
    for row in range(8, 0, -1):
        row_str = f"{row} | "
        for col in range(1, 9):
            square = (chr(col + 96), row)
            #piece is a list of the int value of the piece at that square, or 0 if the square is empty
            piece = list(board_dict[square].keys()) 
            row_str += f"{piece} "
        print(row_str)
    print()


def print_matrix(matrix):
    """
    prints a visual output for a given matrix representation of the chess board
    """
    #matrix = matrix[::-1] #flip the matrix so that row 0 is at the bottom and row 7 is at the top
    print("       a         b           c          d          e            f           g           h    ")
    for i in range(8):
        row = matrix[i*8:(i+1)*8]
        print(f"{8-i}| {' '.join(str(x) for x in row)} |")
    print()

def print_board(state):
    "prints a visual output for a given state"
    #need to flip the board so that row 0 is at the bottom and row 7 is at the top
    state = state[::-1]
    print("    a b c d e f g h\n  -------------------")
    for i, row in enumerate(state):
        print(f"{8-i} | {' '.join(row)} |")
    print("  -------------------\n")

def matrix_multiply(A: list[list[int]], B: list[list[int]]) -> list[list[int]]:
    """
    handles matrix multiplication for chess board. should be I_matrix (64x64) times board_vector(64x1)
    result should be a new board_vector(64x1)
    """
    rows_A = len(A)
    cols_A = len(A[0])
    rows_B = len(B)

    if cols_A != rows_B:
        raise ValueError(f"Incompatible shapes: ({rows_A}x{cols_A}) cannot multiply ({rows_B}x1)")

    # Pre-allocate the result matrix filled with zeros: shape (rows_A x cols_B)
    result = [{"__": 0} for _ in range(rows_A)]

    # Compute dot products
    for i in range(rows_A):
        for k in range(cols_A):
            if A[i][k] == 1:
                result[i] = B[k].copy()
                break

    return result

def matrix_transition_model(matrix, piece, new_square):
    new_matrix = copy.deepcopy(matrix)
    I_matrix_operation = copy.deepcopy(I_matrix)
    locations = piece_actions(matrix, piece)
    blank = [0]
    if matrix[piece] == 0:
        raise ValueError("No piece to move at the given coordinates.")
    elif new_square in locations:
        I_matrix_operation[piece][piece] = 0 #zero starting square
        I_matrix_operation[new_square][new_square] = 0 #zero destination square (capture existing piece)
        I_matrix_operation[new_square][piece] = 1 #route piece from chosen square to new square
        result = matrix_multiply(I_matrix_operation, new_matrix)
        return result
    else:
        return blank #invalid move

    """
    code to swap values using dict manipulation
    temp = new_matrix[piece]
    new_matrix[piece] = new_matrix[new_square]
    new_matrix[new_square] = temp
    """
def piece_actions(board_vector: list[dict[str, int]], piece: int) -> list[int]:
    """
    Returns a list of valid destination indices (0-63) for the piece at `piece` (0-63),
    where row 0 is rank 8 (Black) and row 7 is rank 1 (White).
    """
    if not (0 <= piece < 64):
        raise ValueError("Piece index must be between 0 and 63.")

    piece_name, piece_val = next(iter(board_vector[piece].items()))
    if piece_val == 0:
        raise ValueError("No piece at the given index.")

    is_white = piece_val > 0
    row, col = divmod(piece, 8)
    actions = []

    def get_val(r: int, c: int) -> int:
        return next(iter(board_vector[r * 8 + c].values()))

    def on_board(r: int, c: int) -> bool:
        return 0 <= r < 8 and 0 <= c < 8

    def is_enemy(val: int) -> bool:
        return val < 0 if is_white else val > 0

    # 1. Pawns (White moves UP toward row 0; Black moves DOWN toward row 7)
    if piece_name in ("wP", "bP"):
        step = -1 if is_white else 1
        start_row = 6 if is_white else 1

        # Forward 1 square (must be empty, cannot capture straight ahead)
        if on_board(row + step, col) and get_val(row + step, col) == 0:
            actions.append((row + step) * 8 + col)
            # Forward 2 squares from starting row (both squares must be empty)
            if row == start_row and get_val(row + 2 * step, col) == 0:
                actions.append((row + 2 * step) * 8 + col)

        # Diagonal captures
        for dc in (-1, 1):
            nr, nc = row + step, col + dc
            if on_board(nr, nc) and is_enemy(get_val(nr, nc)):
                actions.append(nr * 8 + nc)

    # 2. Knights & Kings (Single-step jumps)
    elif piece_name[1] in ("N", "K"):
        offsets = (
            [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
            if piece_name[1] == "N"
            else [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
        )
        for dr, dc in offsets:
            nr, nc = row + dr, col + dc
            if on_board(nr, nc):
                target_val = get_val(nr, nc)
                if target_val == 0 or is_enemy(target_val):
                    actions.append(nr * 8 + nc)

    # 3. Bishops, Rooks, & Queens (Sliding rays)
    elif piece_name[1] in ("B", "R", "Q"):
        orthogonal = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        diagonal = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        directions = (
            orthogonal if piece_name[1] == "R"
            else diagonal if piece_name[1] == "B"
            else orthogonal + diagonal
        )
        for dr, dc in directions:
            for dist in range(1, 8):
                nr, nc = row + dr * dist, col + dc * dist
                if not on_board(nr, nc):
                    break
                target_val = get_val(nr, nc)
                if target_val == 0:
                    actions.append(nr * 8 + nc)
                elif is_enemy(target_val):
                    actions.append(nr * 8 + nc)
                    break
                else:  # Blocked by friendly piece
                    break

    return actions

def square_to_vector_index(piece: str) -> int:
    """
    converts a piece tuple (column, row) to a vector(matrix) index (0-63)
    """
    #piece = piece.strip().lower()
    
    #if len(piece) != 2 or piece not in "abcdefgh" or piece not in "12345678":
     #   raise ValueError(f"Invalid chess square: '{piece}'")
        
    col_idx = ord(piece[0]) - ord('a')   # 'a'->0, 'b'->1, ..., 'e'->4, ..., 'h'->7
    row_idx = 8 - int(piece[1])          # '8'->0, '7' -> 1
    
    return row_idx * 8 + col_idx

def get_input():
    """
    prompts user for input of a piece to move and a square to move to,
    returns an int index (0-63) for the piece and the new_square
    """
    print("Please enter the coordinates of the piece you want to move (column, row)")
    #piece_col = str(input("Column (a-h): "))   
    #piece_row = int(input("Row (1-8): "))
    piece = str(input("Column (a-h): ")) , int(input("Row (1-8): "))
    piece = square_to_vector_index(piece)
    print("Please enter the coordinates of the square you want to move to (column, row)")
    new_square = (str(input("Column (a-h): ")), int(input("Row (1-8): ")))
    new_square = square_to_vector_index(new_square)
    return piece, new_square

def chess_menu():
    curr_board = create_board_vector(start_board)
    turn = "White"  # White moves positive pieces, Black moves negative pieces
    
    while True:
        print("Current Board state:")
        print_matrix(curr_board)
        
        print("1. Make a move ")
        print("2. Reset board")
        print("3. Quit")
        
        choice = input("\nSelect an option (1-3)\n").strip()
        
        if choice == "3" or choice.lower() in ("q", "quit", "exit"):
            print("Thanks for playing!")
            break
            
        elif choice == "2":
            curr_board = create_board_vector(start_board)
            turn = "White"
            print("\nBoard reset to starting position.")
            continue
            
        #choice == "1":
        valid = False
        while not valid:
            piece, new_square = get_input()
            if "__" in curr_board[piece]:
                print("No piece at that location. Please try again.")
                continue
            temp_board = matrix_transition_model(curr_board, piece, new_square)
            if temp_board[0] == 0:
                print("Invalid move. Please try again.")
                continue
            else:
                curr_board = temp_board
                valid = True



if __name__ == '__main__':
    print("Welcome to Linear Chess!\n")
    #print("Initial Board State:\n")
    #print_dict(start_board)
    #print("64x64 Identity Matrix for 8x8 chess board:\n")
    #print(I_matrix)
    chess_menu()



    

    """
        using easy array swaps
    next_state = transition_model(curr_board, piece, new_square)
    print("\nNew Board State after the move:\n")
    print_board(next_state)
    """

