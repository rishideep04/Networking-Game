import socket as soc
import threading

HEADER = 64
PORT = 6969
SERVER = soc.gethostbyname(soc.gethostname())
FORMAT = 'utf-8'

# Constants and storage for managing clients and games
ADDR = (SERVER, PORT)
server = soc.socket(soc.AF_INET, soc.SOCK_STREAM)
server.bind(ADDR)

client_queue = []  # Temporary queue to store clients until paired
games = {}  # Stores active game threads and their connections


def handle_game(player1, player2):
    """Handles communication between two players in a game."""
    print(f"[GAME STARTED] {player1[1]} vs {player2[1]}")

    # Assign 'X' and 'O' to the two players
    send(player1[0], 'X')
    send(player2[0], 'O')

    players = [player1, player2]  # List of (conn, addr) pairs

    try:
        while True:
            for player in players:
                conn, addr = player
                msg_length = conn.recv(HEADER).decode(FORMAT)

                if msg_length:
                    msg_length = int(msg_length)
                    msg = conn.recv(msg_length).decode(FORMAT)

                    print(f'[{addr}] {msg}')

                    # Send the message to the other player
                    other_conn = players[1] if player == players[0] else players[0]
                    send(other_conn[0], msg)
    except:
        print(f"[GAME END] {player1[1]} vs {player2[1]} - One player disconnected")
        player1[0].close()
        player2[0].close()


def handle_client(conn, addr):
    """Adds clients to the queue and starts a game if two are available."""
    print(f"[NEW CONNECTION] {addr} connected")
    client_queue.append((conn, addr))

    if len(client_queue) >= 2:
        # Pair the first two clients and remove them from the queue
        player1 = client_queue.pop(0)
        player2 = client_queue.pop(0)

        # Start a new game thread for these two players
        game_thread = threading.Thread(target=handle_game, args=(player1, player2))
        game_thread.start()
        games[(player1[1], player2[1])] = game_thread  # Store the game


def send(conn, msg):
    """Encodes and sends a message to the client."""
    if isinstance(msg, str):
        msg = msg.encode(FORMAT)

    msg_len = len(msg)
    send_length = str(msg_len).encode(FORMAT)
    send_length += b' ' * (HEADER - len(send_length))

    conn.send(send_length)
    conn.send(msg)


def start():
    """Starts the server and listens for new connections."""
    server.listen()
    print(f'[LISTENING] Server is listening on {SERVER}')

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()


print('[STARTING] the game server')
start()
