import time
import random
import flet as ft

from pyswip import Prolog


# -------- Constantes y variables --------

# Instancia de conexión con Prolog
prolog: Prolog

# Tablero de juego (matriz de 0s y 1s)
game_board: list[list[int]]

# Colores para los botones
COLOR_OFF = "#404040"  # Color de fondo gris oscuro
COLOR_ON = "#30E730"   # Color de fondo verde

solution_mode = False
solution_sequence = []
current_step = 0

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


# ------- Programa Principal --------


def main(page: ft.Page):
    global prolog, game_board

    # Configuración de la página
    page.title = "Luces Fuera - Juego"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    page.window_width = 500
    page.window_height = 600

    # Agregar AppBar
    page.appbar = ft.AppBar(
        title=ft.Text("Luces Fuera - Juego", size=20),
        center_title=True,
        bgcolor=ft.Colors.LIGHT_GREEN_50
    )

    # Establecer semilla basada en el tiempo actual
    random.seed(time.time())

    # Tamaño del tablero
    N = 3

    # Generar un tablero de juego aleatorio
    game_board = generate_board(N)

    # Inicializar Prolog y cargar el archivo de reglas
    prolog = Prolog()
    prolog.consult("solver.pl")

    # Texto para mensajes
    message_text = ft.Text("", size=14, text_align=ft.TextAlign.CENTER)

    # Botón de resolver
    solve_button = ft.ElevatedButton(
        "Ver solución",
        width=150,
        height=50,
    )

    # Botón de reiniciar
    reset_button = ft.ElevatedButton(
        "Reiniciar",
        width=150,
        height=50,
    )

    # Diccionario para almacenar referencias a los botones del tablero
    board_buttons = {}

    def update_gui():
        """Actualiza la interfaz gráfica según el estado actual del tablero de juego."""
        for r in range(N):
            for c in range(N):
                color = COLOR_ON if game_board[r][c] == 1 else COLOR_OFF
                board_buttons[(r, c)].bgcolor = color
        page.update()

    def on_cell_click(e, r, c):
        """Maneja el evento de clic en una celda del tablero."""
        global solution_mode, current_step
        
        # Si estamos en modo solución, validar que sea la celda correcta
        if solution_mode:
            expected_r, expected_c = solution_sequence[current_step]
            
            if (r, c) != (expected_r, expected_c):
                # Celda incorrecta, mostrar mensaje
                message_text.value = f"Debes presionar la celda {current_step + 1}. Intenta de nuevo."
                page.update()
                return
            
            # Celda correcta, quitar resaltado actual
            board_buttons[(r, c)].border = None
            
            # Actualizar el estado del tablero
            press_cell(r, c)
            update_gui()
            
            # Marcar la celda completada con un check
            board_buttons[(r, c)].content = ft.Text(
                "✓", 
                size=50, 
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.GREEN_400
            )
            
            current_step += 1
            
            # Verificar si quedan más pasos
            if current_step < len(solution_sequence):
                # Resaltar la siguiente celda
                next_r, next_c = solution_sequence[current_step]
                board_buttons[(next_r, next_c)].border = ft.border.all(4, ft.Colors.YELLOW)
                message_text.value = f"¡Correcto! Ahora presiona la celda {current_step + 1}/{len(solution_sequence)}."
            else:
                # Solución completada
                solution_mode = False
                message_text.value = "¡Felicidades! Has completado la solución."
                solve_button.disabled = True

                # Bloquear todos los botones del tablero
                for btn in board_buttons.values():
                    btn.disabled = True

            page.update()
        else:
            # Modo normal de juego
            press_cell(r, c)
            update_gui()

            # Verificar si el juego ha sido resuelto
            if is_solved():
                message_text.value = "¡Felicidades! Has resuelto el tablero."
                solve_button.disabled = True

                # Bloquear todos los botones del tablero
                for btn in board_buttons.values():
                    btn.disabled = True

                page.update()

    def on_solve_click(e):
        """Maneja el evento de clic en el botón de resolver."""
        global solution_mode, solution_sequence, current_step
        
        message_text.value = "Buscando solución..."
        page.update()

        # Obtener la solución desde Prolog
        solution = solve_board()
        if solution:
            solution_mode = True
            solution_sequence = solution
            current_step = 0
            
            # Mostrar números en las celdas
            for i, (r, c) in enumerate(solution, 1):
                board_buttons[(r, c)].content = ft.Text(
                    str(i), 
                    size=40, 
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE
                )
            
            # Resaltar la primera celda a presionar
            if solution:
                r, c = solution[0]
                board_buttons[(r, c)].border = ft.border.all(4, ft.Colors.YELLOW)
            
            msg = f"Solución en {len(solution)} pasos. Presiona la celda resaltada ({current_step + 1}/{len(solution)})."
            solve_button.disabled = True
        else:
            msg = "No se encontró solución."

        message_text.value = msg
        page.update()

    def on_reset_click(e):
        """Maneja el evento de clic en el botón de reiniciar."""
        global game_board, solution_mode, solution_sequence, current_step
        
        game_board = generate_board(N)
        solve_button.disabled = False
        solution_mode = False
        solution_sequence = []
        current_step = 0
        
        # Limpiar todos los números y bordes de las celdas
        for r in range(N):
            for c in range(N):
                board_buttons[(r, c)].content = ft.Text("", color="white")
                board_buttons[(r, c)].border = None
        
        update_gui()

        # Desbloquear todos los botones del tablero
        for btn in board_buttons.values():
            btn.disabled = False

        message_text.value = "Tablero reiniciado."
        page.update()

    # Asignar eventos a los botones de control
    solve_button.on_click = on_solve_click
    reset_button.on_click = on_reset_click

    # Crear la cuadrícula de botones del tablero
    board_rows = []
    for r in range(N):
        row_buttons = []
        for c in range(N):
            color = COLOR_ON if game_board[r][c] == 1 else COLOR_OFF
            btn = ft.Container(
                content=ft.Text("", color="white"),
                bgcolor=color,
                width=120,
                height=120,
                border_radius=10,
                alignment=ft.alignment.center,
                on_click=lambda e, row=r, col=c: on_cell_click(e, row, col),
            )
            board_buttons[(r, c)] = btn
            row_buttons.append(btn)
        
        board_rows.append(
            ft.Row(
                row_buttons,
                spacing=10,
                alignment=ft.MainAxisAlignment.CENTER,
            )
        )

    # Layout de botones de control
    control_buttons = ft.Row(
        [solve_button, reset_button],
        spacing=20,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    # Layout final
    page.add(
        ft.Column(
            [
                ft.Container(height=10),
                *board_rows,
                ft.Container(height=20),
                control_buttons,
                ft.Container(height=10),
                message_text,
            ],
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )


if __name__ == "__main__":
    ft.app(target=main, view=ft.WEB_BROWSER)
