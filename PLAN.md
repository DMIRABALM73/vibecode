# PLAN.md

Plan de construcción de la app de finanzas personales. Fuente de verdad: SPEC.md. No se agrega nada que no esté en SPEC.md.

## 1. Archivos

- app.py: crea la app de Flask en la variable `app` y registra los controladores.
- controllers/controlador_movimientos.py: rutas que reciben cada clic (formulario, importador CSV, asignar categoría, resumen). No lleva SQL.
- models/datos.py: tablas y consultas de SQLite. Es el único archivo que usa sqlite3. Crea datos.db sola al arrancar si no existe.
- models/reglas.py: cálculos y validaciones del negocio (valor, tipo por signo, totales, porcentajes, semáforo, colchón).
- templates/base.html: plantilla base del kit de diseño. Ya existe, no se reescribe.
- templates/index.html: resumen del mes en `/`. Extiende base.html.
- templates/movimientos.html: formulario, importador del extracto y lista de movimientos en `/movimientos`. Extiende base.html.
- static/estilos.css: apariencia. Ya existe, no se reescribe. Se ve bien en celular.
- requirements.txt: solo `flask`.
- datos.db: base de datos SQLite. Se crea sola al arrancar.

## 2. Datos

Tabla movimientos:
- id: entero, clave primaria.
- fecha: texto (YYYY-MM-DD).
- descripcion: texto.
- valor: entero (pesos colombianos, sin centavos).
- tipo: texto (ingreso o gasto).
- categoria: texto (una del catálogo: esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos).
- estado: texto (clasificado o por_clasificar).
- fecha_creacion: texto.

Ejemplo de movimiento: id=1, fecha="2026-10-03", descripcion="Arriendo apartamento", valor=1100000, tipo="gasto", categoria="esenciales", estado="clasificado", fecha_creacion="2026-10-03 08:00:00".

Tabla categorias:
- id: entero, clave primaria.
- nombre: texto (esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos).
- tipo: texto (ingreso o gasto).

Ejemplo de categoría: id=1, nombre="esenciales", tipo="gasto".

## 3. Tareas

Historia 1 — Registro manual de ingreso o gasto:
- [x] T1 (datos): models/datos.py — crear tablas movimientos y categorias; funciones para insertar movimiento y listar movimientos. Cumple criterios 1.1 y 1.3.
- [x] T2 (backend): models/reglas.py — validar que el valor no esté vacío, no sea cero ni negativo; determinar tipo ingreso o gasto por el signo del valor. Cumple criterios 1.2 y 1.3.
- [x] T3 (backend): app.py y controllers/controlador_movimientos.py — rutas GET y POST de /movimientos; guardar movimiento y mostrar la lista. Cumple criterios 1.1 y 1.2.
- [x] T4 (frontend): templates/movimientos.html — formulario de fecha, descripción, valor y categoría, y lista de movimientos. Cumple criterio 1.1.

Historia 2 — Importación de extracto CSV:
- [x] T5 (datos): models/datos.py — función para importar movimientos desde CSV con estado "por_clasificar"; función para asignar categoría a un movimiento "por_clasificar". Cumple criterios 2.1 y 2.3.
- [x] T6 (backend): models/reglas.py — validar columnas requeridas (fecha, descripcion, valor, saldo) y separador punto y coma; determinar tipo por signo del valor. Cumple criterio 2.2.
- [x] T7 (backend): app.py y controllers/controlador_movimientos.py — ruta para subir CSV y ruta para asignar categoría y guardar. Cumple criterios 2.1, 2.2 y 2.3.
- [x] T8 (frontend): templates/movimientos.html — importador de archivo CSV y lista con asignación de categoría a movimientos "por clasificar". Cumple criterios 2.1 y 2.3.

Historia 3 — Resumen del mes, regla 50/30/20 y colchón:
- [x] T9 (datos): models/datos.py — consultas de resumen del mes actual: totales de ingresos, gastos, monto por categoría y total del colchón. Cumple criterios 3.1 y 3.3.
- [x] T10 (backend): models/reglas.py — cálculos de saldo del mes, porcentaje por categoría, semáforo verde o rojo (esenciales, disfrute, ahorro), meses cubiertos del colchón y falta para 3 meses. Cumple criterios 3.1, 3.2 y 3.3.
- [x] T11 (backend): app.py y controllers/controlador_movimientos.py — ruta GET de `/` con el resumen del mes. Cumple criterios 3.1, 3.2 y 3.3.
- [x] T12 (frontend): templates/index.html — resumen del mes con totales, saldo, porcentaje por categoría con semáforo y avance del colchón. Cumple criterios 3.1, 3.2 y 3.3.

La historia 1 se construye y prueba sola (T1 a T4).

## 4. Decisiones

1. Solo models/datos.py usa sqlite3 y la base datos.db se crea sola al arrancar, respetando la regla de capas de AGENTS.md.
2. El tipo (ingreso o gasto) se deriva del signo del valor (positivo = ingreso, negativo = gasto), según la respuesta aprobada 3; no se añade columna ni se le pregunta al usuario.
3. El resumen y el semáforo se calculan solo con movimientos del mes actual (respuesta aprobada 2) y el semáforo solo evalúa esenciales, disfrute y ahorro (respuesta aprobada 4), sin meses anteriores ni otras categorías.

Fin del plan.

