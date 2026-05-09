import chess


piece_values = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000
}



CENTER = [
    chess.D4,
    chess.E4,
    chess.D5,
    chess.E5
]

EXTENDED_CENTER = [
    chess.C3, chess.D3, chess.E3, chess.F3,
    chess.C4, chess.D4, chess.E4, chess.F4,
    chess.C5, chess.D5, chess.E5, chess.F5,
    chess.C6, chess.D6, chess.E6, chess.F6
]


def evaluate_board(board):


    if board.is_checkmate():

        if board.turn == chess.WHITE:
            return -999999
        else:
            return 999999


    if (
        board.is_stalemate()
        or board.is_insufficient_material()
        or board.can_claim_draw()
    ):
        return 0

    score = 0


    for piece_type in piece_values:

        white_count = len(
            board.pieces(
                piece_type,
                chess.WHITE
            )
        )

        black_count = len(
            board.pieces(
                piece_type,
                chess.BLACK
            )
        )

        score += (
            white_count
            * piece_values[piece_type]
        )

        score -= (
            black_count
            * piece_values[piece_type]
        )


    for square in CENTER:

        attackers_white = len(
            board.attackers(
                chess.WHITE,
                square
            )
        )

        attackers_black = len(
            board.attackers(
                chess.BLACK,
                square
            )
        )

        score += attackers_white * 15
        score -= attackers_black * 15


    for square in EXTENDED_CENTER:

        attackers_white = len(
            board.attackers(
                chess.WHITE,
                square
            )
        )

        attackers_black = len(
            board.attackers(
                chess.BLACK,
                square
            )
        )

        score += attackers_white * 5
        score -= attackers_black * 5

    white_mobility = 0
    black_mobility = 0

    turn = board.turn

    board.turn = chess.WHITE
    white_mobility = len(
        list(board.legal_moves)
    )

    board.turn = chess.BLACK
    black_mobility = len(
        list(board.legal_moves)
    )

    board.turn = turn

    score += white_mobility * 2
    score -= black_mobility * 2


    if len(
        board.pieces(
            chess.BISHOP,
            chess.WHITE
        )
    ) >= 2:

        score += 40

    if len(
        board.pieces(
            chess.BISHOP,
            chess.BLACK
        )
    ) >= 2:

        score -= 40



    white_king = board.king(chess.WHITE)
    black_king = board.king(chess.BLACK)

    if white_king is not None:

        white_attackers = len(
            board.attackers(
                chess.BLACK,
                white_king
            )
        )

        score -= white_attackers * 20

    if black_king is not None:

        black_attackers = len(
            board.attackers(
                chess.WHITE,
                black_king
            )
        )

        score += black_attackers * 20

    undeveloped_white = 0
    undeveloped_black = 0

    # WHITE
    if chess.B1 in board.pieces(chess.KNIGHT, chess.WHITE):
        undeveloped_white += 1

    if chess.G1 in board.pieces(chess.KNIGHT, chess.WHITE):
        undeveloped_white += 1

    if chess.C1 in board.pieces(chess.BISHOP, chess.WHITE):
        undeveloped_white += 1

    if chess.F1 in board.pieces(chess.BISHOP, chess.WHITE):
        undeveloped_white += 1

    # BLACK
    if chess.B8 in board.pieces(chess.KNIGHT, chess.BLACK):
        undeveloped_black += 1

    if chess.G8 in board.pieces(chess.KNIGHT, chess.BLACK):
        undeveloped_black += 1

    if chess.C8 in board.pieces(chess.BISHOP, chess.BLACK):
        undeveloped_black += 1

    if chess.F8 in board.pieces(chess.BISHOP, chess.BLACK):
        undeveloped_black += 1

    score -= undeveloped_white * 15
    score += undeveloped_black * 15

    return score