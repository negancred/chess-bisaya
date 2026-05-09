import random
import chess
import time

from search import pvs
from book import get_database_move


# MOVE ORDERING
def order_moves(board):

    legal_moves = list(board.legal_moves)

    def move_score(move):

        score = 0


        if board.is_capture(move):
            score += 100


        if move.promotion:
            score += 200


        board.push(move)

        if board.is_check():
            score += 80

        board.pop()


        center = [
            chess.D4,
            chess.E4,
            chess.D5,
            chess.E5
        ]

        if move.to_square in center:
            score += 20

        return score

    legal_moves.sort(
        key=move_score,
        reverse=True
    )

    return legal_moves



def get_best_move(board, character):

    start_time = time.time()



    database_move = get_database_move(
        board
    )

    if database_move:

        end_time = time.time()

        thinking_time = (
            end_time - start_time
        )

        print(
            f"[ENGINE] "
            f"{character.name} | "
            f"BOOK MOVE | "
            f"Time: {thinking_time:.2f}s"
        )

        return database_move



    best_move = None

    maximizing = (
        board.turn == chess.WHITE
    )


    for current_depth in range(
        1,
        character.depth + 1
    ):

        best_moves = []

        if maximizing:
            best_value = -float("inf")
        else:
            best_value = float("inf")

        legal_moves = order_moves(
            board
        )

        for move in legal_moves:

            board.push(move)

            board_value = pvs(
                board,
                current_depth - 1,
                -float("inf"),
                float("inf"),
                not maximizing
            )

            board.pop()

            # RANDOMNESS
            board_value += random.randint(
                -character.randomness,
                character.randomness
            )
            if board.is_capture(move):

                board_value += (
                    50 * character.aggression
                )

            if maximizing:

                if board_value > best_value:

                    best_value = board_value
                    best_moves = [move]

                elif abs(
                    board_value - best_value
                ) <= 10:

                    best_moves.append(move)

            else:

                if board_value < best_value:

                    best_value = board_value
                    best_moves = [move]

                elif abs(
                    board_value - best_value
                ) <= 10:

                    best_moves.append(move)

        if best_moves:

            best_move = random.choice(
                best_moves
            )

    if best_move is None:

        best_move = random.choice(
            list(board.legal_moves)
        )

    end_time = time.time()

    thinking_time = (
        end_time - start_time
    )

    print(
        f"[ENGINE] "
        f"{character.name} | "
        f"Depth: {character.depth} | "
        f"Move: {best_move} | "
        f"Time: {thinking_time:.2f}s"
    )

    return best_move