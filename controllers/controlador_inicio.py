"""Controlador de inicio - Historia 3.

Rutas:
  GET / : muestra el resumen del mes (totales, saldo, porcentajes con semaforo
          y avance del colchon). No lleva SQL ni calculos: los datos vienen de
          models/datos.py y los calculos de models/reglas.py.
"""

from flask import Blueprint, render_template

from models import reglas
from models import datos


inicio_bp = Blueprint("inicio", __name__)


@inicio_bp.route("/", methods=["GET"])
def inicio():
    """Muestra el resumen del mes actual.

    Pasa a index.html la variable `resumen` (dict, ver reglas.calcular_resumen_mes):
      resumen["mes"]            str   "YYYY-MM"
      resumen["ingresos"]       int
      resumen["gastos"]         int
      resumen["saldo"]          int   ingresos - gastos
      resumen["por_clasificar"] int
      resumen["categorias"]     list de 7 dicts {categoria, monto, porcentaje, semaforo}
                                porcentaje: float o None (None si no hay ingresos)
                                semaforo: "verde", "rojo" o None
      resumen["ahorro_inversion"] dict {monto, porcentaje, semaforo}
      resumen["colchon"]        dict {total, esenciales, meta_3_meses,
                                meses_cubiertos, falta_para_3_meses}
                                meses_cubiertos: float o None (None si esenciales = 0)
    """
    totales = datos.obtener_totales_mes()
    montos = datos.obtener_montos_por_categoria_mes()
    total_colchon = datos.obtener_total_colchon_mes()

    resumen = reglas.calcular_resumen_mes(totales, montos, total_colchon)
    return render_template("index.html", resumen=resumen)
