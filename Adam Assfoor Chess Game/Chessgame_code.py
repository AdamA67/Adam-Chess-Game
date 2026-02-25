import pygame
import time
import copy
import random

start = time.time()

pygame.init()

width_display = 800
height_display = 800
screen = pygame.display.set_mode((width_display, height_display))
pygame.display.set_caption("AdamChessNEA")
clock = pygame.time.Clock()

white = (255, 255, 255)
brown = (196, 164, 132)
blue = (0, 68, 116)
red = (102, 0, 0)
green = (118, 150, 86)
dark_bg = (30, 30, 46)
accent_color = (137, 180, 250)
accent_hover = (180, 210, 255)
button_bg = (49, 50, 68)
button_hover_bg = (69, 71, 90)
text_white = (205, 214, 244)
text_dim = (147, 153, 178)
gold = (249, 226, 175)

square_size = width_display // 8


game_mode = None  # None, "choosing_color", "pvp", or "ai"
ai_color = "Black"  # Which color the AI plays (chosen by player)
player_color = "White"  # Which color the player plays
board_flipped = False  # True when player is Black (so black pieces are at bottom)
AI_DEPTH = 3  # Search depth for alpha-beta



PAWN_TABLE = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5,  5, 10, 25, 25, 10,  5,  5],
    [0,  0,  0, 20, 20,  0,  0,  0],
    [5, -5,-10,  0,  0,-10, -5,  5],
    [5, 10, 10,-20,-20, 10, 10,  5],
    [0,  0,  0,  0,  0,  0,  0,  0]
]

KNIGHT_TABLE = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50]
]

BISHOP_TABLE = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10, 10,  5, 10, 10,  5, 10,-10],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20]
]

ROOK_TABLE = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [0,  0,  0,  5,  5,  0,  0,  0]
]

QUEEN_TABLE = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,  0,  5,  5,  5,  5,  0, -5],
    [0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20]
]

KING_TABLE_MIDDLEGAME = [
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-20,-30,-30,-40,-40,-30,-30,-20],
    [-10,-20,-20,-20,-20,-20,-20,-10],
    [20, 20,  0,  0,  0,  0, 20, 20],
    [20, 30, 10,  0,  0, 10, 30, 20]
]


def get_piece_square_value(piece, row, col):
    """Get positional bonus for a piece at a given position."""
    if piece.color == "White":
        r = row
    else:
        r = 7 - row  # Flip table for black

    table = None
    if isinstance(piece, Pawn):
        table = PAWN_TABLE
    elif isinstance(piece, Knight):
        table = KNIGHT_TABLE
    elif isinstance(piece, Bishop):
        table = BISHOP_TABLE
    elif isinstance(piece, Rook):
        table = ROOK_TABLE
    elif isinstance(piece, Queen):
        table = QUEEN_TABLE
    elif isinstance(piece, King):
        table = KING_TABLE_MIDDLEGAME

    if table is not None:
        return table[r][col]
    return 0

class Chessboard:
    def __init__(self):
        self.board = [[0]*8 for _ in range(8)]
        self.know_selected_piece = None
        self.current_color = "brown"

    def draw_board(self):
        for row in range(8):
            for col in range(8):
                # Flip display coordinates if board is flipped
                display_row = 7 - row if board_flipped else row
                display_col = 7 - col if board_flipped else col

                color = white
                if (row + col) % 2 == 0:
                    color = white
                else:
                    if self.current_color == "brown":
                        color = brown
                    elif self.current_color == "blue":
                        color = blue
                    elif self.current_color == "red":
                        color = red
                    elif self.current_color == "green":
                        color = green
                pygame.draw.rect(screen, color, (display_col * square_size, display_row * square_size, square_size, square_size))

                if self.board[row][col] != 0:
                    if isinstance(self.board[row][col], Piece):
                        self.board[row][col].draw_piece(display_col * 100, display_row * 100)

        valid_moves = []
        if self.know_selected_piece is not None:
            valid_moves = self.know_selected_piece.calculate_valid_moves(x_cor, y_cor, self)
            for i in valid_moves:
                x, y = i
                # Flip the valid move dots too
                dx = (7 - x if board_flipped else x)
                dy = (7 - y if board_flipped else y)
                pygame.draw.circle(screen, (69, 69, 69), ((dx + 0.5) * square_size, (dy + 0.5) * square_size), 10, 0)

        if self.know_selected_piece is not None:
            # Flip the selection highlight
            sel_x = 7 - x_cor if board_flipped else x_cor
            sel_y = 7 - y_cor if board_flipped else y_cor
            pygame.draw.rect(screen, (255, 0, 0), (sel_x * square_size, sel_y * square_size, square_size, square_size), 3)

    def notation(self, x, y, piece):
        col = None
        if x.lower() == 'a':
            col = 0
        elif x.lower() == 'b':
            col = 1
        elif x.lower() == 'c':
            col = 2
        elif x.lower() == 'd':
            col = 3
        elif x.lower() == 'e':
            col = 4
        elif x.lower() == 'f':
            col = 5
        elif x.lower() == 'g':
            col = 6
        elif x.lower() == 'h':
            col = 7
        row = 8 - y
        self.board[row][col] = piece

    def deep_copy_board(self):
        """Create a lightweight copy of the board state for AI search"""
        new_board = [[0]*8 for _ in range(8)]
        for r in range(8):
            for c in range(8):
                if self.board[r][c] != 0:
                    piece = self.board[r][c]
                    # Create a new piece of the same type
                    new_piece = piece.__class__.__new__(piece.__class__)
                    new_piece.color = piece.color
                    new_piece.has_moved = piece.has_moved
                    new_piece.value = piece.value
                    # We don't copy the image - AI doesn't need it
                    new_board[r][c] = new_piece
        return new_board


chessboard = Chessboard()
theme = "Neo"


