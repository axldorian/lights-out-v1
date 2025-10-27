import time
import random
import FreeSimpleGUI as sg

from pyswip import Prolog


# -------- Constantes y variables --------

# Instancia de conexión con Prolog
prolog: Prolog

# Tablero de juego (matriz de 0s y 1s)
game_board: list[list[int]]

# Colores para los botones
COLOR_OFF = ("white", "#404040")  # (Color de texto, Color de fondo)
COLOR_ON = ("black", "#30E730")  # (Color de texto, Color de fondo verde)


# --------- Funciones auxiliares ---------


def generate_board(n: int) -> list[list[int]]:
    """Genera un tablero de juego aleatorio de tamaño n x n.

    Params
    ------
    n : int
        Tamaño del tablero (n x n).

    Returns
    -------
    list[list[int]]
        Tablero de juego representado como una lista de listas.
    """
    return [[random.randint(0, 1) for _ in range(n)] for _ in range(n)]


def parse_cell(indexes: str) -> tuple[int, int]:
    """Convierte una cadena de la forma ',(i, j)' a una tupla (i, j) de enteros.

    Params
    ------
    indexes : str
        Cadena con los índices en formato ',(i, j)'.

    Returns
    -------
    tuple
        Tupla de enteros (i, j).

    """
    return tuple(map(int, indexes[1:].strip("()").split(",")))


def press_cell(r: int, c: int) -> None:
    """Simula presionar una celda en el tablero, actualizando el estado del mismo.

    Params
    ------
    r : int
        Fila de la celda a presionar.
    c : int
        Columna de la celda a presionar.
    """
    global game_board
    result = prolog.query(f"press({game_board}, {r}, {c}, NB)")
    solution = next(result)
    result.close()

    new_board = solution["NB"]
    game_board = new_board


def solve_board() -> list[tuple[int, int]]:
    """Resuelve el tablero utilizando Prolog y devuelve la lista de movimientos.

    Returns
    -------
    list[tuple[int, int]]
        Lista de movimientos necesarios para resolver el tablero.
    """
    result = prolog.query(f"solve({game_board}, M)")
    solution = next(result)
    result.close()
    return [parse_cell(cell) for cell in solution["M"]]


def is_solved() -> bool:
    """Verifica si el tablero está resuelto (todos los valores son 1).
    Esto mediante una consulta a Prolog.

    Returns
    -------
    bool
        True si el tablero está resuelto, False en caso contrario.
    """
    return bool(list(prolog.query(f"is_solved({game_board})")))


def update_gui(window: sg.Window) -> None:
    """Actualiza la interfaz gráfica según el estado actual del tablero de juego.

    Params
    ------
    window : sg.Window
        La ventana de la GUI a actualizar.
    """
    N = len(game_board)
    for r in range(N):
        for c in range(N):
            color = COLOR_ON if game_board[r][c] == 1 else COLOR_OFF
            window[(r, c)].update(button_color=color)


# ------- Programa Principal --------


def main():
    global prolog, game_board

    # Establecer tema con elementos más grandes
    sg.theme("LightGreen6")

    # Establecer semilla basada en el tiempo actual
    random.seed(time.time())

    # Tamaño del tablero
    N = 3

    # Generar un tablero de juego aleatorio
    game_board = generate_board(N)

    # Inicializar Prolog y cargar el archivo de reglas
    prolog = Prolog()
    prolog.consult("solver.pl")

    # --- 1. Definir el Layout de la Ventana ---

    # Cuadrícula de botones
    layout_board = [
        [
            sg.Button(
                size=(18, 9),
                key=(r, c),
                button_color=COLOR_OFF if game_board[r][c] == 0 else COLOR_ON,
            )
            for c in range(N)
        ]
        for r in range(N)
    ]

    # Botones de control
    layout_btns = [
        [
            sg.Button("Ver solución", key="-SOLVE-", size=(15, 2)),
            sg.Button("Reiniciar", key="-RESET-", size=(15, 2)),
        ],
        [sg.Text("", key="-MESSAGE-", size=(70, 2))],  # Un área para mostrar mensajes
    ]

    # Layout final
    layout = layout_board + layout_btns
    window = sg.Window("Luces Fuera - Juego", layout)

    # --- 2. Bucle de Eventos de la GUI ---
    while True:
        event, _ = window.read()  # Espera a que el usuario haga algo

        # Ventana cerrada
        if event == sg.WINDOW_CLOSED:
            break

        # Evento: El usuario hizo clic en un botón del tablero
        if isinstance(event, tuple):
            r, c = event  # La 'key' es la tupla (r, c)

            # Actualizar el estado del tablero
            press_cell(r, c)
            update_gui(window)

            # Verificar si el juego ha sido resuelto
            if is_solved():
                msg = "¡Felicidades! Has resuelto el tablero."
                window["-MESSAGE-"].update(msg)
                window["-SOLVE-"].update(disabled=True)

        # Evento: El usuario hizo clic en "Resolver"
        if event == "-SOLVE-":
            window["-MESSAGE-"].update("Buscando solución...")
            window.refresh()

            # Obtener la solución desde Prolog
            solution = solve_board()
            if solution:
                msg = "Solución: " + " -> ".join(
                    str(tuple(c + 1 for c in move))
                    for move in solution
                )
            else:
                msg = "No se encontró solución."

            window["-MESSAGE-"].update(msg)

        # Evento: Clic en "Reiniciar"
        if event == "-RESET-":
            game_board = generate_board(N)
            window["-SOLVE-"].update(disabled=False)
            update_gui(window)
            window["-MESSAGE-"].update("Tablero reiniciado.")

    window.close()


if __name__ == "__main__":
    main()
