% Solucionador básico para Lights Out en un tablero de N x N

:- use_module(library(lists)).

% -------------------------

% Predicado principal para resolver el tablero
solve(Board, Moves) :-
	length(Board, N),							% Se obtiene el tamaño del tablero (N x N)
	all_positions(N, Positions),				% Genera todas las posiciones posibles en el tablero
	subsets(Moves, Positions),					% Selecciona un subconjunto de posiciones como movimientos
	apply_moves(Board, Moves, FinalBoard),		% Aplica los movimientos al tablero inicial
	is_solved(FinalBoard).						% Verifica si el tablero resultante está resuelto

% -------------------------

% Predicado que genera todas las posiciones posibles en el tablero
all_positions(N, Positions) :-
	N1 is N - 1,
	
	% Se guarda en 'Positions' todas las combinaciones de filas y columnas			
	findall((Row, Col), (between(0, N1, Row), between(0, N1, Col)), Positions).

% -------------------------

% Predicado que verifica si un tablero está resuelto (todas las celdas en 1)
is_solved(Board) :-
	flatten(Board, FlatBoard),					% Aplana el tablero 2D a 1D
	\+ member(0, FlatBoard).					% Verifica que no haya ningún 0 en el tablero (\+ significa negación)

% -------------------------

% Predicado que genera todos los subconjuntos de una lista (Set es la lista original)
subsets([], _).									% El conjunto vacío es subconjunto de cualquier conjunto
subsets([H|Ls], Set) :-
    select(H, Set, Rest),						% Selecciona un elemento H del conjunto Set y deja el resto en Rest
    subsets(Ls, Rest).							% Recursivamente encuentra subconjuntos en el resto

% -------------------------

% Predicado que aplica una lista de movimientos al tablero
apply_moves(Board, [], Board).					% Si no hay movimientos, el tablero permanece igual
apply_moves(Board, [(Row, Col)|Moves], FinalBoard) :-
	press(Board, Row, Col, NewBoard),			% Aplica el movimiento en (Row, Col)
	apply_moves(NewBoard, Moves, FinalBoard).	% Aplica los movimientos restantes

% Predicado que alterna una celda y sus vecinos en el tablero
press(Board, Row, Col, NewBoard) :-
	length(Board, N),							% Se obtiene el tamaño del tablero (N x N)
	flip_cell(Board, Row, Col, TB1),			% Se invierte la celda en (Row, Col)
	(Row > 0 -> 								% Si hay una fila arriba
		AboveRowIndex is Row - 1,
		flip_cell(TB1, AboveRowIndex, Col, TB2)
	; TB2 = TB1),
	(Row < N - 1 -> 							% Si hay una fila abajo
		BelowRowIndex is Row + 1,
		flip_cell(TB2, BelowRowIndex, Col, TB3)
	; TB3 = TB2),
	(Col > 0 -> 								% Si hay una columna a la izquierda
		LeftColIndex is Col - 1,
		flip_cell(TB3, Row, LeftColIndex, TB4)
	; TB4 = TB3),
	(Col < N - 1 -> 							% Si hay una columna a la derecha
		RightColIndex is Col + 1,
		flip_cell(TB4, Row, RightColIndex, NewBoard)
	; NewBoard = TB4).

% Predicado que invierte el estado de la celda en (Row, Col)
flip_cell(Board, Row, Col, NewBoard) :-
	nth0(Row, Board, CurrentRow),				% Obtiene la fila actual
	nth0(Col, CurrentRow, CurrentValue),		% Obtiene el valor actual de la celda
	NewValue is 1 - CurrentValue,				% Calcula el nuevo valor (0 -> 1, 1 -> 0)
	
	% Se reemplaza el nuevo valor
	replace(CurrentRow, Col, NewValue, NewRow),
	replace(Board, Row, NewRow, NewBoard).	

% Predicado para reemplazar un elemento en una lista (Row, )
replace([_|Ls], 0, NewValue, [NewValue|Ls]).  	% Reemplaza el valor en la posición 0
replace([H|Ls], P, NewValue, [H|Rs]) :-
	P > 0,										% P (posición) mayor que 0
	P1 is P - 1, 								% Decrementa P para la recursión
	replace(Ls, P1, NewValue, Rs).				% Se encuentra la posición del valor y reconstruye la lista