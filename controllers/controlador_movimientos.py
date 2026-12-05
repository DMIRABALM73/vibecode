"""Controlador de movimientos - Historia 1.

Rutas:
  GET  /movimientos : muestra el formulario, las categorias y la lista de movimientos.
  POST /movimientos : valida, guarda el movimiento y redirige a la lista.
"""

import os
import tempfile

from flask import Blueprint, render_template, request, redirect, url_for

from models import reglas
from models import datos


movimientos_bp = Blueprint("movimientos", __name__)


@movimientos_bp.route("/movimientos", methods=["GET"])
def movimientos():
    """Muestra la pagina de movimientos con formulario, categorias y lista."""
    categorias = datos.obtener_categorias()
    lista = datos.listar_movimientos()
    return render_template(
        "movimientos.html",
        categorias=categorias,
        movimientos=lista,
        error=None,
        valores={},
    )


@movimientos_bp.route("/movimientos", methods=["POST"])
def guardar_movimiento():
    """Guarda un movimiento manual si pasa las validaciones del negocio."""
    fecha = request.form.get("fecha", "")
    descripcion = request.form.get("descripcion", "")
    valor = request.form.get("valor", "")
    categoria = request.form.get("categoria", "")

    valido, error = reglas.validar_movimiento(fecha, descripcion, valor, categoria)
    if not valido:
        categorias = datos.obtener_categorias()
        lista = datos.listar_movimientos()
        return render_template(
            "movimientos.html",
            categorias=categorias,
            movimientos=lista,
            error=error,
            valores={
                "fecha": fecha,
                "descripcion": descripcion,
                "valor": valor,
                "categoria": categoria,
            },
        )

    tipo = reglas.determinar_tipo(valor)
    valor_entero = int(float(valor))
    datos.insertar_movimiento(
        fecha, descripcion, valor_entero, tipo, categoria, "clasificado"
    )
    return redirect(url_for("movimientos.movimientos"))


@movimientos_bp.route("/movimientos/importar", methods=["POST"])
def importar_csv():
    """Importa movimientos desde un archivo CSV subido por el usuario.

    Valida columnas y separador (criterio 2.2), importa los movimientos con
    estado "por clasificar" y muestra el resultado en la pagina de movimientos.
    """
    archivo = request.files.get("archivo")
    if not archivo or archivo.filename == "":
        categorias = datos.obtener_categorias()
        lista = datos.listar_movimientos()
        return render_template(
            "movimientos.html",
            categorias=categorias,
            movimientos=lista,
            error="No se selecciono ningun archivo.",
            valores={},
        )

    # Leer la cabecera para validar columnas y separador antes de importar.
    contenido = archivo.read().decode("utf-8-sig")
    lineas = contenido.splitlines()
    if not lineas:
        categorias = datos.obtener_categorias()
        lista = datos.listar_movimientos()
        return render_template(
            "movimientos.html",
            categorias=categorias,
            movimientos=lista,
            error="El archivo esta vacio.",
            valores={},
        )
    primera_linea = lineas[0]
    if ";" in primera_linea:
        separador = ";"
        columnas = [c.strip().lower() for c in primera_linea.split(";")]
    else:
        separador = primera_linea
        columnas = []

    valido, mensaje_error = reglas.validar_csv(columnas, separador)
    if not valido:
        categorias = datos.obtener_categorias()
        lista = datos.listar_movimientos()
        return render_template(
            "movimientos.html",
            categorias=categorias,
            movimientos=lista,
            error=mensaje_error,
            valores={},
        )

    # Guardar el archivo subido en un archivo temporal para importarlo.
    ruta_temporal = None
    try:
        destino = tempfile.NamedTemporaryFile(
            delete=False, suffix=".csv"
        )
        archivo.seek(0)
        archivo.save(destino)
        ruta_temporal = destino.name
        destino.close()

        importados, errores = datos.importar_csv(ruta_temporal)

        if errores:
            mensaje = (
                f"Se importaron {importados} movimientos. "
                + "Errores: " + "; ".join(errores)
            )
        else:
            mensaje = f"Se importaron {importados} movimientos."
    finally:
        if ruta_temporal and os.path.exists(ruta_temporal):
            os.remove(ruta_temporal)

    categorias = datos.obtener_categorias()
    lista = datos.listar_movimientos()
    return render_template(
        "movimientos.html",
        categorias=categorias,
        movimientos=lista,
        mensaje_importacion=mensaje,
        valores={},
    )


@movimientos_bp.route("/movimientos/<int:id_movimiento>/categorizar", methods=["POST"])
def categorizar(id_movimiento):
    """Asigna una categoria a un movimiento por clasificar y redirige a la lista."""
    categoria = request.form.get("categoria", "")
    if not categoria or not str(categoria).strip():
        return redirect(url_for("movimientos.movimientos"))
    datos.asignar_categoria(id_movimiento, categoria)
    return redirect(url_for("movimientos.movimientos"))
