import chess

from evaluation import evaluate_board


# TRANSPOSITION TABLE
transposition_table = {}


# PRINCIPAL VARIATION SEARCH
def pvs(
    board,
    depth,
    alpha,
    beta,
    maximizing
):

    board_key = (
        board.fen(),
        depth,
        maximizing
    )

    # CACHE LOOKUP
    if board_key in transposition_table:
        return transposition_table[board_key]

    # TERMINAL NODE
    if depth == 0 or board.is_game_over():

        value = evaluate_board(board)

        transposition_table[board_key] = value

        return value

    legal_moves = list(board.legal_moves)

    # MOVE ORDERING
    legal_moves.sort(
        key=lambda move:
        board.is_capture(move),
        reverse=True
    )

    first_move = True

    # MAXIMIZING
    if maximizing:

        value = -float("inf")

        for move in legal_moves:

            board.push(move)

            # FIRST MOVE = FULL WINDOW
            if first_move:

                score = pvs(
                    board,
                    depth - 1,
                    alpha,
                    beta,
                    False
                )

                first_move = False

            # NULL WINDOW SEARCH
            else:

                score = pvs(
                    board,
                    depth - 1,
                    alpha,
                    alpha + 1,
                    False
                )

                # RESEARCH IF FAILS HIGH
                if alpha < score < beta:

                    score = pvs(
                        board,
                        depth - 1,
                        score,
                        beta,
                        False
                    )

            board.pop()

            value = max(value, score)

            alpha = max(alpha, value)

            if alpha >= beta:
                break

        transposition_table[board_key] = value

        return value

    # MINIMIZING
    else:

        value = float("inf")

        for move in legal_moves:

            board.push(move)

            # FIRST MOVE = FULL WINDOW
            if first_move:

                score = pvs(
                    board,
                    depth - 1,
                    alpha,
                    beta,
                    True
                )

                first_move = False

            # NULL WINDOW SEARCH
            else:

                score = pvs(
                    board,
                    depth - 1,
                    beta - 1,
                    beta,
                    True
                )

                # RESEARCH IF FAILS LOW
                if alpha < score < beta:

                    score = pvs(
                        board,
                        depth - 1,
                        alpha,
                        score,
                        True
                    )

            board.pop()

            value = min(value, score)

            beta = min(beta, value)

            if alpha >= beta:
                break

        transposition_table[board_key] = value

        return value