def change_color(color):
    if color == "Black":
        return "White"
    elif color == "White":
        return "Black"



class Piece:
    def __init__(self, color):
        self.color = color
        self.has_moved = False

    def draw_piece(self, x, y):
        if hasattr(self, 'image'):
            screen.blit(self.image, (x, y))


class Queen(Piece):
    def __init__(self, color, load_image=True):
        super().__init__(color)
        self.value = 9
        if load_image:
            if color == "White":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/WhiteQueen.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.white_queen.png"), (100, 100))
            elif color == "Black":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/BlackQueen.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.black_queen.png"), (100, 100))

    def calculate_valid_moves(self, x_cor, y_cor, board_ref=None):
        board = board_ref if board_ref is not None else chessboard
        brd = board.board if isinstance(board, Chessboard) else board
        self.valid_moves = []
        blocked_directions = []
        for i in range(8):
            for x in range(3):
                for y in range(3):
                    direction = (x - 1, y - 1)
                    cors = (x_cor + (x - 1) * i, y_cor + (y - 1) * i)
                    if 0 <= cors[0] <= 7 and 0 <= cors[1] <= 7 and direction not in blocked_directions:
                        target = brd[cors[1]][cors[0]]
                        if target == 0:
                            self.valid_moves.append(cors)
                        elif target.color != self.color:
                            self.valid_moves.append(cors)
                            blocked_directions.append(direction)
                        elif target is not self:
                            blocked_directions.append(direction)
        return self.valid_moves


class Rook(Piece):
    def __init__(self, color, load_image=True):
        super().__init__(color)
        self.value = 5
        if load_image:
            if color == "White":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/WhiteRookFinalPng.webp"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load(".//lichess.white_rook.png"), (100, 100))
            elif color == "Black":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/BlackRook.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.black_rook.png"), (100, 100))

    def calculate_valid_moves(self, x_cor, y_cor, board_ref=None):
        board = board_ref if board_ref is not None else chessboard
        brd = board.board if isinstance(board, Chessboard) else board
        self.valid_moves = []
        blocked_directions = []
        for i in range(8):
            for x in range(3):
                for y in range(3):
                    direction = (x - 1, y - 1)
                    if direction not in blocked_directions and abs(direction[0]) != abs(direction[1]):
                        cor = (x_cor + (x - 1) * i, y_cor + (y - 1) * i)
                        if 0 <= cor[0] <= 7 and 0 <= cor[1] <= 7:
                            target = brd[cor[1]][cor[0]]
                            if target == 0:
                                self.valid_moves.append(cor)
                            elif target.color != self.color:
                                self.valid_moves.append(cor)
                                blocked_directions.append(direction)
                            elif target is not self:
                                blocked_directions.append(direction)
        return self.valid_moves


class Pawn(Piece):
    def __init__(self, color, load_image=True):
        super().__init__(color)
        self.valid_moves_printed = False
        self.value = 1
        if load_image:
            if color == "White":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/WhitePawn.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.white_pawn.png"), (100, 100))
            elif color == "Black":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/BlackPawn.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.black_pawn.png"), (100, 100))

    def calculate_valid_moves(self, x_cor, y_cor, board_ref=None):
        board = board_ref if board_ref is not None else chessboard
        brd = board.board if isinstance(board, Chessboard) else board
        self.valid_moves = []

        if self.color == "White":
            if 0 <= y_cor - 1 <= 7 and brd[y_cor - 1][x_cor] == 0:
                self.valid_moves.append((x_cor, y_cor - 1))
            if y_cor == 6 and brd[y_cor - 1][x_cor] == 0 and brd[y_cor - 2][x_cor] == 0:
                self.valid_moves.append((x_cor, y_cor - 2))
            if 0 <= x_cor - 1 <= 7 and 0 <= y_cor - 1 <= 7 and brd[y_cor - 1][x_cor - 1] != 0 \
                    and brd[y_cor - 1][x_cor - 1].color != self.color:
                self.valid_moves.append((x_cor - 1, y_cor - 1))
            if 0 <= x_cor + 1 <= 7 and 0 <= y_cor - 1 <= 7 and brd[y_cor - 1][x_cor + 1] != 0 \
                    and brd[y_cor - 1][x_cor + 1].color != self.color:
                self.valid_moves.append((x_cor + 1, y_cor - 1))

        elif self.color == "Black":
            if 0 <= y_cor + 1 <= 7 and brd[y_cor + 1][x_cor] == 0:
                self.valid_moves.append((x_cor, y_cor + 1))
            if y_cor == 1 and brd[y_cor + 1][x_cor] == 0 and brd[y_cor + 2][x_cor] == 0:
                self.valid_moves.append((x_cor, y_cor + 2))
            if 0 <= x_cor - 1 <= 7 and 0 <= y_cor + 1 <= 7 and brd[y_cor + 1][x_cor - 1] != 0 \
                    and brd[y_cor + 1][x_cor - 1].color != self.color:
                self.valid_moves.append((x_cor - 1, y_cor + 1))
            if 0 <= x_cor + 1 <= 7 and 0 <= y_cor + 1 <= 7 and brd[y_cor + 1][x_cor + 1] != 0 \
                    and brd[y_cor + 1][x_cor + 1].color != self.color:
                self.valid_moves.append((x_cor + 1, y_cor + 1))

        return self.valid_moves


