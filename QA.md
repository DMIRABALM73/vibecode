# QA: Historia 1 — Registro manual de ingreso o gasto

Revisión por lectura de código. No se editaron archivos. No se ejecutó la app ni el navegador. Se consultó datos.db en modo solo lectura.

## Archivos revisados
- SPEC.md, AGENTS.md, PLAN.md y NEGOCIO.md (solo búsquedas de la decisión 2 y de "negativo")
- app.py
- controllers/controlador_movimientos.py
- models/datos.py
- models/reglas.py
- templates/movimientos.html y templates/base.html
- static/estilos.css
- datos.db (solo lectura)

## Resultado por criterio

**1.1 — CUMPLE**
- Evidencia:
  - `controllers/controlador_movimientos.py`, POST `/movimientos` (`guardar_movimiento`, líneas 34–64). Si la validación pasa, llama a `datos.insertar_movimiento(..., "clasificado")` y redirige a la lista.
  - `models/datos.py`, `insertar_movimiento` (líneas 64–79) hace el INSERT y `commit`.
  - `templates/movimientos.html`, líneas 40–66: la tabla muestra solo los movimientos con `estado == "clasificado"`. Un movimiento manual entra con ese estado, así que aparece.
  - `datos.db` tiene movimientos manuales guardados (ids 8 y 9, "Prueba T8 frontend unico", estado clasificado).
- Observaciones: con valores positivos y enteros el flujo funciona. Con decimales el valor se trunca (ver defecto 2).
- Pasos en el navegador:
  1. Abrir http://localhost:5000/movimientos.
  2. Escribir fecha, descripción "Mercado de prueba", valor 50000 y elegir categoría "esenciales".
  3. Pulsar "Guardar movimiento". La página vuelve a /movimientos.
  4. Revisar que la tabla "Movimientos registrados" muestra la fila con fecha, descripción, $50000, tipo "gasto" y categoría "esenciales".
  5. Cerrar la app, volver a abrirla con `python app.py` y comprobar que la fila sigue ahí.

**1.2 — NO CUMPLE**
- Evidencia por parte del valor:
  - Vacío: `models/reglas.py`, `validar_movimiento`, línea 27, devuelve "El valor es obligatorio.". Además el input tiene `required` (`templates/movimientos.html`, línea 23). Con el navegador normal, el aviso que aparece es el nativo del navegador y el mensaje de la app no se ve. Cumple, con esta observación.
  - Cero: `reglas.py`, líneas 33–34, devuelve "El valor debe ser distinto de cero.". Cumple.
  - Negativo: `reglas.py`, líneas 18–21 (docstring) y 33–34. Solo rechaza el cero; el negativo pasa la validación. El controlador lo guarda con el signo (`controlador_movimientos.py`, líneas 59–63, `valor_entero = int(float(valor))`). Esto contradice SPEC 1.2, AGENTS "no guardar", PLAN.md T2 (que dice "no sea cero ni negativo") y NEGOCIO.md línea 17 ("No se aceptan montos nulos ni negativos").
- Pasos en el navegador:
  1. Ir a /movimientos.
  2. Dejar el valor vacío, elegir categoría y pulsar Guardar. Esperado: no se guarda. Se ve el aviso del navegador (cumple).
  3. Escribir 0 y pulsar Guardar. Esperado: aparece el mensaje rojo "El valor debe ser distinto de cero." y no se guarda. Cumple.
  4. Escribir -50000, elegir categoría y pulsar Guardar. Esperado: mensaje de error y no se guarda. Real: se guarda, y en la tabla aparece "$-50000" como gasto. **No cumple.**

**1.3 — CUMPLE (con observaciones)**
- Evidencia:
  - Las categorías del selector salen del catálogo: `datos.obtener_categorias()` (`models/datos.py`, líneas 109–116) y `templates/movimientos.html`, líneas 27–32.
  - El tipo sale del signo en `reglas.py`, `determinar_tipo` (líneas 40–52), y el controlador lo guarda (`controlador_movimientos.py`, línea 59).
  - Las siete categorías del catálogo están en `datos.py`, `_insertar_categorias_predeterminadas` (líneas 46–61). `datos.db` tiene las siete.
- Observaciones:
  - El servidor no comprueba que la categoría esté en el catálogo. `validar_movimiento` solo mira que no esté vacía (`reglas.py`, líneas 35–36). Un POST manipulado puede guardar cualquier texto.
  - Para valores negativos el tipo queda "gasto" (correcto por el signo), pero el valor queda negativo (ver 1.2).
