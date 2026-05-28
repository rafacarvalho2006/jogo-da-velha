import os
import sys
import random

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame

from jogo_da_velha import criar_board, faz_movimento, get_input_valido, \
    print_board, verifica_ganhador, verica_movimento

from minimax import movimento_ia, get_posicoes

# ── Palette ──────────────────────────────────────────────────────────────────
BLUSH      = (255, 240, 248)
PETAL      = (252, 226, 239)
ROSE       = (210,  88, 128)
HOT_PINK   = (200,  48, 108)
LAVENDER   = (158, 118, 210)
PLUM       = ( 78,  22,  62)
MAUVE      = (148,  58, 108)
WHITE      = (255, 255, 255)
BTN_EASY   = (108, 192, 143)
BTN_MED    = (242, 172,  88)
BTN_HARD   = (212, 108, 155)
BTN_MENU_C = (130, 100, 190)   # cor do botão "< Menu"

WIN_W      = 600
WIN_H      = 680
BOARD_TOP  = 80
CELL       = 200

# Retângulo do botão "< Menu" no header (usado durante o jogo)
MENU_BTN   = (10, 14, 92, 52)

# ── Pygame init ───────────────────────────────────────────────────────────────
try:
    pygame.mixer.init()
    pygame.mixer.music.load('musica.mp3')
    pygame.mixer.music.play(-1)
except Exception:
    pass

pygame.font.init()


# ── AI helpers ────────────────────────────────────────────────────────────────
def movimentoIA_facil(board, jogador):
    posicoes = get_posicoes(board)
    escolha = random.choice(posicoes)
    faz_movimento(board, escolha[0], escolha[1], jogador)


def movimentoIA_medio(board, jogador):
    if random.random() < 0.5:
        i, j = movimento_ia(board, jogador)
        faz_movimento(board, i, j, jogador)
    else:
        movimentoIA_facil(board, jogador)


# ── Drawing utilities ─────────────────────────────────────────────────────────
def _shadow(color):
    return (max(0, color[0] - 55), max(0, color[1] - 55), max(0, color[2] - 55))