class King(Piece):
    def __init__(self, color, load_image=True):
        super().__init__(color)
        self.color = color
        self.value = 999999999999999
        if load_image:
            if color == "White":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/WhiteKing.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.white_king.png"), (100, 100))
            elif color == "Black":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/BlackKing.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.black_king.png"), (100, 100))

    def calculate_valid_moves(self, x_cor, y_cor, board_ref=None):
        board = board_ref if board_ref is not None else chessboard
        brd = board.board if isinstance(board, Chessboard) else board
        self.valid_moves = []
        for x in range(3):
            for y in range(3):
                cor = (x_cor + (x - 1), y_cor + (y - 1))
                if 0 <= cor[0] <= 7 and 0 <= cor[1] <= 7:
                    target = brd[cor[1]][cor[0]]
                    if target == 0:
                        self.valid_moves.append(cor)
                    elif target.color != self.color:
                        self.valid_moves.append(cor)
        return self.valid_moves


class Bishop(Piece):
    def __init__(self, color, load_image=True):
        super().__init__(color)
        self.value = 3
        if load_image:
            if color == "White":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/WhiteBishop.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.white_bishop.png"), (100, 100))
            elif color == "Black":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/BlackBishop.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.black_bishop.png"), (100, 100))

    def calculate_valid_moves(self, x_cor, y_cor, board_ref=None):
        board = board_ref if board_ref is not None else chessboard
        brd = board.board if isinstance(board, Chessboard) else board
        self.valid_moves = []
        blocked_directions = []
        for i in range(8):
            if 0 <= x_cor + i <= 7 and 0 <= y_cor + i <= 7 and "SE" not in blocked_directions:
                target = brd[y_cor + i][x_cor + i]
                if target == 0:
                    self.valid_moves.append((x_cor + i, y_cor + i))
                elif target.color != self.color:
                    self.valid_moves.append((x_cor + i, y_cor + i))
                    blocked_directions.append("SE")
                elif target is not self:
                    blocked_directions.append("SE")

            if 0 <= x_cor - i <= 7 and 0 <= y_cor - i <= 7 and "NW" not in blocked_directions:
                target = brd[y_cor - i][x_cor - i]
                if target == 0:
                    self.valid_moves.append((x_cor - i, y_cor - i))
                elif target.color != self.color:
                    self.valid_moves.append((x_cor - i, y_cor - i))
                    blocked_directions.append("NW")
                elif target is not self:
                    blocked_directions.append("NW")

            if 0 <= x_cor + i <= 7 and 0 <= y_cor - i <= 7 and "NE" not in blocked_directions:
                target = brd[y_cor - i][x_cor + i]
                if target == 0:
                    self.valid_moves.append((x_cor + i, y_cor - i))
                elif target.color != self.color:
                    self.valid_moves.append((x_cor + i, y_cor - i))
                    blocked_directions.append("NE")
                elif target is not self:
                    blocked_directions.append("NE")

            if 0 <= x_cor - i <= 7 and 0 <= y_cor + i <= 7 and "SW" not in blocked_directions:
                target = brd[y_cor + i][x_cor - i]
                if target == 0:
                    self.valid_moves.append((x_cor - i, y_cor + i))
                elif target.color != self.color:
                    self.valid_moves.append((x_cor - i, y_cor + i))
                    blocked_directions.append("SW")
                elif target is not self:
                    blocked_directions.append("SW")

        return self.valid_moves


class Knight(Piece):
    def __init__(self, color, load_image=True):
        super().__init__(color)
        self.value = 3
        if load_image:
            if color == "White":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/WhiteKnight.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.white_knight.png"), (100, 100))
            elif color == "Black":
                if theme == "Neo":
                    self.image = pygame.transform.scale(pygame.image.load("Pieceimage/BlackKnight.png"), (100, 100))
                elif theme == "Lichess":
                    self.image = pygame.transform.scale(pygame.image.load("lichess.black_knight.png"), (100, 100))

    def calculate_valid_moves(self, x_cor, y_cor, board_ref=None):
        board = board_ref if board_ref is not None else chessboard
        brd = board.board if isinstance(board, Chessboard) else board
        self.valid_moves = []
        potential_moves = [
            (x_cor + 2, y_cor + 1), (x_cor + 1, y_cor + 2),
            (x_cor - 1, y_cor + 2), (x_cor - 2, y_cor + 1),
            (x_cor - 2, y_cor - 1), (x_cor - 1, y_cor - 2),
            (x_cor + 1, y_cor - 2), (x_cor + 2, y_cor - 1),
        ]
        for i in potential_moves:
            x, y = i
            if 0 <= x <= 7 and 0 <= y <= 7:
                target = brd[y][x]
                if target == 0 or target.color != self.color:
                    self.valid_moves.append(i)
        return self.valid_moves



def setup_pieces():
    """Place all pieces on the board in their starting positions"""
    chessboard.board = [[0]*8 for _ in range(8)]

    letter_list = ["A", "B", "C", "D", "E", "F", "G", "H"]
    for i in range(8):
        chessboard.notation(letter_list[i], 7, Pawn("Black"))
    for j in range(8):
        chessboard.notation(letter_list[j], 2, Pawn("White"))

    chessboard.notation("D", 1, Queen("White"))
    chessboard.notation("D", 8, Queen("Black"))

    chessboard.notation("E", 8, King("Black"))
    chessboard.notation("E", 1, King("White"))

    chessboard.notation("A", 1, Rook("White"))
    chessboard.notation("H", 1, Rook("White"))
    chessboard.notation("A", 8, Rook("Black"))
    chessboard.notation("H", 8, Rook("Black"))

    chessboard.notation("C", 1, Bishop("White"))
    chessboard.notation("F", 1, Bishop("White"))
    chessboard.notation("C", 8, Bishop("Black"))
    chessboard.notation("F", 8, Bishop("Black"))

    chessboard.notation("B", 1, Knight("White"))
    chessboard.notation("G", 1, Knight("White"))
    chessboard.notation("B", 8, Knight("Black"))
    chessboard.notation("G", 8, Knight("Black"))


turn = 'White'
piece_clicked = None


def change_turns(t):
    if t == 'White':
        return 'Black'
    elif t == 'Black':
        return 'White'


