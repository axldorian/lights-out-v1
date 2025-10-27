# Lights Out

Juego de rompecabezas "Luces Fuera" con interfaz gráfica y solucionador automático usando Prolog (Versión 1).

## Descripción

Lights Out es un juego de rompecabezas donde debes apagar/prender todas las luces del tablero. Al presionar una celda, esta y sus vecinas (arriba, abajo, izquierda, derecha) cambian de estado. El objetivo es poner todas las luces en verde.

## Requisitos

- Python >= 3.13
- uv (gestor de paquetes)
- SWI-Prolog (instalado en la máquina) >= 9.2.9

## Instalación

```bash
uv sync
```

## Uso

Ejecutar el juego para la versión con FreeSimpleGUI:

```bash
uv run python app.py
```

Ejecutar el juego para la versión con Flet (Web App):

```bash
uv run python app_v2.py
```

## Características

- Tablero de 3x3 generado aleatoriamente
- Interfaz gráfica con FreeSimpleGUI o Flet
- Solucionador automático implementado en Prolog
- Botón para ver la solución paso a paso
- Opción de reiniciar el juego

## Controles

- **Clic en celda**: Presiona la celda y alterna sus vecinas
- **Ver solución**: Muestra la secuencia de movimientos para resolver el tablero
- **Reiniciar**: Genera un nuevo tablero aleatorio
