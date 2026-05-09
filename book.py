import requests
import chess


CHESSDB_API = (
    "https://www.chessdb.cn/cdb.php"
)

book_cache = {}


def clean_move_text(text):

    return (
        text
        .replace("move:", "")
        .replace("egtb:", "")
        .replace("search:", "")
        .replace("\x00", "")
        .strip()
    )


def get_database_move(board):

    try:

        fen = board.fen()

        if fen in book_cache:

            cached_move = book_cache[fen]

            if cached_move in board.legal_moves:

                print(
                    "[BOOK CACHE]",
                    cached_move
                )

                return cached_move


        response = requests.get(
            CHESSDB_API,
            params={
                "action": "querybest",
                "board": fen
            },
            headers={
                "User-Agent":
                "PythonChessEngine/1.0"
            },
            timeout=5
        )

        # BAD STATUS
        if response.status_code != 200:

            print(
                "[BOOK ERROR] "
                f"HTTP {response.status_code}"
            )

            return None

        result = response.text.strip()

        if not result:

            print(
                "[BOOK ERROR] Empty response"
            )

            return None

        print(
            "[BOOK RAW]",
            repr(result)
        )


        prefixes = [
            "move:",
            "egtb:",
            "search:"
        ]

        for prefix in prefixes:

            if result.startswith(prefix):

                move_uci = clean_move_text(
                    result
                )

                try:

                    move = chess.Move.from_uci(
                        move_uci
                    )

                except Exception:

                    print(
                        "[BOOK ERROR] "
                        f"Invalid UCI: {repr(move_uci)}"
                    )

                    return None

                if move in board.legal_moves:

                    # CACHE MOVE
                    book_cache[fen] = move

                    print(
                        "[BOOK] "
                        f"Database move: {move_uci}"
                    )

                    return move

        if (
            "nobestmove" in result
            or
            "unknown" in result
        ):

            print(
                "[BOOK] No database move"
            )

            return None



        if "invalid board" in result:

            print(
                "[BOOK ERROR] Invalid board"
            )

            return None

    except requests.exceptions.Timeout:

        print(
            "[BOOK ERROR] Request timeout"
        )

    except requests.exceptions.ConnectionError:

        print(
            "[BOOK ERROR] Connection failed"
        )

    except Exception as error:

        print(
            "[BOOK ERROR]",
            error
        )

    return None