## Documentación de la API (OpenAPI / Swagger)

Para dar cumplimiento formal a los requerimientos de documentación técnica y facilitar la legibilidad del contrato de interfaz, el repositorio incluye el archivo **`openapi.yaml`**. Este archivo describe detalladamente cada recurso, los parámetros esperados, las estructuras de los objetos JSON y los códigos de estado HTTP de respuesta (`200 OK`, `201 Created`, `400 Bad Request`, `404 Not Found`, `500 Internal Error`).

### Visualización Interactiva de la API
Para explorar la documentación de forma interactiva y gráfica:
1. Copie el contenido completo del archivo `openapi.yaml`.
2. Ingrese al editor oficial en la nube: [editor.swagger.io](https://editor.swagger.io/).
3. Pegue el contenido en el panel izquierdo. El editor renderizará automáticamente a la derecha una interfaz web interactiva donde podrá auditar la estructura y funcionamiento de los endpoints.

### Resumen de Endpoints Disponibles
* `GET /`: Comprobación rápida de estado y conectividad del servidor backend.
* `GET /api/productos`: Recupera el catálogo completo de hardware y componentes de red ordenados por ID de forma ascendente.
* `POST /api/productos`: Da de alta un nuevo insumo o equipo en el pañol. Valida la obligatoriedad de los parámetros y la unicidad del número de serie.
* `POST /api/carrito`: Agrega un componente a la orden de retiro decrementando sincrónicamente sus existencias físicas en el inventario. Si el `producto_id` provisto es `-1`, el endpoint funciona en modo de sincronización pasiva, retornando el estado actual del carrito para inicializar la UI sin alterar stocks.
* `GET /api/carrito/total`: Consulta asíncrona de los totales acumulados (cantidad total de componentes asignados y costo financiero total de la orden actualizados en tiempo real).
* `DELETE /api/carrito/<int:producto_id>`: Elimina un componente específico de la orden de retiro y restituye de manera automática las unidades reservadas directamente al stock del producto en el pañol.

---

## Dificultades Encontradas y Soluciones Implementadas

Durante el ciclo de desarrollo del sistema, se presentaron tres desafíos técnicos de alta complejidad que fueron resueltos mediante la aplicación de buenas prácticas de ingeniería de software:

### 1. Descuento, Restauración Sincrónica y Transaccionalidad de Stock Físico
* **Dificultad:** Al agregar o remover artículos de la orden de retiro, se requería que el stock disponible en la tabla `productos` se actualizara en perfecta sincronía con la tabla `carrito`. Un error en medio de la transacción podía dejar el inventario físico desfasado de la realidad operativa.
* **Solución:** Se diseñó una lógica transaccional estricta en el backend utilizando las capacidades ACID de PostgreSQL. Cada operación encadena consultas correlativas (un `INSERT` o `DELETE` en el carrito seguido inmediatamente por un `UPDATE` matemático en el stock). La confirmación en la base de datos se ejecuta únicamente al finalizar todo el bloque mediante un `conexion.commit()`. Si alguna validación falla (ej. stock insuficiente), la base de datos mantiene su estado original intacto. Adicionalmente, en el frontend, se encadenaron las promesas de JavaScript para obligar a redibujar ambas grillas en paralelo ante cada acción.

### 2. Bloqueo de Seguridad por Políticas de Origen Cruzado (CORS)
* **Dificultad:** Al intentar comunicar el Frontend (ejecutado en el puerto local de Live Server `5500`) con el Backend (ejecutado en el puerto de Flask `5000`), el navegador web bloqueaba las peticiones por seguridad debido a políticas del mismo origen, impidiendo el intercambio asíncrono de datos JSON.
* **Solución:** Se integró la extensión `flask_cors` en el servidor Flask. Se configuraron cabeceras explícitas mediante `CORS(app)` que autorizan los orígenes del cliente de forma controlada, permitiendo el flujo normal de datos y peticiones síncronas/asíncronas bajo políticas seguras de red.

### 3. Restricciones de Unicidad en Entornos de Pruebas de Persistencia
* **Dificultad:** Al automatizar el flujo de extremo a extremo en `test_e2e.py`, las ejecuciones consecutivas de la suite de pruebas fallaban con un Error 500 debido a que el robot intentaba registrar siempre el mismo componente de prueba ("Tester de Red Fluke") con el mismo número de serie fijo, violando la restricción de clave única (`UNIQUE`) impuesta en la columna `nro_serie` de PostgreSQL.
* **Solución:** Se modificó la suite de pruebas `test_e2e.py` incorporando el módulo `random` de Python. Ahora, el script genera dinámicamente un string único de número de serie combinando prefijos fijos con valores numéricos aleatorios generados en tiempo de ejecución (ej. `FLK-4821-X`). Esto permite que las pruebas de persistencia corran de manera limpia infinitas veces consecutivas, arrojando siempre resultados exitosos de consistencia y comunicación sin intervención manual.