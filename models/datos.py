import csv
import os
import sqlite3
from datetime import datetime

DB = "/tmp/datos.db" if os.environ.get("VERCEL") else "datos.db"


def conectar():
    """Abre una conexión a la base de datos SQLite."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def crear_tablas_si_no_existen():
    """Crea las tablas movimientos y categorias si no existen, y carga el catálogo de categorías."""
    conn = conectar()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            valor INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            categoria TEXT NOT NULL,
            estado TEXT NOT NULL,
            fecha_creacion TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL
        )
    """)

    _insertar_categorias_predeterminadas(cur)
    conn.commit()
    conn.close()


def _insertar_categorias_predeterminadas(cur):
    """Inserta las categorías del catálogo solo si aún no existen."""
    categorias = [
        ("esenciales", "gasto"),
        ("disfrute", "gasto"),
        ("ahorro", "gasto"),
        ("colchón", "gasto"),
        ("renta fija", "gasto"),
        ("renta variable", "gasto"),
        ("imprevistos", "gasto"),
    ]
    for nombre, tipo in categorias:
        cur.execute(
            "INSERT OR IGNORE INTO categorias (nombre, tipo) VALUES (?, ?)",
            (nombre, tipo),
        )


def insertar_movimiento(fecha, descripcion, valor, tipo, categoria, estado):
    """Guarda un movimiento y devuelve su id."""
    conn = conectar()
    cur = conn.cursor()
    fecha_creacion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        """
        INSERT INTO movimientos (fecha, descripcion, valor, tipo, categoria, estado, fecha_creacion)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (fecha, descripcion, valor, tipo, categoria, estado, fecha_creacion),
    )
    conn.commit()
    movimiento_id = cur.lastrowid
    conn.close()
    return movimiento_id


def listar_movimientos(mes=None):
    """Devuelve los movimientos del mes (YYYY-MM) o todos si mes es None."""
    conn = conectar()
    cur = conn.cursor()
    if mes:
        cur.execute(
            """
            SELECT id, fecha, descripcion, valor, tipo, categoria, estado, fecha_creacion
            FROM movimientos
            WHERE substr(fecha, 1, 7) = ?
            ORDER BY fecha DESC, fecha_creacion DESC
            """,
            (mes,),
        )
    else:
        cur.execute(
            """
            SELECT id, fecha, descripcion, valor, tipo, categoria, estado, fecha_creacion
            FROM movimientos
            ORDER BY fecha DESC, fecha_creacion DESC
            """
        )
    filas = cur.fetchall()
    conn.close()
    return [dict(fila) for fila in filas]


def obtener_categorias():
    """Devuelve todas las categorías del catálogo."""
    conn = conectar()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, tipo FROM categorias ORDER BY nombre")
    filas = cur.fetchall()
    conn.close()
    return [dict(fila) for fila in filas]


def insertar_categoria(nombre, tipo):
    """Inserta una categoría y devuelve su id (0 si ya existía)."""
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        "INSERT OR IGNORE INTO categorias (nombre, tipo) VALUES (?, ?)",
        (nombre, tipo),
    )
    conn.commit()
    categoria_id = cur.lastrowid
    conn.close()
    return categoria_id


def _parse_valor(texto):
    """Convierte una cadena de valor a entero (pesos sin centavos)."""
    texto = texto.strip().replace("$", "").replace(" ", "")
    if texto == "":
        return None
    negativo = texto.startswith("-")
    if negativo:
        texto = texto[1:]
    elif texto.startswith("+"):
        texto = texto[1:]
    # Formato colombiano: 1.000,50 -> 1000.50 ; 1.000 -> 1000
    if "," in texto:
        entero, decimales = texto.split(",", 1)
        entero = entero.replace(".", "")
        texto = entero + "." + decimales
    else:
        texto = texto.replace(".", "")
    try:
        valor = int(float(texto))
    except ValueError:
        return None
    return -valor if negativo else valor


def importar_csv(ruta_archivo):
    """Importa movimientos desde un CSV (separador ;, columnas fecha, descripcion, valor, saldo).

    Determina el tipo por el signo del valor: negativo = gasto, positivo = ingreso.
    Inserta cada movimiento con estado "por_clasificar" y categoría vacía.
    Devuelve (importados: int, errores: lista de mensajes).
    """
    errores = []
    importados = 0
    columnas_requeridas = ["fecha", "descripcion", "valor", "saldo"]

    try:
        with open(ruta_archivo, newline="", encoding="utf-8-sig") as archivo:
            lector = csv.reader(archivo, delimiter=";")
            filas = list(lector)
    except FileNotFoundError:
        return 0, ["No se encontró el archivo."]
    except UnicodeDecodeError:
        try:
            with open(ruta_archivo, newline="", encoding="latin-1") as archivo:
                lector = csv.reader(archivo, delimiter=";")
                filas = list(lector)
        except Exception as exc:
            return 0, [f"No se pudo leer el archivo: {exc}"]
    except Exception as exc:
        return 0, [f"No se pudo leer el archivo: {exc}"]

    if not filas:
        return 0, ["El archivo está vacío."]

    cabecera = [celda.strip().lower() for celda in filas[0]]
    faltantes = [c for c in columnas_requeridas if c not in cabecera]
    if faltantes:
        return 0, ["Faltan columnas requeridas: " + ", ".join(faltantes)]

    indice = {nombre: i for i, nombre in enumerate(cabecera)}

    for numero, fila in enumerate(filas[1:], start=2):
        if not fila or all(celda.strip() == "" for celda in fila):
            continue
        try:
            fecha = fila[indice["fecha"]].strip()
            descripcion = fila[indice["descripcion"]].strip()
            valor = _parse_valor(fila[indice["valor"]])
            saldo = fila[indice["saldo"]].strip()
        except IndexError:
            errores.append(f"Fila {numero}: faltan datos.")
            continue
        if not fecha or not descripcion:
            errores.append(f"Fila {numero}: fecha y descripción son obligatorias.")
            continue
        if valor is None:
            errores.append(f"Fila {numero}: valor inválido.")
            continue
        tipo = "gasto" if valor < 0 else "ingreso"
        insertar_movimiento(fecha, descripcion, abs(valor), tipo, "", "por_clasificar")
        importados += 1

    return importados, errores


def asignar_categoria(id_movimiento, categoria):
    """Asigna categoría a un movimiento por_clasificar y lo pasa a clasificado.

    Devuelve True si se actualizó, False si no existía o ya estaba clasificado.
    """
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE movimientos
        SET categoria = ?, estado = 'clasificado'
        WHERE id = ? AND estado = 'por_clasificar'
        """,
        (categoria, id_movimiento),
    )
    conn.commit()
    actualizado = cur.rowcount > 0
    conn.close()
    return actualizado