def draw_button(surf, text, rect, color, hover_color, mouse_pos, font):
    x, y, w, h = rect
    hovered = x <= mouse_pos[0] <= x + w and y <= mouse_pos[1] <= y + h
    col = hover_color if hovered else color
    pygame.draw.rect(surf, _shadow(col), (x + 4, y + 5, w, h), border_radius=18)
    pygame.draw.rect(surf, col, rect, border_radius=18)
    pygame.draw.rect(surf, WHITE, rect, 2, border_radius=18)
    label = font.render(text, True, WHITE)
    surf.blit(label, (x + (w - label.get_width()) // 2,
                      y + (h - label.get_height()) // 2))
    return hovered


def draw_x(win, row, col):
    pad = 38
    x1, y1 = col * CELL + pad,        BOARD_TOP + row * CELL + pad
    x2, y2 = col * CELL + CELL - pad, BOARD_TOP + row * CELL + CELL - pad
    pygame.draw.line(win, HOT_PINK, (x1, y1), (x2, y2), 14)
    pygame.draw.line(win, HOT_PINK, (x2, y1), (x1, y2), 14)


def draw_o(win, row, col):
    cx = col * CELL + CELL // 2
    cy = BOARD_TOP + row * CELL + CELL // 2
    pygame.draw.circle(win, LAVENDER, (cx, cy), CELL // 2 - 38, 14)


# ── Board & header ────────────────────────────────────────────────────────────
def draw_board(win, board):
    pygame.draw.rect(win, PETAL, (0, BOARD_TOP, WIN_W, WIN_H - BOARD_TOP))
    for k in range(1, 3):
        pygame.draw.line(win, ROSE, (0, BOARD_TOP + k * CELL), (WIN_W, BOARD_TOP + k * CELL), 4)
        pygame.draw.line(win, ROSE, (k * CELL, BOARD_TOP), (k * CELL, WIN_H), 4)
    for i in range(3):
        for j in range(3):
            if board[i][j] == "X":
                draw_x(win, i, j)
            elif board[i][j] == "O":
                draw_o(win, i, j)


def draw_header(win, label, mouse_pos=None, show_menu_btn=False):
    pygame.draw.rect(win, ROSE, (0, 0, WIN_W, BOARD_TOP))
    pygame.draw.rect(win, LAVENDER, (0, BOARD_TOP - 6, WIN_W, 6))

    if show_menu_btn and mouse_pos is not None:
        mx, my, mw, mh = MENU_BTN
        hov = mx <= mouse_pos[0] <= mx + mw and my <= mouse_pos[1] <= my + mh
        col = (100, 72, 162) if hov else BTN_MENU_C
        pygame.draw.rect(win, _shadow(col), (mx + 3, my + 4, mw, mh), border_radius=12)
        pygame.draw.rect(win, col, MENU_BTN, border_radius=12)
        pygame.draw.rect(win, WHITE, MENU_BTN, 2, border_radius=12)
        font_mb = pygame.font.SysFont('comicsans', 19, bold=True)
        lbl = font_mb.render("< Menu", True, WHITE)
        win.blit(lbl, (mx + (mw - lbl.get_width()) // 2, my + (mh - lbl.get_height()) // 2))

    font_hdr = pygame.font.SysFont('comicsans', 30, bold=True)
    title = font_hdr.render("Jogo da Velha", True, WHITE)
    win.blit(title, (WIN_W // 2 - title.get_width() // 2,
                     BOARD_TOP // 2 - title.get_height() // 2))

    if label:
        font_sm = pygame.font.SysFont('comicsans', 20)
        diff = font_sm.render(f"Modo: {label}", True, PETAL)
        win.blit(diff, (WIN_W - diff.get_width() - 14,
                        BOARD_TOP // 2 - diff.get_height() // 2))


def redraw_window(win, board, label="", mouse_pos=None, show_menu_btn=False):
    win.fill(BLUSH)
    draw_header(win, label, mouse_pos, show_menu_btn)
    draw_board(win, board)


# ── Selection screen ──────────────────────────────────────────────────────────
def tela_selecao(win):
    font_title = pygame.font.SysFont('comicsans', 52, bold=True)
    font_sub   = pygame.font.SysFont('comicsans', 24)
    font_btn   = pygame.font.SysFont('comicsans', 30, bold=True)
    font_hint  = pygame.font.SysFont('comicsans', 18)

    BW, BH = 280, 60
    BX = WIN_W // 2 - BW // 2
    buttons = [
        {"label": "Facil",   "color": BTN_EASY, "hover": (68, 152, 103),
         "val": (1, "Facil"),   "rect": (BX, 270, BW, BH)},
        {"label": "Medio",   "color": BTN_MED,  "hover": (202, 132, 38),
         "val": (2, "Medio"),   "rect": (BX, 355, BW, BH)},
        {"label": "Dificil", "color": BTN_HARD, "hover": (172, 65, 112),
         "val": (3, "Dificil"), "rect": (BX, 440, BW, BH)},
    ]

    while True:
        mouse = pygame.mouse.get_pos()
        win.fill(BLUSH)

        pygame.draw.rect(win, ROSE,     (0, 0,        WIN_W, 8))
        pygame.draw.rect(win, LAVENDER, (0, 8,        WIN_W, 5))
        pygame.draw.rect(win, LAVENDER, (0, WIN_H - 8, WIN_W, 8))

        pygame.draw.rect(win, PETAL, (45, 45, 510, 115), border_radius=22)
        pygame.draw.rect(win, ROSE,  (45, 45, 510, 115), 2, border_radius=22)
        title = font_title.render("Jogo da Velha", True, PLUM)
        win.blit(title, (WIN_W // 2 - title.get_width() // 2, 70))

        sub = font_sub.render("Escolha a dificuldade:", True, MAUVE)
        win.blit(sub, (WIN_W // 2 - sub.get_width() // 2, 192))

        for btn in buttons:
            draw_button(win, btn["label"], btn["rect"],
                        btn["color"], btn["hover"], mouse, font_btn)

        hint = font_hint.render("Clique no botao ou pressione  1 / 2 / 3", True, MAUVE)
        win.blit(hint, (WIN_W // 2 - hint.get_width() // 2, 530))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None, None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: return 1, "Facil"
                if event.key == pygame.K_2: return 2, "Medio"
                if event.key == pygame.K_3: return 3, "Dificil"
            if event.type == pygame.MOUSEBUTTONUP:
                for btn in buttons:
                    bx, by, bw, bh = btn["rect"]
                    if bx <= mouse[0] <= bx + bw and by <= mouse[1] <= by + bh:
                        return btn["val"]


# ── Result screen ─────────────────────────────────────────────────────────────
# Retorna: "novo" | "menu" | "sair"
def tela_resultado(win, board, label, ganhador):
    font_big  = pygame.font.SysFont('comicsans', 48, bold=True)
    font_sub  = pygame.font.SysFont('comicsans', 23)
    font_btn  = pygame.font.SysFont('comicsans', 26, bold=True)
    font_btn2 = pygame.font.SysFont('comicsans', 26, bold=True)

    # Linha 1: botão largo "Jogar Novamente"
    btn_novo = (100, 358, 400, 54)
    # Linha 2: "< Menu"  e  "Sair" lado a lado
    btn_menu = (100, 428, 188, 52)
    btn_sair = (312, 428, 188, 52)

    while True:
        mouse = pygame.mouse.get_pos()
        redraw_window(win, board, label)

        overlay = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        overlay.fill((255, 228, 242, 195))
        win.blit(overlay, (0, 0))

        # card
        pygame.draw.rect(win, WHITE, (52, 185, 496, 310), border_radius=24)
        pygame.draw.rect(win, ROSE,  (52, 185, 496, 310), 3, border_radius=24)

        # mensagem diferenciada
        if ganhador == "EMPATE":
            msg_str, cor_msg = "EMPATE!", MAUVE
        elif ganhador == "X":
            msg_str, cor_msg = "VOCE GANHOU!", HOT_PINK
        else:
            msg_str, cor_msg = "IA GANHOU!", LAVENDER

        msg = font_big.render(msg_str, True, cor_msg)
        win.blit(msg, (WIN_W // 2 - msg.get_width() // 2, 218))

        hint = font_sub.render("O que deseja fazer?", True, MAUVE)
        win.blit(hint, (WIN_W // 2 - hint.get_width() // 2, 310))

        draw_button(win, "Jogar Novamente", btn_novo, BTN_EASY,   (68, 152, 103), mouse, font_btn)
        draw_button(win, "< Menu",          btn_menu, BTN_MENU_C, (90, 62, 152),  mouse, font_btn2)
        draw_button(win, "Sair",            btn_sair, BTN_HARD,   (172, 65, 112), mouse, font_btn2)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "sair"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:      return "novo"
                if event.key == pygame.K_m:      return "menu"
                if event.key == pygame.K_ESCAPE: return "menu"
                if event.key == pygame.K_q:      return "sair"
            if event.type == pygame.MOUSEBUTTONUP:
                nx, ny, nw, nh = btn_novo
                mx2, my2, mw2, mh2 = btn_menu
                sx, sy, sw, sh = btn_sair
                if nx  <= mouse[0] <= nx  + nw  and ny  <= mouse[1] <= ny  + nh:  return "novo"
                if mx2 <= mouse[0] <= mx2 + mw2 and my2 <= mouse[1] <= my2 + mh2: return "menu"
                if sx  <= mouse[0] <= sx  + sw  and sy  <= mouse[1] <= sy  + sh:  return "sair"


# ── Main loop ─────────────────────────────────────────────────────────────────
def main():
    win = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Jogo da Velha")

    while True:                                      # loop de seleção de dificuldade
        dificuldade, dificuldade_label = tela_selecao(win)
        if dificuldade is None:
            break

        jogar_de_novo = True
        while jogar_de_novo:                         # loop de replay na mesma dificuldade
            jogar_de_novo = False
            board = criar_board()
            voltar_menu = False

            redraw_window(win, board, dificuldade_label,
                          mouse_pos=pygame.mouse.get_pos(), show_menu_btn=True)
            pygame.display.update()

            jogador = 0
            ganhador = verifica_ganhador(board)

            while not ganhador:
                i = j = None
                print_board(board)

                if jogador == 0:
                    jogou = False
                    while not jogou:
                        mouse = pygame.mouse.get_pos()
                        redraw_window(win, board, dificuldade_label,
                                      mouse_pos=mouse, show_menu_btn=True)
                        pygame.display.update()

                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                pygame.quit()
                                return
                            if event.type == pygame.KEYDOWN:
                                if event.key == pygame.K_ESCAPE:
                                    voltar_menu = True
                                    jogou = True
                            elif event.type == pygame.MOUSEBUTTONUP:
                                pos = pygame.mouse.get_pos()
                                # botão "< Menu" no header
                                mx, my, mw, mh = MENU_BTN
                                if mx <= pos[0] <= mx + mw and my <= pos[1] <= my + mh:
                                    voltar_menu = True
                                    jogou = True
                                elif pos[1] >= BOARD_TOP:
                                    ci = int((pos[1] - BOARD_TOP) / CELL)
                                    cj = int(pos[0] / CELL)
                                    if 0 <= ci <= 2 and 0 <= cj <= 2:
                                        i, j = ci, cj
                                        jogou = True
                    if voltar_menu:
                        break
                else:
                    if dificuldade == 1:
                        movimentoIA_facil(board, jogador)
                        i = j = -1
                    elif dificuldade == 2:
                        movimentoIA_medio(board, jogador)
                        i = j = -1
                    else:
                        i, j = movimento_ia(board, jogador)

                if voltar_menu:
                    break

                if i == -1:
                    jogador = (jogador + 1) % 2
                elif i is not None and verica_movimento(board, i, j):
                    faz_movimento(board, i, j, jogador)
                    jogador = (jogador + 1) % 2

                ganhador = verifica_ganhador(board)
                redraw_window(win, board, dificuldade_label,
                              mouse_pos=pygame.mouse.get_pos(), show_menu_btn=True)
                pygame.display.update()

            if voltar_menu:
                break                                # sai do while jogar_de_novo → volta a tela_selecao

            resultado = tela_resultado(win, board, dificuldade_label, ganhador)
            if resultado == "novo":
                jogar_de_novo = True                 # replay na mesma dificuldade
            elif resultado == "menu":
                pass                                 # sai do while jogar_de_novo → volta a tela_selecao
            else:                                    # "sair"
                pygame.quit()
                return

    pygame.quit()


main()
