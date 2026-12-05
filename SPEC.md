# SPEC.md

## 1. Problema
Una persona que vive de su sueldo no sabe en qué se le va la plata ni si está ahorrando lo suficiente, y hoy lo lleva en la cabeza o en notas del celular. Necesita una app sencilla, de una sola persona y desde su computador, para registrar ingresos y gastos por categoría y ver cada mes si sus finanzas están sanas.

## 2. Usuarios
Una sola persona (el dueño de las finanzas personales) que usa la app desde su computador mediante el navegador en http://localhost:5000. No hay otros usuarios ni roles.

## 3. Historias de usuario
1. Como usuario quiero registrar un ingreso o gasto a mano con fecha, descripción, valor y categoría para llevar el control de mi plata del mes.
2. Como usuario quiero importar mi extracto bancario en CSV para que los movimientos queden registrados y queden por clasificar hasta asignarles categoría.
3. Como usuario quiero ver el resumen del mes con la regla 50/30/20 y el avance del colchón para saber si mis finanzas están sanas.

## 4. Criterios de aceptación

Historia 1 — Registro manual de ingreso o gasto:
- 1.1 CUANDO el usuario abre /movimientos, llena el formulario con fecha, descripción, valor y categoría válidos y lo envía EL SISTEMA DEBE guardar el movimiento y mostrarlo en la lista de movimientos.
- 1.2 SI el usuario deja el valor vacío o escribe un valor cero o negativo ENTONCES EL SISTEMA DEBE mostrar un mensaje de error y no guardar el movimiento.
- 1.3 CUANDO el usuario elige una categoría del catálogo (esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos) EL SISTEMA DEBE registrar el movimiento con esa categoría y el tipo ingreso o gasto según el signo del valor.

Historia 2 — Importación de extracto CSV:
- 2.1 CUANDO el usuario sube un archivo CSV con separador punto y coma y columnas fecha, descripcion, valor y saldo EL SISTEMA DEBE crear un movimiento por cada fila y dejar cada gasto importado con estado "por clasificar".
- 2.2 SI el archivo no tiene las columnas requeridas o no usa punto y coma como separador ENTONCES EL SISTEMA DEBE mostrar un mensaje de error y no importar ningún movimiento.
- 2.3 CUANDO el usuario asigna una categoría a un movimiento "por clasificar" y guarda EL SISTEMA DEBE quitarle el estado "por clasificar" y mostrar la categoría asignada en la lista.

Historia 3 — Resumen del mes, regla 50/30/20 y colchón:
- 3.1 CUANDO el usuario abre / EL SISTEMA DEBE mostrar el total de ingresos del mes, el total de gastos del mes, el saldo del mes (ingresos menos gastos) y el porcentaje de cada categoría frente al ingreso con un semáforo verde o rojo.
- 3.2 SI los gastos esenciales superan el 50 % del ingreso total del mes ENTONCES EL SISTEMA DEBE mostrar el semáforo de la categoría esenciales en rojo.
- 3.3 CUANDO hay movimientos de categoría colchón EL SISTEMA DEBE mostrar el total ahorrado en el colchón, cuántos meses de gastos esenciales cubre y cuánto falta para llegar a 3 meses.

## 5. Alcance
Entra en la versión 1:
- Registro manual de ingresos y gastos con fecha, descripción, valor y categoría.
- Importación de extracto bancario en CSV (separador punto y coma, columnas fecha, descripcion, valor, saldo), con gastos importados en estado "por clasificar".
- Catálogo de categorías: esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos.
- Página de inicio / con resumen del mes: totales, saldo, porcentaje por categoría con semáforo verde/rojo según la regla 50/30/20, y avance del colchón (meses cubiertos y falta para 3 meses).
- Página /movimientos con formulario, importador y lista de movimientos.
- Persistencia en SQLite (datos.db) que se crea sola al arrancar.

NO entra en la versión 1:
- Usuarios, contraseñas ni inicio de sesión.
- Conexión con bancos ni descarga automática de extractos.
- Alertas por correo o WhatsApp.
- Metas de ahorro personalizadas ni reportes anuales.
- Recomendaciones de inversión ni simulador de CDT.
- Pagos programados ni cobros recurrentes.
- Uso desde varios dispositivos ni sincronización.
- Manejo de plata real ni transferencias.
- IA.

## 6. Datos
Tabla movimientos:
- id: entero, clave primaria
- fecha: texto (YYYY-MM-DD)
- descripcion: texto
- valor: entero (monto sin centavos)
- tipo: texto (ingreso o gasto)
- categoria: texto (una del catálogo)
- estado: texto (clasificado o por_clasificar)
- fecha_creacion: texto

Tabla categorias:
- id: entero, clave primaria
- nombre: texto (esenciales, disfrute, ahorro, colchón, renta fija, renta variable, imprevistos)
- tipo: texto (ingreso o gasto)

## 7. Definición de terminado
- Todos los criterios de aceptación se cumplen y se comprueban haciendo clic en el navegador.
- Los datos siguen guardados al cerrar la app y volver a abrirla (persisten en datos.db).
- La app arranca sin errores con `python app.py` y se abre en http://localhost:5000.

## 8. Preguntas abiertas
1. ¿El valor se guarda como número entero en pesos colombianos sin centavos, o con decimales?
2. ¿El saldo del mes y el resumen se calculan solo con movimientos del mes actual o con todos los movimientos guardados?
3. Al importar el CSV, ¿cómo se determina si una fila es ingreso o gasto (por el signo del valor o por otra columna)?
4. ¿El semáforo verde/rojo se evalúa solo en esenciales, disfrute y ahorro, o también en colchón, rentas e imprevistos?
5. ¿El resumen de inicio muestra solo el mes actual o también permite ver meses anteriores?
