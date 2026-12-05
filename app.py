"""App Flask de finanzas personales.

Crea la app en la variable `app`, registra los controladores y crea las
tablas de la base de datos al arrancar.
"""

from flask import Flask

from models.datos import crear_tablas_si_no_existen
from controllers.controlador_movimientos import movimientos_bp
from controllers.controlador_inicio import inicio_bp

app = Flask(__name__)
app.secret_key = "finanzas-personales-dev"

crear_tablas_si_no_existen()

app.register_blueprint(movimientos_bp)
app.register_blueprint(inicio_bp)


if __name__ == "__main__":
    app.run(debug=True)
