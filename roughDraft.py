import random
import copy

BOARD_SIZE = 4

WHITE = "WHITE"
BLACK = "BLACK"

WHITE_PIECES = {
    "P": "Pawn",
    "R": "Rook",
    "N": "Knight",
    "K": "King"
}

BLACK_PIECES = {
    "p": "Pawn",
    "r": "Rook",
    "n": "Knight",
    "k": "King"
}


class ChessGame:

    def __init__(self):
        self.reset_game()

    def reset_game(self):

        self.board = [
            ['n', 'p', 'k', 'r'],
            ['.', '.', '.', '.'],
            ['.', '.', '.', '.'],
            ['N', 'P', 'K', 'R']
        ]

        self.turn = WHITE
        self.game_over = False
    
    # ==========================================
    # BOARD DISPLAY
    # ==========================================

    def print_board(self):

        print("\n    A   B   C   D")
        print("  +---+---+---+---+")

        for row in range(BOARD_SIZE):
            display_row = BOARD_SIZE - row

            print(f"{display_row} |", end="")

            for col in range(BOARD_SIZE):
                print(f" {self.board[row][col]} |", end="")

            print(f" {display_row}")
            print("  +---+---+---+---+")

        print("    A   B   C   D\n")

    # ==========================================
    # COORDINATE PARSING
    # ==========================================

    def parse_coordinate(self, coord):

        coord = coord.strip().replace("(", "").replace(")", "")

        try:
            col_letter, row_number = coord.split(",")

            col_letter = col_letter.upper().strip()
            row_number = row_number.strip()

            col = ord(col_letter) - ord('A')
            row = BOARD_SIZE - int(row_number)

            if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
                return row, col

        except:
            pass

        return None

    # ==========================================
    # PIECE HELPERS
    # ==========================================

    def is_white_piece(self, piece):
        return piece.isupper()

    def is_black_piece(self, piece):
        return piece.islower()

    def is_enemy(self, piece1, piece2):

        if piece1 == '.' or piece2 == '.':
            return False

        return (
            self.is_white_piece(piece1) and self.is_black_piece(piece2)
        ) or (
            self.is_black_piece(piece1) and self.is_white_piece(piece2)
        )

    # ==========================================
    # MOVE VALIDATION
    # ==========================================

    def is_valid_move(self, start, end, player):

        sr, sc = start
        er, ec = end

        piece = self.board[sr][sc]
        target = self.board[er][ec]

        # Empty square
        if piece == '.':
            return False, "No piece selected."

        # Wrong player piece
        if player == WHITE and not self.is_white_piece(piece):
            return False, "That is not your piece."

        if player == BLACK and not self.is_black_piece(piece):
            return False, "That is not your piece."

        # Friendly fire
        if target != '.':
            if player == WHITE and self.is_white_piece(target):
                return False, "Cannot capture your own piece."

            if player == BLACK and self.is_black_piece(target):
                return False, "Cannot capture your own piece."

        piece_type = piece.upper()

        if piece_type == 'P':
            return self.validate_pawn(start, end, piece)

        elif piece_type == 'R':
            return self.validate_rook(start, end)

        elif piece_type == 'N':
            return self.validate_knight(start, end)

        elif piece_type == 'K':
            return self.validate_king(start, end)

        return False, "Unknown piece."

    # ==========================================
    # PAWN MOVEMENT
    # ==========================================

    def validate_pawn(self, start, end, piece):

        sr, sc = start
        er, ec = end

        direction = -1 if piece.isupper() else 1

        # Forward move
        if sc == ec:

            if er == sr + direction and self.board[er][ec] == '.':
                return True, ""

        # Diagonal capture
        if abs(sc - ec) == 1 and er == sr + direction:

            if self.board[er][ec] != '.' and self.is_enemy(piece, self.board[er][ec]):
                return True, ""

        return False, "Invalid pawn move."

    # ==========================================
    # ROOK MOVEMENT
    # ==========================================

    def validate_rook(self, start, end):

        sr, sc = start
        er, ec = end

        # Must move straight
        if sr != er and sc != ec:
            return False, "Rook moves horizontally or vertically."

        # Horizontal
        if sr == er:

            step = 1 if ec > sc else -1

            for c in range(sc + step, ec, step):
                if self.board[sr][c] != '.':
                    return False, "Path is blocked."

        # Vertical
        else:

            step = 1 if er > sr else -1

            for r in range(sr + step, er, step):
                if self.board[r][sc] != '.':
                    return False, "Path is blocked."

        return True, ""

    # ==========================================
    # KNIGHT MOVEMENT
    # ==========================================

    def validate_knight(self, start, end):

        sr, sc = start
        er, ec = end

        row_diff = abs(sr - er)
        col_diff = abs(sc - ec)

        if (row_diff == 2 and col_diff == 1) or \
           (row_diff == 1 and col_diff == 2):

            return True, ""

        return False, "Invalid knight move."

    # ==========================================
    # KING MOVEMENT
    # ==========================================

    def validate_king(self, start, end):

        sr, sc = start
        er, ec = end

        row_diff = abs(sr - er)
        col_diff = abs(sc - ec)

        if row_diff <= 1 and col_diff <= 1:
            return True, ""

        return False, "Invalid king move."

    # ==========================================
    # MOVE EXECUTION
    # ==========================================

    def move_piece(self, start, end):

        sr, sc = start
        er, ec = end

        piece = self.board[sr][sc]

        self.board[er][ec] = piece
        self.board[sr][sc] = '.'

        # Pawn promotion
        if piece == 'P' and er == 0:
            self.board[er][ec] = 'K'
            print("White pawn promoted to King!")

        elif piece == 'p' and er == BOARD_SIZE - 1:
            self.board[er][ec] = 'k'
            print("Black pawn promoted to King!")

    # ==========================================
    # CHECK DETECTION
    # ==========================================

    def find_king(self, player):

        target = 'K' if player == WHITE else 'k'

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == target:
                    return (r, c)

        return None

    def is_in_check(self, player):

        king_pos = self.find_king(player)

        if king_pos is None:
            return True

        opponent = BLACK if player == WHITE else WHITE

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):

                piece = self.board[r][c]

                if piece == '.':
                    continue

                if opponent == WHITE and piece.isupper():

                    valid, _ = self.is_valid_move(
                        (r, c),
                        king_pos,
                        WHITE
                    )

                    if valid:
                        return True

                elif opponent == BLACK and piece.islower():

                    valid, _ = self.is_valid_move(
                        (r, c),
                        king_pos,
                        BLACK
                    )

                    if valid:
                        return True

        return False

    # ==========================================
    # LEGAL MOVE GENERATION
    # ==========================================

    def get_all_moves(self, player):

        moves = []

        for sr in range(BOARD_SIZE):
            for sc in range(BOARD_SIZE):

                piece = self.board[sr][sc]

                if piece == '.':
                    continue

                if player == WHITE and not piece.isupper():
                    continue

                if player == BLACK and not piece.islower():
                    continue

                for er in range(BOARD_SIZE):
                    for ec in range(BOARD_SIZE):

                        valid, _ = self.is_valid_move(
                            (sr, sc),
                            (er, ec),
                            player
                        )

                        if valid:

                            temp = copy.deepcopy(self.board)

                            self.move_piece((sr, sc), (er, ec))

                            if not self.is_in_check(player):
                                moves.append(
                                    ((sr, sc), (er, ec))
                                )

                            self.board = temp

        return moves

    # ==========================================
    # CHECKMATE / STALEMATE
    # ==========================================

    def check_game_state(self):

        opponent = BLACK if self.turn == WHITE else WHITE

        legal_moves = self.get_all_moves(opponent)

        if self.is_in_check(opponent):

            print("Check!")

            if len(legal_moves) == 0:

                self.print_board()

                if opponent == WHITE:
                    print("Checkmate: You Lose!")
                else:
                    print("Checkmate: You Win!")

                self.game_over = True

        else:

            if len(legal_moves) == 0:

                self.print_board()
                print("Stalemate!")
                self.game_over = True

    # ==========================================
    # PLAYER TURN
    # ==========================================

    def player_turn(self):

        while True:

            print("Your Turn")

            start_input = input("Select a piece (example A,1): ")
            start = self.parse_coordinate(start_input)

            if start is None:
                print("Invalid coordinate.")
                continue

            end_input = input("Select a move: ")
            end = self.parse_coordinate(end_input)

            if end is None:
                print("Invalid coordinate.")
                continue

            valid, message = self.is_valid_move(
                start,
                end,
                WHITE
            )

            if not valid:
                print("Invalid move:", message)
                continue

            # Prevent self-check
            temp = copy.deepcopy(self.board)

            self.move_piece(start, end)

            if self.is_in_check(WHITE):

                self.board = temp
                print("Invalid move: Cannot move into check.")
                continue

            break

    # ==========================================
    # AI TURN
    # ==========================================

    def ai_turn(self):

        print("Black's Turn")

        moves = self.get_all_moves(BLACK)

        if len(moves) == 0:
            return

        move = random.choice(moves)

        start, end = move

        sr, sc = start
        er, ec = end

        piece = self.board[sr][sc]

        self.move_piece(start, end)

        print(
            f"{piece.upper()} moved to "
            f"{chr(ec + ord('A'))},{BOARD_SIZE - er}"
        )

    # ==========================================
    # MAIN GAME LOOP
    # ==========================================

    def play(self):

        print("*** Welcome to Adversarial Chess ***")
        print("You are White")

        while not self.game_over:

            self.print_board()

            if self.turn == WHITE:
                self.player_turn()
            else:
                self.ai_turn()

            self.check_game_state()

            self.turn = BLACK if self.turn == WHITE else WHITE

        again = input("\nPlay Again? (y/n): ")

        if again.lower() == 'y':
            self.reset_game()
            self.play()
        else:
            print("Thank you for playing!")


# ==========================================
# RUN GAME
# ==========================================

if __name__ == "__main__":

    game = ChessGame()
    game.play()