def listar_por_clasificar():
    """Devuelve los movimientos con estado por_clasificar."""
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, fecha, descripcion, valor, tipo, categoria, estado, fecha_creacion
        FROM movimientos
        WHERE estado = 'por_clasificar'
        ORDER BY fecha DESC, fecha_creacion DESC
        """
    )
    filas = cur.fetchall()
    conn.close()
    return [dict(fila) for fila in filas]


def _mes_actual():
    """Devuelve el mes actual en formato YYYY-MM."""
    return datetime.now().strftime("%Y-%m")


def obtener_totales_mes():
    """Devuelve los totales del mes actual.

    Usa el campo tipo y ABS(valor), así el resultado es correcto aunque el valor
    se guarde con o sin signo. Los movimientos por_clasificar cuentan en ingresos
    y gastos; además se devuelve su monto aparte en "por_clasificar".

    Ejemplo: {"mes": "2026-12", "ingresos": 2500000, "gastos": 1700000, "por_clasificar": 100000}
    """
    mes = _mes_actual()
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN tipo = 'ingreso' THEN ABS(valor) ELSE 0 END), 0) AS ingresos,
            COALESCE(SUM(CASE WHEN tipo = 'gasto' THEN ABS(valor) ELSE 0 END), 0) AS gastos,
            COALESCE(SUM(CASE WHEN estado = 'por_clasificar' THEN ABS(valor) ELSE 0 END), 0) AS por_clasificar
        FROM movimientos
        WHERE substr(fecha, 1, 7) = ?
        """,
        (mes,),
    )
    fila = cur.fetchone()
    conn.close()
    return {
        "mes": mes,
        "ingresos": int(fila["ingresos"]),
        "gastos": int(fila["gastos"]),
        "por_clasificar": int(fila["por_clasificar"]),
    }


def obtener_montos_por_categoria_mes():
    """Devuelve el monto de cada categoría del catálogo en el mes actual.

    Solo cuenta movimientos clasificados. Suma ABS(valor) sin importar el tipo.
    Incluye todas las categorías del catálogo, aunque su monto sea 0.

    Ejemplo: [{"categoria": "ahorro", "monto": 300000}, {"categoria": "colchón", "monto": 0}, ...]
    """
    mes = _mes_actual()
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT c.nombre AS categoria,
               COALESCE(SUM(ABS(m.valor)), 0) AS monto
        FROM categorias c
        LEFT JOIN movimientos m
               ON m.categoria = c.nombre
              AND m.estado = 'clasificado'
              AND substr(m.fecha, 1, 7) = ?
        GROUP BY c.id, c.nombre
        ORDER BY c.id
        """,
        (mes,),
    )
    filas = cur.fetchall()
    conn.close()
    return [{"categoria": fila["categoria"], "monto": int(fila["monto"])} for fila in filas]


def obtener_total_colchon_mes():
    """Devuelve el total ahorrado en la categoría colchón en el mes actual (entero).

    Solo cuenta movimientos clasificados y suma ABS(valor).

    Ejemplo: 600000
    """
    mes = _mes_actual()
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT COALESCE(SUM(ABS(valor)), 0) AS total
        FROM movimientos
        WHERE categoria = 'colchón'
          AND estado = 'clasificado'
          AND substr(fecha, 1, 7) = ?
        """,
        (mes,),
    )
    fila = cur.fetchone()
    conn.close()
    return int(fila["total"])