- Pasos en el navegador:
  1. En /movimientos, escribir "Pago de prueba", valor 20000 y elegir "renta fija". Guardar.
  2. Ver que la fila muestra tipo "gasto" y categoría "renta fija".
  3. Repetir con valor 300000 y categoría "esenciales". Ver que la fila sale como "gasto" y sin error.
  4. Para comprobar tipo ingreso: escribir un valor positivo de ingreso (por ejemplo 2500000). Ver que el tipo sale "ingreso". Nota: el mismo código asigna "gasto" a valores negativos, lo que no tiene que ver con la prueba de ingreso.

## Reglas de AGENTS.md

- **Solo models/datos.py usa sqlite3 — CUMPLE.** La búsqueda de `sqlite3` en *.py y *.html da solo `models/datos.py` (líneas 2 y 10). Controladores y plantillas no lo usan.
- **Controladores sin SQL — CUMPLE.** La búsqueda de SELECT, INSERT, UPDATE, DELETE, execute y commit no encuentra nada en `controllers/`.
- **Controladores sin cálculos del negocio — NO CUMPLE (leve/medio).** En `controlador_movimientos.py`:
  - línea 60: `int(float(valor))` convierte y trunca el valor (regla de negocio sobre el monto).
  - líneas 99–107: el controlador detecta el separador del CSV y arma la lista de columnas. Esto duplica lo que ya hace `reglas.validar_csv`.
  - línea 158: valida que la categoría no esté vacía (la regla ya existe en reglas.py).
- **Plantillas sin cálculos — CUMPLE con observación.** No hay sumas, porcentajes ni fórmulas en `templates/`. Sí hay filtrado en la plantilla: `movimientos.html`, líneas 37–38, separa los movimientos con `selectattr` por estado. Esto es lógica de presentación, pero debería venir ya separada desde el controlador o las reglas.

## Resumen

- Criterios cumplen: **2** (1.1 y 1.3, este último con observaciones).
- Criterios no cumplen: **1** (1.2, por el valor negativo).
- Criterios que no se pueden comprobar solo leyendo el código: **0**. Todos se revisaron en el código; la comprobación final con clics queda para una persona.

## Defectos, del más grave al menos grave

1. **Valores negativos aceptados y guardados (1.2 NO CUMPLE).** `models/reglas.py` líneas 18–21 y 33–34; `controllers/controlador_movimientos.py` líneas 59–63. Contradice SPEC 1.2, PLAN.md T2 y NEGOCIO.md. Además queda la inconsistencia de que la importación CSV guarda `abs(valor)` (`models/datos.py` línea 212) y el registro manual guarda el signo. Esto rompe los cálculos de la historia 3.
2. **Los decimales se truncan en silencio.** `controllers/controlador_movimientos.py` línea 60: `int(float(valor))`. Un valor de 0,5 pasa la validación (`reglas.py` línea 33) y se guarda como 0, pero el movimiento tiene un tipo. Un valor de 1500,7 se guarda como 1500. La pregunta abierta 1 de SPEC no está resuelta y el código decide sin avisar.
3. **La categoría no se valida contra el catálogo en el servidor (1.3).** `models/reglas.py` líneas 35–36 solo revisan que no esté vacía. Un POST manipulado guarda cualquier texto como categoría.
4. **Lógica del negocio en el controlador.** `controllers/controlador_movimientos.py`: conversión y truncado del valor (línea 60), detección del separador y de las columnas del CSV (líneas 99–107), validación de categoría vacía (línea 158). Viola AGENTS "los cálculos y validaciones van en models/reglas.py".
5. **Lógica de filtrado en la plantilla.** `templates/movimientos.html` líneas 37–38 separan clasificados y por clasificar con `selectattr`. Viola de forma leve "las plantillas solo muestran lo que reciben".
6. **Aviso de campo vacío es nativo del navegador.** `templates/movimientos.html` línea 23 tiene `required`. El mensaje "El valor es obligatorio." de la app solo aparece si se salta la validación del navegador. El criterio se cumple, pero el usuario ve un mensaje distinto al de la app.
7. **Entradas no numéricas o extremas pueden causar error 500.** Un POST directo con valor "inf" pasa `float()` (`reglas.py` línea 30) y `int(float("inf"))` falla en `controlador_movimientos.py` línea 60. El navegador normal lo impide con `type="number"`, pero el servidor no lo controla.
8. **La fecha no se valida en el servidor.** `reglas.py` solo mira que no esté vacía. El formato YYYY-MM-DD solo lo garantiza el input `type="date"`.
9. **Datos de prueba en la base.** datos.db tiene movimientos duplicados de "Prueba T8 frontend" (ids 6–9). No es un defecto del código, pero ensucia el resumen futuro.
10. **Fuera de esta historia, anotado:** el enlace "Resumen del mes" de `templates/base.html` línea 14 apunta a "/", y app.py no tiene esa ruta todavía. Se verá al revisar la historia 3.
