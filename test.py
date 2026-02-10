import pygame
import socket as soc
import threading
import ast

# Initialize pygame
pygame.init()

# Network constants
HEADER = 64
PORT = 6969
FORMAT = 'utf-8'
server = '192.168.133.4'  # Change to your server IP
ADDR = (server, PORT)

# Client socket Creation and Connection
client = soc.socket(soc.AF_INET, soc.SOCK_STREAM)
client.connect(ADDR)

# Constants
WIDTH, HEIGHT = 500, 600  # Increased height for score display
LINE_WIDTH = 5
GRID_COLOR = (50, 50, 50)
X_COLOR = (255, 50, 50)
O_COLOR = (50, 50, 255)
BG_COLOR = (240, 240, 240)
SCORE_BG_COLOR = (0, 0, 100)  # Darker background for score section
BUTTON_BG_COLOR = (100, 180, 255)
FONT = pygame.font.SysFont(None, 40)
BUTTON_FONT = pygame.font.SysFont(None, 30)
GRID_SIZE = 3
CELL_SIZE = WIDTH // GRID_SIZE
X_SCORE, O_SCORE = 0, 0
TURN = 0

# Player Choice
PLAYER_X = False
PLAYER_O = False

# Game variables
board = [['' for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
current_player = 'X'
game_over = False
winner = None
flag = 0


# set Player Choice
def set_Player(msg):
    global PLAYER_X, PLAYER_O, current_player
    if msg == 'X':
        PLAYER_X = True
        current_player = 'X'
    elif msg == 'O':
        PLAYER_O = True
        current_player = 'O'
    print(f'the current player {current_player}')


# Draw the grid lines
def draw_grid():
    screen.fill(BG_COLOR)
    for i in range(1, GRID_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (i * CELL_SIZE, 100), (i * CELL_SIZE, HEIGHT), LINE_WIDTH)
        pygame.draw.line(screen, GRID_COLOR, (0, i * CELL_SIZE + 100), (WIDTH, i * CELL_SIZE + 100), LINE_WIDTH)


# Draw X and O on the board
def draw_marks():
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            if board[row][col] == 'X':
                draw_x(row, col)
            elif board[row][col] == 'O':
                draw_o(row, col)


def draw_x(row, col):
    pygame.draw.line(screen, X_COLOR, (col * CELL_SIZE + 20, row * CELL_SIZE + 120),
                     (col * CELL_SIZE + CELL_SIZE - 20, row * CELL_SIZE + CELL_SIZE + 100 - 20), LINE_WIDTH)
    pygame.draw.line(screen, X_COLOR, (col * CELL_SIZE + 20, row * CELL_SIZE + CELL_SIZE + 100 - 20),
                     (col * CELL_SIZE + CELL_SIZE - 20, row * CELL_SIZE + 120), LINE_WIDTH)


def draw_o(row, col):
    pygame.draw.circle(screen, O_COLOR, (col * CELL_SIZE + CELL_SIZE // 2, row * CELL_SIZE + CELL_SIZE // 2 + 100),
                       CELL_SIZE // 2 - 20, LINE_WIDTH)


# Check for a winner
def check_winner():
    global winner, game_over, X_SCORE, O_SCORE
    if game_over:
        return  # Avoid score increment after the game ends
    # Check rows
    for row in range(GRID_SIZE):
        if board[row][0] == board[row][1] == board[row][2] != '':
            winner = board[row][0]
            game_over = True
            if winner == 'X':
                X_SCORE += 1
            else:
                O_SCORE += 1
            return
    # Check columns
    for col in range(GRID_SIZE):
        if board[0][col] == board[1][col] == board[2][col] != '':
            winner = board[0][col]
            game_over = True
            if winner == 'X':
                X_SCORE += 1
            else:
                O_SCORE += 1
            return
    # Check diagonals
    if board[0][0] == board[1][1] == board[2][2] != '':
        winner = board[0][0]
        game_over = True
        if winner == 'X':
            X_SCORE += 1
        else:
            O_SCORE += 1
        return
    if board[0][2] == board[1][1] == board[2][0] != '':
        winner = board[0][2]
        game_over = True
        if winner == 'X':
            X_SCORE += 1
        else:
            O_SCORE += 1
        return
    # Check for a draw
    if all(board[row][col] != '' for row in range(GRID_SIZE) for col in range(GRID_SIZE)):
        winner = 'Draw'
        game_over = True


# Reset the board for rematch or new game
def reset_board(new_game=False):
    global board,current_player,game_over,winner,TURN,X_SCORE,O_SCORE
    board = [['' for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    game_over = False
    winner = None
    if new_game:
        X_SCORE = 0
        O_SCORE = 0

    data_sender()


# Draw text on the screen
def draw_text(text, font, color, x, y):
    surface = font.render(text, True, color)
    rect = surface.get_rect(center=(x, y))
    screen.blit(surface, rect)


# Display the result
def display_result():
    if winner == 'Draw':
        draw_text("It's a Draw!", FONT, (0, 0, 0), WIDTH // 2, HEIGHT // 2 - 50)
    else:
        draw_text(f"{winner} Wins!", FONT, (0, 0, 0), WIDTH // 2, HEIGHT // 2 - 50)

    # Draw buttons for rematch and new game
    draw_button("Rematch", 100, 500, 100, 50)
    draw_button("New Game", 250, 500, 100, 50)


# Draw buttons
def draw_button(text, x, y, width,height):
    pygame.draw.rect(screen, BUTTON_BG_COLOR, (x, y, width, height), border_radius=10)
    draw_text(text, BUTTON_FONT, (255, 255, 255), x + width // 2, y + height // 2)


# Check for button clicks
def check_button_click(x, y):
    if 100 <= x <= 200 and 500 <= y <= 550:
        reset_board()  # Rematch
    elif 250 <= x <= 350 and 500 <= y <= 550:
        reset_board(new_game=True)  # New game


# Data sending function
def data_sender():
    global board
    data = str(board)
    data = data.encode(FORMAT)
    msg_len = len(data)
    send_length = str(msg_len).encode(FORMAT)
    send_length += b' ' * (HEADER - len(send_length))
    client.send(send_length)
    client.send(data)


# Data receiving function
def receiver():
    global board, TURN, flag
    while True:
        msg_length = client.recv(HEADER).decode(FORMAT)
        if msg_length:
            msg_length = int(msg_length)
            msg = client.recv(msg_length).decode(FORMAT)
            # Assign the player type
            if msg == 'X' or msg == 'O':
                set_Player(msg)
                flag = 1
            # Update the board
            try:
                data = ast.literal_eval(msg)
                if isinstance(data, list):
                    board = data
                    TURN += 1
            except:
                pass


# Main game loop
def game_loop():
    global TURN, game_over, board, screen
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tic-Tac-Toe")

    running = True
    while running:
        draw_grid()
        draw_marks()

        # Draw the scores at the top of the screen
        pygame.draw.rect(screen, SCORE_BG_COLOR, (0, 0, WIDTH, 100))
        draw_text(f"Player X: {X_SCORE}", FONT, X_COLOR, WIDTH // 4, 50)
        draw_text(f"Player O: {O_SCORE}", FONT, O_COLOR, 3 * WIDTH // 4, 50)

        if game_over:
            display_result()

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                mouseX, mouseY = event.pos
                if mouseY > 100:  # Ensure clicking is below the score area
                    clicked_row = (mouseY - 100) // CELL_SIZE
                    clicked_col = mouseX // CELL_SIZE

                    if board[clicked_row][clicked_col] == '' and (
                            (TURN % 2 == 0 and current_player == 'X') or (TURN % 2 != 0 and current_player == 'O')):
                        board[clicked_row][clicked_col] = current_player
                        check_winner()
                        data_sender()
                        TURN += 1
            elif game_over and event.type == pygame.MOUSEBUTTONDOWN:
                check_button_click(*event.pos)

        check_winner()

    pygame.quit()


# Start the client and game loop
def start_client():
    thread_receiver = threading.Thread(target=receiver)
    thread_receiver.start()
    game_loop()


# Start the game client
start_client()