def check_list(x_cor, y_cor, valid_moves):
    return (x_cor, y_cor) in valid_moves


def king_cor(color, brd=None):
    """Find the king's coordinates for the given color"""
    if brd is None:
        brd = chessboard.board
    for row in range(8):
        for col in range(8):
            if isinstance(brd[row][col], King) and brd[row][col].color == color:
                return col, row
    return None


def valid_moves_check(t, brd=None):
    """Get all valid moves for a given color"""
    if brd is None:
        brd = chessboard.board
    valid_move_list = []
    for row in range(8):
        for col in range(8):
            piece = brd[row][col]
            if piece != 0 and piece.color == t:
                valid_move_list.append(piece.calculate_valid_moves(col, row, brd))
    return valid_move_list


def is_in_check(color, brd=None):
    """Check if the given color's king is in check"""
    if brd is None:
        brd = chessboard.board
    kc = king_cor(color, brd)
    if kc is None:
        return False
    opposite = "Black" if color == "White" else "White"
    for row in range(8):
        for col in range(8):
            piece = brd[row][col]
            if piece != 0 and piece.color == opposite:
                moves = piece.calculate_valid_moves(col, row, brd)
                if kc in moves:
                    return True
    return False


def check_same_as_kingcor():
    """Check if current player's king is in check (uses global turn)"""
    return is_in_check(turn)


def check_move(x_c, y_c, prev_x, prev_y, t, piece_to_check):
    """Test if a move leaves the king safe"""
    piece_at_position = chessboard.board[y_c][x_c]
    chessboard.board[y_c][x_c] = piece_to_check
    chessboard.board[prev_y][prev_x] = 0

    in_check = is_in_check(t)

    chessboard.board[prev_y][prev_x] = piece_to_check
    chessboard.board[y_c][x_c] = piece_at_position

    return not in_check


def check_move_on_board(x_c, y_c, prev_x, prev_y, color, piece_to_check, brd):
    """Test if a move leaves the king safe on a given board array."""
    piece_at_position = brd[y_c][x_c]
    brd[y_c][x_c] = piece_to_check
    brd[prev_y][prev_x] = 0

    in_check = is_in_check(color, brd)

    brd[prev_y][prev_x] = piece_to_check
    brd[y_c][x_c] = piece_at_position

    return not in_check


def checkmate():
    """Check if the current player (global turn) is in checkmate."""
    if not is_in_check(turn):
        return False
    # Try every move for every piece of the current turn's color
    for row in range(8):
        for col in range(8):
            piece = chessboard.board[row][col]
            if piece != 0 and piece.color == turn:
                moves = piece.calculate_valid_moves(col, row, chessboard)
                for move in moves:
                    mx, my = move
                    if check_move(mx, my, col, row, turn, piece):
                        return False
    return True


pending_promotion = None  # None or (row, col) of pawn waiting to be promoted

def check_for_promotion():
    """Check if the player who just moved has a pawn on the back rank. Returns (row, col) or None."""
    if turn == "White":
        for i in range(8):
            if isinstance(chessboard.board[0][i], Pawn):
                return (0, i)
    elif turn == "Black":
        for j in range(8):
            if isinstance(chessboard.board[7][j], Pawn):
                return (7, j)
    return None


