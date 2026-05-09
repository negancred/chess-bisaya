import pygame
import chess
import random

from gui import (
    WIDTH,
    HEIGHT,
    SQ_SIZE,
    load_images,
    draw_board,
    draw_pieces,
    draw_highlights,
    draw_last_move,
    animate_move,
    piece_images
)

from engine import get_best_move
from characters import CHARACTERS

pygame.init()

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "Python Chess Engine"
)

clock = pygame.time.Clock()

font = pygame.font.SysFont(
    "Arial",
    28
)

big_font = pygame.font.SysFont(
    "Arial",
    48,
    bold=True
)

small_font = pygame.font.SysFont(
    "Arial",
    22
)


load_images(
    screen,
    font
)


board = chess.Board()
player_color = None
def get_square_from_mouse(mouse_x, mouse_y):

    col = mouse_x // SQ_SIZE
    row = mouse_y // SQ_SIZE

    if player_color == chess.BLACK:

        col = 7 - col
        row = 7 - row

    return chess.square(
        col,
        7 - row
    )


choosing_color = True

while choosing_color:

    screen.fill((30, 30, 30))

    title = big_font.render(
        "Choose Your Color",
        True,
        (255, 255, 255)
    )

    screen.blit(
        title,
        (150, 120)
    )

    white_rect = pygame.Rect(
        220,
        250,
        200,
        60
    )

    black_rect = pygame.Rect(
        220,
        340,
        200,
        60
    )

    random_rect = pygame.Rect(
        220,
        430,
        200,
        60
    )

    pygame.draw.rect(
        screen,
        (240, 240, 240),
        white_rect,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        (60, 60, 60),
        black_rect,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        (100, 100, 255),
        random_rect,
        border_radius=10
    )

    white_text = font.render(
        "Play White",
        True,
        (0, 0, 0)
    )

    black_text = font.render(
        "Play Black",
        True,
        (255, 255, 255)
    )

    random_text = font.render(
        "Random",
        True,
        (255, 255, 255)
    )

    screen.blit(
        white_text,
        (270, 268)
    )

    screen.blit(
        black_text,
        (270, 358)
    )

    screen.blit(
        random_text,
        (285, 448)
    )

    pygame.display.flip()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            pygame.quit()
            quit()

        if event.type == pygame.MOUSEBUTTONDOWN:

            mouse_x, mouse_y = pygame.mouse.get_pos()

            if white_rect.collidepoint(mouse_x, mouse_y):

                player_color = chess.WHITE
                choosing_color = False

            elif black_rect.collidepoint(mouse_x, mouse_y):

                player_color = chess.BLACK
                choosing_color = False

            elif random_rect.collidepoint(mouse_x, mouse_y):

                player_color = random.choice(
                    [chess.WHITE, chess.BLACK]
                )

                choosing_color = False



selected_character = None

choosing_character = True

while choosing_character:

    screen.fill((20, 20, 20))

    title = big_font.render(
        "Choose Your Opponent",
        True,
        (255, 255, 255)
    )

    screen.blit(
        title,
        (120, 40)
    )

    character_buttons = []

    names = list(CHARACTERS.keys())

    for i, name in enumerate(names):

        character = CHARACTERS[name]

        rect = pygame.Rect(
            120,
            120 + i * 90,
            400,
            70
        )

        pygame.draw.rect(
            screen,
            (60, 60, 60),
            rect,
            border_radius=10
        )

        name_text = font.render(
            f"{character.name} - {character.description}",
            True,
            (255, 255, 255)
        )

        elo_text = small_font.render(
            f"ELO: {character.elo_min}-{character.elo_max}",
            True,
            (180, 180, 180)
        )

        screen.blit(
            name_text,
            (140, 130 + i * 90)
        )

        screen.blit(
            elo_text,
            (140, 160 + i * 90)
        )

        character_buttons.append(
            (rect, character)
        )

    pygame.display.flip()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            pygame.quit()
            quit()

        if event.type == pygame.MOUSEBUTTONDOWN:

            mouse_x, mouse_y = pygame.mouse.get_pos()

            for rect, character in character_buttons:

                if rect.collidepoint(mouse_x, mouse_y):

                    selected_character = character
                    choosing_character = False


# GAME VARIABLES
selected_square = None
last_move = None

dragging = False
dragged_piece = None
dragged_square = None

mouse_x = 0
mouse_y = 0

drag_start_x = 0
drag_start_y = 0

was_dragged = False

running = True
engine_thinking = False
engine_move_time = 0
engine_delay = 800
game_over = False
game_result_text = ""



