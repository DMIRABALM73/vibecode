"""Reglas y validaciones del negocio - Historias 1, 2 y 3.

Solo contiene las validaciones y el cálculo del tipo de movimiento.
No accede a la base de datos; eso lo hace models/datos.py.
"""


def validar_movimiento(fecha, descripcion, valor, categoria):
    """Valida los datos de un movimiento antes de guardarlo.

    Devuelve una tupla (valido: bool, mensaje_error: str o None).

    Reglas (criterio 1.2):
      - El valor no puede estar vacio.
      - El valor debe ser un numero valido.
      - El valor no puede ser cero.

    Nota: el valor negativo se acepta y se interpreta como gasto, porque el
    tipo se deriva del signo del valor (ver determinar_tipo). Esta decision
    se toma para que el registro de gastos sea posible, tal como indica la
    decision 2 de PLAN.md y el criterio 1.3 de SPEC.md.
    """
    if not fecha or not str(fecha).strip():
        return False, "La fecha es obligatoria."
    if not descripcion or not str(descripcion).strip():
        return False, "La descripcion es obligatoria."
    if valor is None or str(valor).strip() == "":
        return False, "El valor es obligatorio."
    try:
        valor_numero = float(valor)
    except (TypeError, ValueError):
        return False, "El valor no es un numero valido."
    if valor_numero == 0:
        return False, "El valor debe ser distinto de cero."
    if not categoria or not str(categoria).strip():
        return False, "La categoria es obligatoria."
    return True, None


def determinar_tipo(valor):
    """Devuelve "ingreso" si el valor es positivo, "gasto" si es negativo.

    El tipo se deriva exclusivamente del signo del valor (criterio 1.3 y
    decision 2 de PLAN.md). No se le pregunta al usuario.
    """
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return "gasto"
    if numero > 0:
        return "ingreso"
    return "gasto"


COLUMNAS_REQUERIDAS_CSV = ["fecha", "descripcion", "valor", "saldo"]
SEPARADOR_CSV = ";"


def validar_csv(columnas, separador):
    """Valida que el CSV tenga las columnas requeridas y use separador punto y coma.

    Devuelve una tupla (valido: bool, mensaje_error: str o None).

    Reglas (criterio 2.2):
      - Las columnas requeridas (fecha, descripcion, valor, saldo) deben estar presentes.
      - El separador debe ser punto y coma (;).
    """
    if separador != SEPARADOR_CSV:
        return False, "El archivo debe usar punto y coma (;) como separador."
    columnas_limpias = [str(c).strip().lower() for c in columnas]
    faltantes = [c for c in COLUMNAS_REQUERIDAS_CSV if c not in columnas_limpias]
    if faltantes:
        return False, "Faltan columnas requeridas: " + ", ".join(faltantes)
    return True, None


# ---------------------------------------------------------------------------
# Historia 3: resumen del mes, regla 50/30/20 y colchon (criterios 3.1-3.3)
# ---------------------------------------------------------------------------

LIMITE_ESENCIALES = 50   # % maximo del ingreso (NEGOCIO.md regla 2)
LIMITE_DISFRUTE = 30     # % maximo del ingreso (NEGOCIO.md regla 3)
MINIMO_AHORRO_INVERSION = 20  # % minimo del ingreso (NEGOCIO.md regla 4)
MESES_COLCHON_META = 3   # meses de gastos esenciales (NEGOCIO.md regla 5)
CATEGORIAS_INVERSION = ["renta fija", "renta variable"]


def porcentaje_exacto(monto, ingresos):
    """Devuelve monto / ingresos * 100 sin redondear, o None si no hay ingresos."""
    if not ingresos or ingresos <= 0:
        return None
    return monto * 100 / ingresos


def redondear_porcentaje(porcentaje):
    """Redondea a un decimal para mostrar. None se devuelve igual."""
    if porcentaje is None:
        return None
    return round(porcentaje, 1)


def calcular_saldo(ingresos, gastos):
    """Saldo del mes: ingresos menos gastos (NEGOCIO.md seccion 4)."""
    return ingresos - gastos


