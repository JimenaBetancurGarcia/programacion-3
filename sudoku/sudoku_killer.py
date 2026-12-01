DIGITOS = set(range(1, 10))

def crear_unidades():
    """Crea las 9 filas, 9 columnas y 9 regiones de 3x3."""
    unidades = []

    # Filas
    for f in range(9):
        unidades.append([(f, c) for c in range(9)])

    # Columnas
    for c in range(9):
        unidades.append([(f, c) for f in range(9)])

    # Cuadros 3x3
    for inicio_f in range(0, 9, 3):
        for inicio_c in range(0, 9, 3):
            unidad = []
            for f in range(inicio_f, inicio_f + 3):
                for c in range(inicio_c, inicio_c + 3):
                    unidad.append((f, c))
            unidades.append(unidad)

    return unidades


UNIDADES = crear_unidades()


def crear_vecinos():
    """Las casillas que comparten fila, columna o cuadro."""
    vecinos = {}
    for f in range(9):
        for c in range(9):
            casilla = (f, c)
            conjunto = set()
            for unidad in UNIDADES:
                if casilla in unidad:
                    conjunto.update(unidad)
            conjunto.discard(casilla)
            vecinos[casilla] = conjunto
    return vecinos


VECINOS = crear_vecinos()


class SudokuKillerCSP:
    def __init__(self, jaulas):
        """
        jaulas: lista de tuplas con esta forma:
        (suma_objetivo, [(fila, columna), ...])

        Las filas y columnas se numeran desde 0 hasta 8.
        Cada casilla debe pertenecer exactamente a una jaula.
        """
        self.jaulas = jaulas
        self.jaulas_por_casilla = {}
        self.validar_jaulas()

    def validar_jaulas(self):
        ocupadas = set()

        for suma, casillas in self.jaulas:
            if not casillas:
                raise ValueError("Hay una jaula sin casillas.")
            if suma < 1 or suma > 45:
                raise ValueError("La suma de una jaula debe estar entre 1 y 45.")

            for casilla in casillas:
                f, c = casilla
                if not (0 <= f < 9 and 0 <= c < 9):
                    raise ValueError(f"Coordenada fuera del tablero: {casilla}")
                if casilla in ocupadas:
                    raise ValueError(f"La casilla {casilla} aparece en mas de una jaula.")
                ocupadas.add(casilla)
                self.jaulas_por_casilla[casilla] = (suma, casillas)

        if len(ocupadas) != 81:
            faltantes = 81 - len(ocupadas)
            raise ValueError(
                f"Faltan {faltantes} casillas por asignar a una jaula. "
                "Todas las 81 casillas deben estar cubiertas."
            )

    def crear_dominios(self):
        """Al inicio, cada casilla puede tomar valores del 1 al 9."""
        return {(f, c): set(DIGITOS) for f in range(9) for c in range(9)}

    def combinaciones_jaula(self, suma, cantidad):
       
        resultados = []

        def generar(actual, disponibles, suma_restante):
            if len(actual) == cantidad:
                if suma_restante == 0:
                    resultados.append(tuple(actual))
                return

            faltan = cantidad - len(actual)
            if suma_restante <= 0:
                return

            # Podas: suma minima y maxima que aun se podria alcanzar.
            menores = sorted(disponibles)
            if len(menores) < faltan:
                return
            minimo = sum(menores[:faltan])
            maximo = sum(menores[-faltan:])
            if suma_restante < minimo or suma_restante > maximo:
                return

            for valor in sorted(disponibles):
                if valor <= suma_restante:
                    generar(
                        actual + [valor],
                        disponibles - {valor},
                        suma_restante - valor
                    )

        generar([], set(DIGITOS), suma)
        return resultados

   def revisar_jaula(self, dominios, suma, casillas):
        """Filtra dominios usando las combinaciones validas de la jaula.

        Retorna None si hay contradiccion, True si algun dominio cambio
        y False si no hubo cambios.
        """
        combinaciones = self.combinaciones_jaula(suma, len(casillas))
        validas = []

        for combinacion in combinaciones:
            sirve = True
            for indice, casilla in enumerate(casillas):
                if combinacion[indice] not in dominios[casilla]:
                    sirve = False
                    break
            if sirve:
                validas.append(combinacion)

        if not validas:
            return None

        cambio = False
        for indice, casilla in enumerate(casillas):
            valores_posibles = {combinacion[indice] for combinacion in validas}
            nuevo_dominio = dominios[casilla] & valores_posibles
            if not nuevo_dominio:
                return None
            if nuevo_dominio != dominios[casilla]:
                dominios[casilla] = nuevo_dominio
                cambio = True

        return cambio
       
    def consistencia_global(self, dominios):
      
        cambio = True

        while cambio:
            cambio = False

            # Restricciones de fila, columna y cuadro.
            for unidad in UNIDADES:
                valores_fijos = [
                    next(iter(dominios[casilla]))
                    for casilla in unidad
                    if len(dominios[casilla]) == 1
                ]

                if len(valores_fijos) != len(set(valores_fijos)):
                    return False

                for casilla in unidad:
                    if len(dominios[casilla]) > 1:
                        nuevo = dominios[casilla] - set(valores_fijos)
                        if not nuevo:
                            return False
                        if nuevo != dominios[casilla]:
                            dominios[casilla] = nuevo
                            cambio = True

            # Restricciones de las jaulas.
            for suma, casillas in self.jaulas:
                resultado = self.revisar_jaula(dominios, suma, casillas)
                if resultado is False:
                    return False
                if resultado:
                    cambio = True

        return True

    def seleccionar_variable(self, dominios):
        """MRV: elige la casilla no resuelta con el dominio mas pequeno."""
        pendientes = [
            casilla for casilla in dominios
            if len(dominios[casilla]) > 1
        ]
        if not pendientes:
            return None
        return min(pendientes, key=lambda casilla: len(dominios[casilla]))

    def ordenar_valores_lcv(self, casilla, dominios):
        """LCV: prueba primero el valor que elimina menos opciones a sus vecinos."""
        return sorted(
            dominios[casilla],
            key=lambda valor: sum(
                valor in dominios[vecino]
                for vecino in VECINOS[casilla]
            )
        )

    def es_solucion(self, dominios):
        return all(len(dominio) == 1 for dominio in dominios.values())

    def backtracking(self, dominios):
        """Busca una solucion mediante busqueda recursiva."""
        if not self.consistencia_global(dominios):
            return None

        if self.es_solucion(dominios):
            return dominios

        variable = self.seleccionar_variable(dominios)

        for valor in self.ordenar_valores_lcv(variable, dominios):
            nuevos_dominios = {
                casilla: set(valores)
                for casilla, valores in dominios.items()
            }
            nuevos_dominios[variable] = {valor}

            resultado = self.backtracking(nuevos_dominios)
            if resultado is not None:
                return resultado

        return None

    def resolver(self):
        dominios = self.crear_dominios()
        return self.backtracking(dominios)

    @staticmethod
    def mostrar_tablero(resultado):
        if resultado is None:
            print("No se encontro una solucion.")
            return

        print("\nSudoku resuelto:\n")
        for f in range(9):
            if f in (3,  6):
                print("------+-------+------")
            fila = []
            for c in range(9):
                valor = next(iter(resultado[(f, c)]))
                fila.append(str(valor))
                if c in (2, 5):
                    fila.append("|")
            print(" ".join(fila))