def draw_promotion_menu(color):
    """Draw a popup letting the player choose which piece to promote to"""
    overlay = pygame.Surface((width_display, height_display), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))

    box_w, box_h = 420, 180
    box_x = (width_display - box_w) // 2
    box_y = (height_display - box_h) // 2

    pygame.draw.rect(screen, dark_bg, (box_x, box_y, box_w, box_h), border_radius=14)
    pygame.draw.rect(screen, accent_color, (box_x, box_y, box_w, box_h), 2, border_radius=14)

    title_font = pygame.font.SysFont(None, 30, bold=True)
    title = title_font.render("Promote pawn to:", True, text_white)
    title_rect = title.get_rect(center=(width_display // 2, box_y + 25))
    screen.blit(title, title_rect)

    piece_types = ["Queen", "Rook", "Bishop", "Knight"]
    shortcuts = ["Q", "R", "B", "K"]
    rects = []
    mouse_pos = pygame.mouse.get_pos()
    btn_size = 80
    spacing = 15
    total_w = len(piece_types) * btn_size + (len(piece_types) - 1) * spacing
    start_x = (width_display - total_w) // 2

    for idx, name in enumerate(piece_types):
        bx = start_x + idx * (btn_size + spacing)
        by = box_y + 55
        rect = pygame.Rect(bx, by, btn_size, btn_size)
        hovered = rect.collidepoint(mouse_pos)

        pygame.draw.rect(screen, button_hover_bg if hovered else button_bg, rect, border_radius=10)
        pygame.draw.rect(screen, accent_color if hovered else text_dim, rect, 2, border_radius=10)

        icon_font = pygame.font.SysFont(None, 36, bold=True)
        icon_color = (240, 240, 240) if color == "White" else (80, 80, 80)
        icon = icon_font.render(shortcuts[idx], True, icon_color)
        icon_rect = icon.get_rect(center=(rect.centerx, rect.centery - 10))
        screen.blit(icon, icon_rect)

        label_font = pygame.font.SysFont(None, 16, bold=True)
        label = label_font.render(name, True, accent_hover if hovered else text_white)
        label_rect = label.get_rect(center=(rect.centerx, rect.centery + 18))
        screen.blit(label, label_rect)

        shortcut_font = pygame.font.SysFont(None, 14)
        shortcut_label = shortcut_font.render(f"[{shortcuts[idx]}]", True, text_dim)
        shortcut_rect = shortcut_label.get_rect(center=(rect.centerx, rect.centery + 33))
        screen.blit(shortcut_label, shortcut_rect)

        rects.append((rect, name))

    hint_font = pygame.font.SysFont(None, 16)
    hint = hint_font.render("Click or press Q / R / B / K", True, text_dim)
    hint_rect = hint.get_rect(center=(width_display // 2, box_y + box_h - 15))
    screen.blit(hint, hint_rect)

    pygame.display.update()
    return rects


def do_promotion(row, col, piece_name, color):
    """Place the chosen promoted piece on the board"""
    if piece_name == "Queen":
        chessboard.board[row][col] = Queen(color)
    elif piece_name == "Rook":
        chessboard.board[row][col] = Rook(color)
    elif piece_name == "Bishop":
        chessboard.board[row][col] = Bishop(color)
    elif piece_name == "Knight":
        chessboard.board[row][col] = Knight(color)


def promotion_on_board(brd, color):
    """Auto-promote pawns on a board array (used by AI - always promotes to queen)"""
    if color == "White":
        for i in range(8):
            if isinstance(brd[0][i], Pawn):
                new_q = Queen.__new__(Queen)
                new_q.color = "White"
                new_q.has_moved = True
                new_q.value = 9
                brd[0][i] = new_q
    elif color == "Black":
        for j in range(8):
            if isinstance(brd[7][j], Pawn):
                new_q = Queen.__new__(Queen)
                new_q.color = "Black"
                new_q.has_moved = True
                new_q.value = 9
                brd[7][j] = new_q



def evaluate_board(brd):
    """
    Evaluate the board from White's perspective.
    Positive = White is winning, Negative = Black is winning.
    Uses material values + piece-square tables for positional play.
    """
    score = 0
    for row in range(8):
        for col in range(8):
            piece = brd[row][col]
            if piece != 0:

                material = piece.value * 100
                # Positional bonus
                positional = get_piece_square_value(piece, row, col)
                if piece.color == "White":
                    score += material + positional
                else:
                    score -= material + positional
    return score


def get_all_legal_moves(brd, color):
    """
    Get all legal moves for a color on a given board.
    Returns list of (piece, from_col, from_row, to_col, to_row).
    """
    moves = []
    for row in range(8):
        for col in range(8):
            piece = brd[row][col]
            if piece != 0 and piece.color == color:
                valid = piece.calculate_valid_moves(col, row, brd)
                for (mx, my) in valid:
                    # Check legality (doesn't leave own king in check)
                    if check_move_on_board(mx, my, col, row, color, piece, brd):
                        moves.append((piece, col, row, mx, my))
    return moves


def copy_board(brd):
    """Create a quick copy of the board array for AI search"""
    new_brd = [[0]*8 for _ in range(8)]
    for r in range(8):
        for c in range(8):
            if brd[r][c] != 0:
                p = brd[r][c]
                np = p.__class__.__new__(p.__class__)
                np.color = p.color
                np.has_moved = p.has_moved
                np.value = p.value
                new_brd[r][c] = np
    return new_brd


def make_move_on_board(brd, from_col, from_row, to_col, to_row):
    """Apply a move on a board array and return the new board"""
    new_brd = copy_board(brd)
    piece = new_brd[from_row][from_col]
    new_brd[to_row][to_col] = piece
    new_brd[from_row][from_col] = 0
    promotion_on_board(new_brd, piece.color)
    return new_brd


def order_moves(moves, brd):
    """
    Order moves to improve alpha-beta pruning efficiency
    Captures and promotions are searched first
    """
    scored = []
    for move in moves:
        piece, fc, fr, tc, tr = move
        score = 0
        target = brd[tr][tc]
        # Captures: prioritize capturing high-value pieces with low-value pieces (MVV-LVA)
        if target != 0:
            score += 10 * target.value - piece.value
        # Pawn promotions
        if isinstance(piece, Pawn):
            if (piece.color == "White" and tr == 0) or (piece.color == "Black" and tr == 7):
                score += 900
        scored.append((score, move))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [m for (s, m) in scored]


def alpha_beta(brd, depth, alpha, beta, maximizing_player):
    """
    Alpha-Beta pruning search algorithm
    maximizing_player = True means it's White's perspective to maximize
    """
    color = "White" if maximizing_player else "Black"
    legal_moves = get_all_legal_moves(brd, color)

    # Terminal conditions
    if depth == 0 or len(legal_moves) == 0:
        if len(legal_moves) == 0:
            # Check if it's checkmate or stalemate
            if is_in_check(color, brd):
                # Checkmate: very bad for the current player
                return (-999999 if maximizing_player else 999999), None
            else:
                # Stalemate
                return 0, None
        return evaluate_board(brd), None

    # Order moves for better pruning
    legal_moves = order_moves(legal_moves, brd)

    best_move = None

    if maximizing_player:
        max_eval = float('-inf')
        for move in legal_moves:
            _, fc, fr, tc, tr = move
            new_brd = make_move_on_board(brd, fc, fr, tc, tr)
            eval_score, _ = alpha_beta(new_brd, depth - 1, alpha, beta, False)
            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff
        return max_eval, best_move
    else:
        min_eval = float('inf')
        for move in legal_moves:
            _, fc, fr, tc, tr = move
            new_brd = make_move_on_board(brd, fc, fr, tc, tr)
            eval_score, _ = alpha_beta(new_brd, depth - 1, alpha, beta, True)
            if eval_score < min_eval:
                min_eval = eval_score
                best_move = move
            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff
        return min_eval, best_move


def ai_make_move():
    """Have the AI calculate and execute its best move."""
    global turn, piece_clicked

 
    is_maximizing = (ai_color == "White")


    thinking_font = pygame.font.SysFont(None, 36, bold=True)
    thinking_text = thinking_font.render("AI is thinking...", True, (255, 255, 100))
    screen.blit(thinking_text, (280, 380))
    pygame.display.update()

    brd = chessboard.board
    eval_score, best_move = alpha_beta(brd, AI_DEPTH, float('-inf'), float('inf'), is_maximizing)

    if best_move is not None:
        piece, fc, fr, tc, tr = best_move
        actual_piece = chessboard.board[fr][fc]
        actual_piece.has_moved = True
        chessboard.board[tr][tc] = actual_piece
        chessboard.board[fr][fc] = 0

        if isinstance(actual_piece, Pawn):
            if (actual_piece.color == "White" and tr == 0):
                chessboard.board[tr][tc] = Queen("White")
            elif (actual_piece.color == "Black" and tr == 7):
                chessboard.board[tr][tc] = Queen("Black")

        turn = change_turns(turn)

    piece_clicked = None
    chessboard.know_selected_piece = None


in_checkmate = False
font2 = pygame.font.SysFont(None, 20, bold=True)
font = pygame.font.SysFont(None, 50, bold=True)


def display_text(scr, text, f, color, word_x, word_y):
    img = f.render(text, True, color)
    scr.blit(img, (word_x, word_y))


def game_reset():
    global x_cor, y_cor, in_checkmate, turn, piece_clicked, theme, game_mode, ai_color, player_color, board_flipped, pending_promotion
    x_cor = 0
    y_cor = 0
    in_checkmate = False
    turn = 'White'
    piece_clicked = None
    theme = "Neo"
    game_mode = None
    ai_color = "Black"
    player_color = "White"
    board_flipped = False
    pending_promotion = None

def draw_start_menu(mouse_pos):
    """Draw a modern start menu with game mode selection."""
    screen.fill(dark_bg)

    # Title
    title_font = pygame.font.SysFont(None, 80, bold=True)
    title_surface = title_font.render("CHESS", True, accent_color)
    title_rect = title_surface.get_rect(center=(400, 180))
    screen.blit(title_surface, title_rect)

    # Subtitle
    sub_font = pygame.font.SysFont(None, 30)
    sub_surface = sub_font.render("AdamChessNEA", True, text_dim)
    sub_rect = sub_surface.get_rect(center=(400, 240))
    screen.blit(sub_surface, sub_rect)

    # Decorative line
    pygame.draw.line(screen, accent_color, (250, 270), (550, 270), 2)

    # --- Button: Play vs Friend ---
    pvp_rect = pygame.Rect(175, 320, 450, 80)
    pvp_hovered = pvp_rect.collidepoint(mouse_pos)
    pvp_bg = button_hover_bg if pvp_hovered else button_bg
    pygame.draw.rect(screen, pvp_bg, pvp_rect, border_radius=12)
    pygame.draw.rect(screen, accent_color if pvp_hovered else text_dim, pvp_rect, 2, border_radius=12)

    btn_font = pygame.font.SysFont(None, 40, bold=True)
    pvp_text = btn_font.render("Play vs Friend", True, accent_hover if pvp_hovered else text_white)
    pvp_text_rect = pvp_text.get_rect(center=pvp_rect.center)
    screen.blit(pvp_text, pvp_text_rect)

    # Icon hint
    hint_font = pygame.font.SysFont(None, 20)
    pvp_hint = hint_font.render("Two players, same screen", True, text_dim)
    pvp_hint_rect = pvp_hint.get_rect(center=(pvp_rect.centerx, pvp_rect.bottom + 20))
    screen.blit(pvp_hint, pvp_hint_rect)

    # --- Button: Play vs AI ---
    ai_rect = pygame.Rect(175, 470, 450, 80)
    ai_hovered = ai_rect.collidepoint(mouse_pos)
    ai_bg = button_hover_bg if ai_hovered else button_bg
    pygame.draw.rect(screen, ai_bg, ai_rect, border_radius=12)
    pygame.draw.rect(screen, gold if ai_hovered else text_dim, ai_rect, 2, border_radius=12)

    ai_text = btn_font.render("Play vs AI", True, gold if ai_hovered else text_white)
    ai_text_rect = ai_text.get_rect(center=ai_rect.center)
    screen.blit(ai_text, ai_text_rect)

    ai_hint = hint_font.render(f"Alpha-Beta Pruning  |  Depth {AI_DEPTH}", True, text_dim)
    ai_hint_rect = ai_hint.get_rect(center=(ai_rect.centerx, ai_rect.bottom + 20))
    screen.blit(ai_hint, ai_hint_rect)

    # Footer
    footer_font = pygame.font.SysFont(None, 18)
    footer = footer_font.render("Press T during game to change board theme  |  ESC to return to menu", True, text_dim)
    footer_rect = footer.get_rect(center=(400, 720))
    screen.blit(footer, footer_rect)

    version_text = footer_font.render("v3 - Color Select", True, text_dim)
    screen.blit(version_text, (10, 780))

    pygame.display.update()
    return pvp_rect, ai_rect


def draw_color_select_menu(mouse_pos):
    """Draw a screen where the player picks White or Black when playing vs AI."""
    screen.fill(dark_bg)

    # Title
    title_font = pygame.font.SysFont(None, 64, bold=True)
    title_surface = title_font.render("Choose Your Color", True, accent_color)
    title_rect = title_surface.get_rect(center=(400, 150))
    screen.blit(title_surface, title_rect)

    # Subtitle
    sub_font = pygame.font.SysFont(None, 24)
    sub_surface = sub_font.render("The AI will play the other side", True, text_dim)
    sub_rect = sub_surface.get_rect(center=(400, 200))
    screen.blit(sub_surface, sub_rect)

    # Decorative line
    pygame.draw.line(screen, accent_color, (250, 230), (550, 230), 2)

    btn_font = pygame.font.SysFont(None, 40, bold=True)
    hint_font = pygame.font.SysFont(None, 20)


    white_rect = pygame.Rect(100, 320, 260, 200)
    white_hovered = white_rect.collidepoint(mouse_pos)
    w_bg = button_hover_bg if white_hovered else button_bg
    pygame.draw.rect(screen, w_bg, white_rect, border_radius=14)
    pygame.draw.rect(screen, (255, 255, 255) if white_hovered else text_dim, white_rect, 2, border_radius=14)

    # White piece circle
    pygame.draw.circle(screen, (240, 240, 240), (white_rect.centerx, white_rect.y + 70), 40)
    pygame.draw.circle(screen, text_dim, (white_rect.centerx, white_rect.y + 70), 40, 2)

    w_label = btn_font.render("White", True, (255, 255, 255) if white_hovered else text_white)
    w_label_rect = w_label.get_rect(center=(white_rect.centerx, white_rect.y + 135))
    screen.blit(w_label, w_label_rect)

    w_hint = hint_font.render("You move first", True, text_dim)
    w_hint_rect = w_hint.get_rect(center=(white_rect.centerx, white_rect.y + 170))
    screen.blit(w_hint, w_hint_rect)

    # --- Button: Play as Black ---
    black_rect = pygame.Rect(440, 320, 260, 200)
    black_hovered = black_rect.collidepoint(mouse_pos)
    b_bg = button_hover_bg if black_hovered else button_bg
    pygame.draw.rect(screen, b_bg, black_rect, border_radius=14)
    pygame.draw.rect(screen, gold if black_hovered else text_dim, black_rect, 2, border_radius=14)

    # Black piece circle
    pygame.draw.circle(screen, (50, 50, 50), (black_rect.centerx, black_rect.y + 70), 40)
    pygame.draw.circle(screen, text_dim, (black_rect.centerx, black_rect.y + 70), 40, 2)

    b_label = btn_font.render("Black", True, gold if black_hovered else text_white)
    b_label_rect = b_label.get_rect(center=(black_rect.centerx, black_rect.y + 135))
    screen.blit(b_label, b_label_rect)

    b_hint = hint_font.render("AI moves first", True, text_dim)
    b_hint_rect = b_hint.get_rect(center=(black_rect.centerx, black_rect.y + 170))
    screen.blit(b_hint, b_hint_rect)

    # Back button
    back_font = pygame.font.SysFont(None, 24)
    back_rect = pygame.Rect(300, 600, 200, 50)
    back_hovered = back_rect.collidepoint(mouse_pos)
    pygame.draw.rect(screen, button_hover_bg if back_hovered else button_bg, back_rect, border_radius=10)
    pygame.draw.rect(screen, text_dim, back_rect, 1, border_radius=10)
    back_text = back_font.render("Back to Menu", True, text_dim)
    back_text_rect = back_text.get_rect(center=back_rect.center)
    screen.blit(back_text, back_text_rect)

    pygame.display.update()
    return white_rect, black_rect, back_rect



run = True
x_cor = 0
y_cor = 0

while run:

    if game_mode is None:
        mouse_pos = pygame.mouse.get_pos()
        pvp_rect, ai_rect = draw_start_menu(mouse_pos)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                click_pos = event.pos
                if pvp_rect.collidepoint(click_pos):
                    game_mode = "pvp"
                    setup_pieces()
                    print("Selected: PvP mode")
                elif ai_rect.collidepoint(click_pos):
                    game_mode = "choosing_color"
                    print("Choosing color...")
        clock.tick(60)


    elif game_mode == "choosing_color":
        mouse_pos = pygame.mouse.get_pos()
        white_rect, black_rect, back_rect = draw_color_select_menu(mouse_pos)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                click_pos = event.pos
                if white_rect.collidepoint(click_pos):
                    player_color = "White"
                    ai_color = "Black"
                    board_flipped = False
                    game_mode = "ai"
                    setup_pieces()
                    print("Selected: Play as White vs AI")
                elif black_rect.collidepoint(click_pos):
                    player_color = "Black"
                    ai_color = "White"
                    board_flipped = True
                    game_mode = "ai"
                    setup_pieces()
                    print("Selected: Play as Black vs AI (board flipped)")
                elif back_rect.collidepoint(click_pos):
                    game_mode = None
                    print("Back to menu")
        clock.tick(60)

    else:

        if game_mode == "ai" and turn == ai_color and not in_checkmate:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False
            if not run:
                break

            chessboard.draw_board()
            turn_font = pygame.font.SysFont(None, 20, bold=True)
            turn_indicator = turn_font.render(f"AI ({ai_color}) is thinking...", True, (255, 255, 100))
            screen.blit(turn_indicator, (10, 5))
            pygame.display.update()

            ai_make_move()

            if checkmate():
                in_checkmate = True

        elif pending_promotion is not None:
            chessboard.draw_board()
            promo_row, promo_col = pending_promotion
            promo_color = chessboard.board[promo_row][promo_col].color
            promo_rects = draw_promotion_menu(promo_color)

            key_map = {
                pygame.K_q: "Queen",
                pygame.K_r: "Rook",
                pygame.K_b: "Bishop",
                pygame.K_k: "Knight",
            }

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False
                elif event.type == pygame.KEYUP and event.key in key_map:
                    do_promotion(promo_row, promo_col, key_map[event.key], promo_color)
                    pending_promotion = None
                    turn = change_turns(turn)
                    if checkmate():
                        in_checkmate = True
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for rect, piece_name in promo_rects:
                        if rect.collidepoint(event.pos):
                            do_promotion(promo_row, promo_col, piece_name, promo_color)
                            pending_promotion = None
                            turn = change_turns(turn)
                            if checkmate():
                                in_checkmate = True
                            break

        else:
            for event in pygame.event.get():
                keys = pygame.key.get_pressed()

                if event.type == pygame.KEYUP and event.key == pygame.K_r and in_checkmate:
                    game_reset()

                elif event.type == pygame.KEYUP and event.key == pygame.K_x and in_checkmate:
                    run = False

                elif event.type == pygame.KEYUP and event.key == pygame.K_t:
                    if chessboard.current_color == "brown":
                        chessboard.current_color = "blue"
                    elif chessboard.current_color == "blue":
                        chessboard.current_color = "red"
                    elif chessboard.current_color == "red":
                        chessboard.current_color = "green"
                    elif chessboard.current_color == "green":
                        chessboard.current_color = "brown"

                elif event.type == pygame.KEYUP and event.key == pygame.K_ESCAPE:
                    # Return to main menu
                    game_reset()

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and piece_clicked is not None:
                    piece_clicked = None
                    chessboard.know_selected_piece = None

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not in_checkmate:
                    previous_x = x_cor
                    previous_y = y_cor

                    raw_x = event.pos[0] // square_size
                    raw_y = event.pos[1] // square_size
                    # Flip click coordinates if board is flipped
                    x_cor = 7 - raw_x if board_flipped else raw_x
                    y_cor = 7 - raw_y if board_flipped else raw_y

                    if chessboard.board[y_cor][x_cor] == 0 and piece_clicked is None:
                        pass

                    elif chessboard.board[y_cor][x_cor] != 0 and piece_clicked is None and chessboard.board[y_cor][x_cor].color != turn:
                        pass

                    # Click on a piece of the current turn's color
                    elif chessboard.board[y_cor][x_cor] != 0 and piece_clicked is None and chessboard.board[y_cor][x_cor].color == turn:
                        piece_clicked = chessboard.board[y_cor][x_cor]
                        chessboard.know_selected_piece = piece_clicked

                    # Piece is selected and click on empty square
                    elif chessboard.board[y_cor][x_cor] == 0 and piece_clicked is not None:
                        if (piece_clicked.color == turn) \
                                and check_list(x_cor, y_cor, piece_clicked.calculate_valid_moves(previous_x, previous_y, chessboard)):

                            good_move = check_move(x_cor, y_cor, previous_x, previous_y, turn, piece_clicked)

                            if good_move:
                                piece_clicked.has_moved = True
                                chessboard.board[y_cor][x_cor] = piece_clicked
                                chessboard.board[previous_y][previous_x] = 0
                                promo = check_for_promotion()
                                if promo:
                                    pending_promotion = promo
                                else:
                                    turn = change_turns(turn)
                                    if checkmate():
                                        in_checkmate = True

                            piece_clicked = None
                            chessboard.know_selected_piece = None
                        else:
                            piece_clicked = None
                            chessboard.know_selected_piece = None

                    elif chessboard.board[y_cor][x_cor] != 0 and piece_clicked is not None \
                            and chessboard.board[y_cor][x_cor].color != piece_clicked.color \
                            and piece_clicked.color == turn \
                            and check_list(x_cor, y_cor, piece_clicked.calculate_valid_moves(previous_x, previous_y, chessboard)):

                        good_move = check_move(x_cor, y_cor, previous_x, previous_y, turn, piece_clicked)

                        if good_move:
                            piece_clicked.has_moved = True
                            chessboard.board[y_cor][x_cor] = piece_clicked
                            chessboard.board[previous_y][previous_x] = 0
                            promo = check_for_promotion()
                            if promo:
                                pending_promotion = promo
                            else:
                                turn = change_turns(turn)
                                if checkmate():
                                    in_checkmate = True

                        piece_clicked = None
                        chessboard.know_selected_piece = None


                    elif piece_clicked is not None and chessboard.board[y_cor][x_cor] != 0 \
                            and chessboard.board[y_cor][x_cor].color == piece_clicked.color \
                            and chessboard.board[y_cor][x_cor].color == turn:
                        piece_clicked = chessboard.board[y_cor][x_cor]
                        chessboard.know_selected_piece = piece_clicked

                    else:
                        if piece_clicked is not None:
                            piece_clicked = None
                            chessboard.know_selected_piece = None

                elif event.type == pygame.QUIT:
                    run = False


        if pending_promotion is not None:
            pass
        elif in_checkmate:
            screen.fill((15, 15, 69))
            winner = change_color(turn)
            if game_mode == "ai":
                if winner == ai_color:
                    win_text = "AI wins!"
                else:
                    win_text = "You win!"
            else:
                win_text = f"{winner} has won!"
            display_text(screen, win_text, font, (255, 255, 255), 250, 350)
            display_text(screen, 'Press "R" to play again or "X" to exit', font2, (255, 255, 255), 260, 420)
            display_text(screen, 'Press "ESC" to return to menu', font2, (255, 255, 255), 285, 450)
            pygame.display.update()
        else:
            chessboard.draw_board()

            # Draw turn indicator & mode label
            turn_font = pygame.font.SysFont(None, 18, bold=True)
            if game_mode == "ai":
                if turn == ai_color:
                    label = f"AI ({ai_color}) thinking..."
                else:
                    label = f"Your turn ({turn})"
            else:
                label = f"{turn}'s turn"

            # Draw a small background bar at the top for the indicator
            indicator_bg = pygame.Surface((width_display, 28), pygame.SRCALPHA)
            indicator_bg.fill((0, 0, 0, 120))
            screen.blit(indicator_bg, (0, 0))

            turn_surface = turn_font.render(label, True, (255, 255, 255))
            screen.blit(turn_surface, (10, 4))

            # Show check warning
            if is_in_check(turn):
                check_text = turn_font.render("CHECK!", True, (255, 80, 80))
                screen.blit(check_text, (width_display - 100, 4))

            mode_label = turn_font.render("PvP" if game_mode == "pvp" else "vs AI", True, text_dim)
            screen.blit(mode_label, (width_display - 60, 4))

            pygame.display.update()

        clock.tick(60)

pygame.quit()
stop = time.time()
print("time:", stop - start)