def semaforo_esenciales(porcentaje):
    """Verde si esenciales no superan el 50 % del ingreso; rojo si lo superan.

    Devuelve None si no hay ingresos (no se puede evaluar).
    """
    if porcentaje is None:
        return None
    return "verde" if porcentaje <= LIMITE_ESENCIALES else "rojo"


def semaforo_disfrute(porcentaje):
    """Verde si disfrute no supera el 30 % del ingreso; rojo si lo supera."""
    if porcentaje is None:
        return None
    return "verde" if porcentaje <= LIMITE_DISFRUTE else "rojo"


def semaforo_ahorro(porcentaje_ahorro_inversion):
    """Verde si ahorro mas inversion es al menos el 20 % del ingreso; rojo si no.

    Recibe el porcentaje de ahorro + renta fija + renta variable.
    """
    if porcentaje_ahorro_inversion is None:
        return None
    return "verde" if porcentaje_ahorro_inversion >= MINIMO_AHORRO_INVERSION else "rojo"


def calcular_colchon(total_colchon, esenciales):
    """Avance del colchon de emergencia.

    - meta_3_meses: gastos esenciales x 3.
    - meses_cubiertos: total del colchon / gastos esenciales (1 decimal).
      None si los esenciales son 0.
    - falta_para_3_meses: lo que falta para la meta, nunca negativo.
    """
    meta = esenciales * MESES_COLCHON_META
    if esenciales > 0:
        meses = round(total_colchon / esenciales, 1)
    else:
        meses = None
    return {
        "total": total_colchon,
        "esenciales": esenciales,
        "meta_3_meses": meta,
        "meses_cubiertos": meses,
        "falta_para_3_meses": max(0, meta - total_colchon),
    }


def calcular_resumen_mes(totales, montos_categorias, total_colchon):
    """Arma el resumen del mes para la pagina de inicio.

    Parametros (vienen de models/datos.py, ya en pesos enteros):
      totales: {"mes", "ingresos", "gastos", "por_clasificar"}
      montos_categorias: [{"categoria": str, "monto": int}, ...]
      total_colchon: int

    Devuelve un dict con:
      mes, ingresos, gastos, saldo, por_clasificar,
      categorias: lista de {categoria, monto, porcentaje, semaforo}
        (semaforo solo en esenciales, disfrute y ahorro; en las demas es None),
      ahorro_inversion: {monto, porcentaje, semaforo},
      colchon: {total, esenciales, meta_3_meses, meses_cubiertos, falta_para_3_meses}
    """
    ingresos = totales["ingresos"]
    gastos = totales["gastos"]
    montos = {fila["categoria"]: fila["monto"] for fila in montos_categorias}

    esenciales = montos.get("esenciales", 0)
    inversion_total = (
        montos.get("ahorro", 0)
        + sum(montos.get(nombre, 0) for nombre in CATEGORIAS_INVERSION)
    )
    pct_ahorro_inversion = porcentaje_exacto(inversion_total, ingresos)

    categorias = []
    for fila in montos_categorias:
        nombre = fila["categoria"]
        monto = fila["monto"]
        pct = porcentaje_exacto(monto, ingresos)
        if nombre == "esenciales":
            semaforo = semaforo_esenciales(pct)
        elif nombre == "disfrute":
            semaforo = semaforo_disfrute(pct)
        elif nombre == "ahorro":
            # La regla 50/30/20 mide ahorro + inversion, no solo ahorro.
            semaforo = semaforo_ahorro(pct_ahorro_inversion)
        else:
            semaforo = None
        categorias.append({
            "categoria": nombre,
            "monto": monto,
            "porcentaje": redondear_porcentaje(pct),
            "semaforo": semaforo,
        })

    return {
        "mes": totales["mes"],
        "ingresos": ingresos,
        "gastos": gastos,
        "saldo": calcular_saldo(ingresos, gastos),
        "por_clasificar": totales["por_clasificar"],
        "categorias": categorias,
        "ahorro_inversion": {
            "monto": inversion_total,
            "porcentaje": redondear_porcentaje(pct_ahorro_inversion),
            "semaforo": semaforo_ahorro(pct_ahorro_inversion),
        },
        "colchon": calcular_colchon(total_colchon, esenciales),
    }