while running:

    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():


        if event.type == pygame.QUIT:
            running = False


        if game_over:
            continue

        if (
            board.turn == player_color
            and not engine_thinking
        ):


            if event.type == pygame.MOUSEBUTTONDOWN:

                mouse_x, mouse_y = pygame.mouse.get_pos()

                drag_start_x = mouse_x
                drag_start_y = mouse_y

                was_dragged = False

                square = get_square_from_mouse(
                    mouse_x,
                    mouse_y
                )

                piece = board.piece_at(square)

                if (
                    piece
                    and piece.color == player_color
                ):

                    dragging = True

                    dragged_piece = piece
                    dragged_square = square

                    if selected_square is None:
                        selected_square = square

                    elif selected_square != square:
                        selected_square = square

                elif selected_square is not None:

                    move = chess.Move(
                        selected_square,
                        square
                    )

                    selected_piece = board.piece_at(
                        selected_square
                    )


                    if (
                        selected_piece
                        and selected_piece.piece_type
                        == chess.PAWN
                        and chess.square_rank(square)
                        in [0, 7]
                    ):

                        move = chess.Move(
                            selected_square,
                            square,
                            promotion=chess.QUEEN
                        )

                    if move in board.legal_moves:

                        board.push(move)

                        animate_move(
                            screen,
                            board,
                            move,
                            clock,
                            player_color
                        )

                        last_move = move


                        if board.is_game_over():

                            game_over = True

                            if board.is_checkmate():

                                if board.turn != player_color:
                                    game_result_text = "YOU WIN!!"
                                else:
                                    game_result_text = "YOU LOSE!"

                            else:
                                game_result_text = "STALEMATE"

                        else:

                            engine_thinking = True
                            engine_move_time = current_time

                    selected_square = None


            elif event.type == pygame.MOUSEMOTION:

                mouse_x, mouse_y = pygame.mouse.get_pos()

                if dragging:

                    if (
                        abs(mouse_x - drag_start_x) > 10
                        or
                        abs(mouse_y - drag_start_y) > 10
                    ):

                        was_dragged = True


            elif (
                event.type == pygame.MOUSEBUTTONUP
                and dragging
            ):


                if was_dragged:

                    mouse_x, mouse_y = pygame.mouse.get_pos()

                    target_square = get_square_from_mouse(
                        mouse_x,
                        mouse_y
                    )

                    move = chess.Move(
                        dragged_square,
                        target_square
                    )
                    if (
                        dragged_piece
                        and dragged_piece.piece_type
                        == chess.PAWN
                        and chess.square_rank(target_square)
                        in [0, 7]
                    ):

                        move = chess.Move(
                            dragged_square,
                            target_square,
                            promotion=chess.QUEEN
                        )

                    if move in board.legal_moves:

                        board.push(move)
                        last_move = move

                        if board.is_game_over():

                            game_over = True

                            if board.is_checkmate():

                                if board.turn != player_color:
                                    game_result_text = "YOU WIN!!"
                                else:
                                    game_result_text = "YOU LOSE!"

                            else:
                                game_result_text = "STALEMATE"

                        else:

                            engine_thinking = True
                            engine_move_time = current_time

                    selected_square = None

                dragging = False
                dragged_piece = None
                dragged_square = None

    if (
        board.turn != player_color
        and not engine_thinking
        and not board.is_game_over()
    ):

        engine_thinking = True
        engine_move_time = current_time

    if (
        engine_thinking
        and board.turn != player_color
        and not board.is_game_over()
    ):

        if (
            current_time - engine_move_time
            >= engine_delay
        ):

            move = get_best_move(
                board,
                selected_character
            )

            board.push(move)

            animate_move(
                screen,
                board,
                move,
                clock,
                player_color
            )

            last_move = move

            engine_thinking = False

            # GAME OVER
            if board.is_game_over():

                game_over = True

                if board.is_checkmate():

                    if board.turn != player_color:
                        game_result_text = "YOU WIN!!"
                    else:
                        game_result_text = "YOU LOSE!"

                else:
                    game_result_text = "STALEMATE"


    draw_board(screen)


    draw_last_move(
        screen,
        last_move,
        player_color
    )


    draw_highlights(
        screen,
        board,
        selected_square,
        player_color
    )


    draw_pieces(
        screen,
        board,
        player_color,
        dragged_square if dragging else None
    )

    if dragging and was_dragged and dragged_piece:

        piece_name = (
            ("w" if dragged_piece.color == chess.WHITE else "b")
            + dragged_piece.symbol().lower()
        )

        screen.blit(
            piece_images[piece_name],
            (
                mouse_x - SQ_SIZE // 2,
                mouse_y - SQ_SIZE // 2
            )
        )


    if engine_thinking:

        text = font.render(
            f"{selected_character.name} is thinking...",
            True,
            (255, 0, 0)
        )

        screen.blit(
            text,
            (10, 10)
        )


    info_text = small_font.render(
        f"Opponent: {selected_character.name} | "
        f"{selected_character.description}",
        True,
        (255, 255, 255)
    )

    screen.blit(
        info_text,
        (10, HEIGHT - 30)
    )

    if game_over:

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 180))

        screen.blit(overlay, (0, 0))

        result_font = pygame.font.SysFont(
            "Arial",
            64,
            bold=True
        )

        result_text = result_font.render(
            game_result_text,
            True,
            (255, 255, 255)
        )

        text_rect = result_text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2)
        )

        screen.blit(
            result_text,
            text_rect
        )

    pygame.display.flip()

    clock.tick(60)

pygame.quit()