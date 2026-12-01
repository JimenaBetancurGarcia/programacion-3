from sudoku_killer import SudokuKillerCSP

JAULAS = [
    # EJEMPLOS DE FORMATO:
    # (resultado esperado, [ lista de coordenadas ])
    # (3, [(0, 0), (0, 1)]),
    # (15, [(0, 2), (1, 2), (1, 3)]),
]

def main():
    print("===================================")
    print("       SUDOKU KILLER - CSP")
    print("===================================")

    if not JAULAS:
        print("\nPrimero debes ingresar las jaulas del Sudoku en la lista JAULAS.")
        print("Consulta los comentarios de este archivo para ver el formato.")
        return

    try:
        problema = SudokuKillerCSP(JAULAS)
        print("\nResolviendo...")
        resultado = problema.resolver()
        problema.mostrar_tablero(resultado)

    except ValueError as error:
        print("\nError en los datos del Sudoku:")
        print(error)


if __name__ == "__main__":
    main()
