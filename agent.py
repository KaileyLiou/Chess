import chess
import random

class ChessAgent:
    def __init__(self, color: chess.Color, max_depth: int = 3):
        self.color = color
        self.max_depth = max_depth

    def get_move(self, board: chess.Board) -> chess.Move:
        white = board.turn == chess.WHITE
        best_move = None
        alpha, beta = float("-inf"), float("inf")

        for move in self.order_moves(board):
            board.push(move)
            score = self.minimax(board, self.max_depth - 1, alpha, beta, not white)
            board.pop()

            if white and score > alpha:
                alpha, best_move = score, move
            elif not white and score < beta:
                beta, best_move = score, move

        return best_move

    def minimax(self, board, depth, alpha, beta, maximizing_player):
        if board.is_checkmate():
            return -99999 - depth if maximizing_player else 99999 + depth
        if depth == 0 or board.is_game_over():
            return self.evaluate_board(board)

        best = float("-inf") if maximizing_player else float("inf")
        for move in self.order_moves(board):
            board.push(move)
            score = self.minimax(board, depth - 1, alpha, beta, not maximizing_player)
            board.pop()

            if maximizing_player:
                best = max(best, score)
                alpha = max(alpha, score)
            else:
                best = min(best, score)
                beta = min(beta, score)
            if beta <= alpha:
                break
        return best

    def order_moves(self, board):
        return sorted(board.legal_moves,
                      key=lambda m: (board.is_capture(m), board.gives_check(m)),
                      reverse=True)

    def evaluate_board(self, board: chess.Board) -> float:
        if board.is_checkmate():
            return -99999 if board.turn == chess.WHITE else 99999
        if board.is_game_over():
            return 0

        values = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
                  chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}
        score = 0
        for square, piece in board.piece_map().items():
            value = values[piece.piece_type]
            if piece.piece_type in (chess.PAWN, chess.KNIGHT, chess.BISHOP):
                file = chess.square_file(square)
                rank = chess.square_rank(square)
                value += 10 * (3.5 - max(abs(file - 3.5), abs(rank - 3.5)))
            score += value if piece.color == chess.WHITE else -value
        return score