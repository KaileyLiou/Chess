import asyncio
import pygame
import chess
from view import ChessView, WIDTH, HEIGHT, SQ_SIZE
from agent import ChessAgent

HUMAN_PLAYS_WHITE = True
HUMAN_PLAYS_BLACK = False
AI_DEPTH = 2

def get_square_from_mouse(pos: tuple[int, int]) -> int:
    x, y = pos
    col = x // SQ_SIZE
    row = y // SQ_SIZE
    return chess.square(col, 7 - row)

async def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess AI")
    clock = pygame.time.Clock()

    board = chess.Board()
    view = ChessView(screen)
    
    white_agent = None if HUMAN_PLAYS_WHITE else ChessAgent(chess.WHITE, max_depth=AI_DEPTH)
    black_agent = None if HUMAN_PLAYS_BLACK else ChessAgent(chess.BLACK, max_depth=AI_DEPTH)

    selected_sq = None
    valid_moves_for_selected = []
    running = True

    while running:
        is_human_turn = (
            (board.turn == chess.WHITE and HUMAN_PLAYS_WHITE) or
            (board.turn == chess.BLACK and HUMAN_PLAYS_BLACK)
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    board.reset()
                    selected_sq = None
                    valid_moves_for_selected = []

            elif event.type == pygame.MOUSEBUTTONDOWN and is_human_turn and not board.is_game_over():
                clicked_sq = get_square_from_mouse(pygame.mouse.get_pos())
                
                move = chess.Move(selected_sq, clicked_sq) if selected_sq is not None else None
                
                if selected_sq is not None and board.piece_type_at(selected_sq) == chess.PAWN:
                    if chess.square_rank(clicked_sq) in (0, 7):
                        move = chess.Move(selected_sq, clicked_sq, promotion=chess.QUEEN)

                if move in board.legal_moves:
                    board.push(move)
                    selected_sq = None
                    valid_moves_for_selected = []
                else:
                    piece = board.piece_at(clicked_sq)
                    if piece and piece.color == board.turn:
                        selected_sq = clicked_sq
                        valid_moves_for_selected = [
                            m for m in board.legal_moves if m.from_square == selected_sq
                        ]
                    else:
                        selected_sq = None
                        valid_moves_for_selected = []

        view.draw_game_state(board, selected_sq, valid_moves_for_selected)
        pygame.display.flip()

        if not is_human_turn and not board.is_game_over():
            pygame.time.delay(150)
            active_agent = white_agent if board.turn == chess.WHITE else black_agent
            
            ai_move = active_agent.get_move(board.copy())
            
            if ai_move in board.legal_moves:
                board.push(ai_move)
            else:
                print(f"ILLEGAL MOVE ATTEMPTED BY AI: {ai_move}")
                running = False

        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main()) 