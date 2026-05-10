# CSIT 461- Intro to AI/Knowledge Engineering
# Shahin Mehdipour Ataee
# SUNY Fredonia
# Spring 2026

# Bonus Project- 4x4 Adversarial Chess
# Aaron Burkett
# 5/7/2026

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

PIECE_SYMBOLS = {
    "P": "♙",
    "R": "♖",
    "N": "♘",
    "K": "♔",
    "p": "♟",
    "r": "♜",
    "n": "♞",
    "k": "♚",
    ".": "."
}


class ChessGame:

    def __init__(self):
        self.reset_game()

    # Game Initialization

    def reset_game(self):

        self.board = [
            ["n", "p", "k", "r"],
            [".", ".", ".", "."],
            [".", ".", ".", "."],
            ["N", "P", "K", "R"]
        ]

        self.turn = WHITE
        self.game_over = False

    # Print Board Function

    def print_board(self):

        column_labels = ["A", "B", "C", "D"]

        print("\n    " + "   ".join(column_labels))
        print("  +" + "---+" * BOARD_SIZE)

        for row in range(BOARD_SIZE):

            display_row = BOARD_SIZE - row
            print(f"{display_row} |", end="")

            for col in range(BOARD_SIZE):

                piece = self.board[row][col]
                symbol = PIECE_SYMBOLS[piece]

                print(f" {symbol} |", end="")

            print(f" {display_row}")
            print("  +" + "---+" * BOARD_SIZE)

        print("    " + "   ".join(column_labels))
        print()

    # Parse Coordinates Function

    def parse_coordinate(self, coordinate):

        coordinate = coordinate.strip().replace("(", "").replace(")", "")

        try:
            column_letter, row_number = coordinate.split(",")

            column_letter = column_letter.upper().strip()
            row_number = int(row_number.strip())

            col = ord(column_letter) - ord("A")
            row = BOARD_SIZE - row_number

            if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
                return row, col

        except ValueError:
            return None

        return None

    # Chess Piece Helper Functions

    def is_white_piece(self, piece):
        return piece.isupper()

    def is_black_piece(self, piece):
        return piece.islower()

    def is_enemy_piece(self, piece_one, piece_two):

        if piece_one == "." or piece_two == ".":
            return False

        return (
            self.is_white_piece(piece_one) and self.is_black_piece(piece_two)
        ) or (
            self.is_black_piece(piece_one) and self.is_white_piece(piece_two)
        )

    # Chess Piece Movement Validation

    def is_valid_move(self, start, end, player):

        start_row, start_col = start
        end_row, end_col = end

        piece = self.board[start_row][start_col]
        target_piece = self.board[end_row][end_col]

        if piece == ".":
            return False, "No piece selected."

        if player == WHITE and not self.is_white_piece(piece):
            return False, "Selected piece does not belong to White."

        if player == BLACK and not self.is_black_piece(piece):
            return False, "Selected piece does not belong to Black."

        if target_piece != ".":

            if player == WHITE and self.is_white_piece(target_piece):
                return False, "Cannot capture your own piece."

            if player == BLACK and self.is_black_piece(target_piece):
                return False, "Cannot capture your own piece."

        piece_type = piece.upper()

        if piece_type == "P":
            return self.validate_pawn(start, end, piece)

        if piece_type == "R":
            return self.validate_rook(start, end)

        if piece_type == "N":
            return self.validate_knight(start, end)

        if piece_type == "K":
            return self.validate_king(start, end)

        return False, "Unknown piece type."

    # Pawn Movement Validation

    def validate_pawn(self, start, end, piece):

        start_row, start_col = start
        end_row, end_col = end

        direction = -1 if piece.isupper() else 1

        # Standard  Pawn Forward Move
        if start_col == end_col:

            if end_row == start_row + direction:
                if self.board[end_row][end_col] == ".":
                    return True, ""

        # Diagonal Pawn Capture
        if abs(start_col - end_col) == 1:

            if end_row == start_row + direction:

                target_piece = self.board[end_row][end_col]

                if target_piece != ".":
                    if self.is_enemy_piece(piece, target_piece):
                        return True, ""

        return False, "Invalid pawn movement."

    # Rook Movement Validation

    def validate_rook(self, start, end):

        start_row, start_col = start
        end_row, end_col = end

        if start_row != end_row and start_col != end_col:
            return False, "Rook must move in a straight line."

        # Horizontal Rook Movement
        if start_row == end_row:

            step = 1 if end_col > start_col else -1

            for col in range(start_col + step, end_col, step):

                if self.board[start_row][col] != ".":
                    return False, "Path is blocked."

        # Vertical Rook Movement
        else:

            step = 1 if end_row > start_row else -1

            for row in range(start_row + step, end_row, step):

                if self.board[row][start_col] != ".":
                    return False, "Path is blocked."

        return True, ""

    # Knight Movement Validation

    def validate_knight(self, start, end):

        start_row, start_col = start
        end_row, end_col = end

        row_difference = abs(start_row - end_row)
        column_difference = abs(start_col - end_col)

        valid_move = (
            (row_difference == 2 and column_difference == 1) or
            (row_difference == 1 and column_difference == 2)
        )

        if valid_move:
            return True, ""

        return False, "Invalid knight movement."

    # King Movement Validation

    def validate_king(self, start, end):

        start_row, start_col = start
        end_row, end_col = end

        row_difference = abs(start_row - end_row)
        column_difference = abs(start_col - end_col)

        if row_difference <= 1 and column_difference <= 1:
            return True, ""

        return False, "Invalid king movement."

    # General Movement Execution

    def move_piece(self, start, end):

        start_row, start_col = start
        end_row, end_col = end

        piece = self.board[start_row][start_col]

        self.board[end_row][end_col] = piece
        self.board[start_row][start_col] = "."

        # Pawn Promotion Part:
        if piece == "P" and end_row == 0:
            self.board[end_row][end_col] = "K"
            print("White pawn promoted to King.")

        elif piece == "p" and end_row == BOARD_SIZE - 1:
            self.board[end_row][end_col] = "k"
            print("Black pawn promoted to King.")

    # Function to determine Checks

    def find_king(self, player):

        target = "K" if player == WHITE else "k"

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):

                if self.board[row][col] == target:
                    return row, col

        return None

    def is_in_check(self, player):

        king_position = self.find_king(player)

        if king_position is None:
            return True

        opponent = BLACK if player == WHITE else WHITE

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):

                piece = self.board[row][col]

                if piece == ".":
                    continue

                if opponent == WHITE and piece.isupper():

                    valid, _ = self.is_valid_move(
                        (row, col),
                        king_position,
                        WHITE
                    )

                    if valid:
                        return True

                elif opponent == BLACK and piece.islower():

                    valid, _ = self.is_valid_move(
                        (row, col),
                        king_position,
                        BLACK
                    )

                    if valid:
                        return True

        return False

    # Legal Moves Generation

    def get_all_moves(self, player):

        legal_moves = []

        for start_row in range(BOARD_SIZE):
            for start_col in range(BOARD_SIZE):

                piece = self.board[start_row][start_col]

                if piece == ".":
                    continue

                if player == WHITE and not piece.isupper():
                    continue

                if player == BLACK and not piece.islower():
                    continue

                for end_row in range(BOARD_SIZE):
                    for end_col in range(BOARD_SIZE):

                        valid, _ = self.is_valid_move(
                            (start_row, start_col),
                            (end_row, end_col),
                            player
                        )

                        if valid:

                            original_board = copy.deepcopy(self.board)

                            self.move_piece(
                                (start_row, start_col),
                                (end_row, end_col)
                            )

                            if not self.is_in_check(player):

                                legal_moves.append(
                                    (
                                        (start_row, start_col),
                                        (end_row, end_col)
                                    )
                                )

                            self.board = original_board

        return legal_moves

    # State Checking

    def check_game_state(self):

        opponent = BLACK if self.turn == WHITE else WHITE

        legal_moves = self.get_all_moves(opponent)

        if self.is_in_check(opponent):

            print("Check.")

            if len(legal_moves) == 0:

                self.print_board()

                if opponent == WHITE:
                    print("Checkmate. Black wins.")
                else:
                    print("Checkmate. White wins.")

                self.game_over = True

        else:

            if len(legal_moves) == 0:

                self.print_board()
                print("Stalemate.")

                self.game_over = True

    # Player's Turn Print Statements

    def player_turn(self):

        while True:

            print("White's turn.")

            start_input = input("Enter piece coordinate (e.g., A,1): ")
            start = self.parse_coordinate(start_input)

            if start is None:
                print("Invalid starting coordinate.")
                continue

            end_input = input("Enter destination coordinate: ")
            end = self.parse_coordinate(end_input)

            if end is None:
                print("Invalid destination coordinate.")
                continue

            valid, message = self.is_valid_move(start, end, WHITE)

            if not valid:
                print(f"Invalid move: {message}")
                continue

            original_board = copy.deepcopy(self.board)

            self.move_piece(start, end)

            if self.is_in_check(WHITE):

                self.board = original_board
                print("Move would place king in check.")
                continue

            break

    # AI's Turn

    def ai_turn(self):

        print("Black AI is making a move.")

        legal_moves = self.get_all_moves(BLACK)

        if len(legal_moves) == 0:
            return

        move = random.choice(legal_moves)

        start, end = move

        start_row, start_col = start
        end_row, end_col = end

        piece = self.board[start_row][start_col]

        piece_name = BLACK_PIECES.get(piece, piece.upper())

        start_square = (
            f"{chr(start_col + ord('A'))},{BOARD_SIZE - start_row}"
        )

        end_square = (
            f"{chr(end_col + ord('A'))},{BOARD_SIZE - end_row}"
        )

        self.move_piece(start, end)

        print(
            f"{piece_name} moved from "
            f"{start_square} to {end_square}."
        )

    # Main Game Loop Function

    def play(self):

        print("\nWelcome to 4x4 Adversarial Chess!")
        print("Player controls White pieces.")
        print("AI controls Black pieces.\n")

        while not self.game_over:

            self.print_board()

            if self.turn == WHITE:
                self.player_turn()
            else:
                self.ai_turn()

            self.check_game_state()

            self.turn = BLACK if self.turn == WHITE else WHITE

        play_again = input("Play again? (y/n): ")

        if play_again.lower() == "y":

            self.reset_game()
            self.play()

        else:
            print("Thanks for playing.")

# Game Start

if __name__ == "__main__":

    game = ChessGame()
    game.play()
