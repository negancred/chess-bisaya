import pygame
import chess
import requests
import os

WIDTH = 640
HEIGHT = 640

SQ_SIZE = WIDTH // 8

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)

piece_images = {}

BASE_URL = (
    "https://images.chesscomfiles.com/"
    "chess-themes/pieces/neo/150/"
)

piece_map = {
    "wp": "wp",
    "wr": "wr",
    "wn": "wn",
    "wb": "wb",
    "wq": "wq",
    "wk": "wk",

    "bp": "bp",
    "br": "br",
    "bn": "bn",
    "bb": "bb",
    "bq": "bq",
    "bk": "bk"
}


def get_screen_coords(square, player_color):

    row = 7 - (square // 8)
    col = square % 8

    if player_color == chess.BLACK:

        row = 7 - row
        col = 7 - col

    return row, col


def load_images(screen, font):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    if not os.path.exists("assets"):
        os.makedirs("assets")

    total = len(piece_map)

    current = 0

    for piece in piece_map:

        filename = f"assets/{piece}.png"

        if not os.path.exists(filename):

            url = BASE_URL + piece_map[piece] + ".png"

            response = requests.get(
                url,
                headers=headers,
                timeout=10
            )

            with open(filename, "wb") as file:
                file.write(response.content)

        image = pygame.image.load(
            filename
        ).convert_alpha()

        piece_images[piece] = pygame.transform.scale(
            image,
            (SQ_SIZE, SQ_SIZE)
        )

        current += 1

        screen.fill((30, 30, 30))

        title = font.render(
            "Loading Chess Assets...",
            True,
            (255, 255, 255)
        )

        screen.blit(
            title,
            (180, 250)
        )

        bar_width = 400
        bar_height = 30

        progress = current / total

        pygame.draw.rect(
            screen,
            (80, 80, 80),
            pygame.Rect(
                120,
                320,
                bar_width,
                bar_height
            )
        )

        pygame.draw.rect(
            screen,
            (100, 255, 100),
            pygame.Rect(
                120,
                320,
                int(bar_width * progress),
                bar_height
            )
        )

        percent_text = font.render(
            f"{int(progress * 100)}%",
            True,
            (255, 255, 255)
        )

        screen.blit(
            percent_text,
            (285, 360)
        )

        pygame.display.flip()


def draw_board(screen):

    for row in range(8):

        for col in range(8):

            color = (
                LIGHT
                if (row + col) % 2 == 0
                else DARK
            )

            pygame.draw.rect(
                screen,
                color,
                pygame.Rect(
                    col * SQ_SIZE,
                    row * SQ_SIZE,
                    SQ_SIZE,
                    SQ_SIZE
                )
            )


def draw_highlights(
    screen,
    board,
    selected_square,
    player_color
):

    if selected_square is None:
        return


    row, col = get_screen_coords(
        selected_square,
        player_color
    )

    highlight_surface = pygame.Surface(
        (SQ_SIZE, SQ_SIZE),
        pygame.SRCALPHA
    )

    highlight_surface.fill(
        (255, 255, 0, 100)
    )

    screen.blit(
        highlight_surface,
        (
            col * SQ_SIZE,
            row * SQ_SIZE
        )
    )


    for move in board.legal_moves:

        if move.from_square == selected_square:

            target_row, target_col = (
                get_screen_coords(
                    move.to_square,
                    player_color
                )
            )

            move_surface = pygame.Surface(
                (SQ_SIZE, SQ_SIZE),
                pygame.SRCALPHA
            )

            move_surface.fill(
                (100, 255, 100, 120)
            )

            screen.blit(
                move_surface,
                (
                    target_col * SQ_SIZE,
                    target_row * SQ_SIZE
                )
            )


def draw_last_move(
    screen,
    last_move,
    player_color
):

    if last_move is None:
        return

    for square in [
        last_move.from_square,
        last_move.to_square
    ]:

        row, col = get_screen_coords(
            square,
            player_color
        )

        surface = pygame.Surface(
            (SQ_SIZE, SQ_SIZE),
            pygame.SRCALPHA
        )

        surface.fill(
            (255, 200, 0, 100)
        )

        screen.blit(
            surface,
            (
                col * SQ_SIZE,
                row * SQ_SIZE
            )
        )



def draw_pieces(
    screen,
    board,
    player_color,
    dragged_square=None
):

    for square in chess.SQUARES:

        piece = board.piece_at(square)

        if piece:

            if square == dragged_square:
                continue

            row, col = get_screen_coords(
                square,
                player_color
            )

            piece_name = (
                ("w" if piece.color == chess.WHITE else "b")
                + piece.symbol().lower()
            )

            screen.blit(
                piece_images[piece_name],
                (
                    col * SQ_SIZE,
                    row * SQ_SIZE
                )
            )



def animate_move(
    screen,
    board,
    move,
    clock,
    player_color
):

    piece = board.piece_at(move.to_square)

    if piece is None:
        return

    piece_name = (
        ("w" if piece.color == chess.WHITE else "b")
        + piece.symbol().lower()
    )

    start_row, start_col = get_screen_coords(
        move.from_square,
        player_color
    )

    end_row, end_col = get_screen_coords(
        move.to_square,
        player_color
    )

    start_x = start_col * SQ_SIZE
    start_y = start_row * SQ_SIZE

    end_x = end_col * SQ_SIZE
    end_y = end_row * SQ_SIZE

    frames = 15

    for frame in range(frames):

        t = frame / frames

        current_x = start_x + (
            end_x - start_x
        ) * t

        current_y = start_y + (
            end_y - start_y
        ) * t

        draw_board(screen)

        for square in chess.SQUARES:

            current_piece = board.piece_at(square)

            if current_piece:

                if square == move.to_square:
                    continue

                row, col = get_screen_coords(
                    square,
                    player_color
                )

                current_piece_name = (
                    ("w" if current_piece.color == chess.WHITE else "b")
                    + current_piece.symbol().lower()
                )

                screen.blit(
                    piece_images[current_piece_name],
                    (
                        col * SQ_SIZE,
                        row * SQ_SIZE
                    )
                )


        screen.blit(
            piece_images[piece_name],
            (
                current_x,
                current_y
            )
        )

        pygame.display.flip()

        clock.tick(60)