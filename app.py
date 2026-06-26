from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # comunicación con Frontend 

# ---CONEXIÓN A POSTGRESQL ---
def obtener_conexion_db():
    """utilizando diccionarios"""
    conexion = psycopg2.connect(
        host="localhost",
        database="oficina_tecnica_db",
        user="postgres",
        password="J4v13r",  
        port="5432"
    )
    return conexion

# ---COMPROBACIÓN DEL SERVIDOR ---
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "online",
        "mensaje": "control de Stock"
    }), 200

# ---LISTAR CATÁLOGO (GET) ---
@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    try:
        conexion = obtener_conexion_db()
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT id, nombre, categoria, nro_serie, marca, modelo, CAST(precio AS FLOAT) as precio, stock 
            FROM productos 
            ORDER BY id ASC
        """)
        productos_db = cursor.fetchall()
        
        cursor.close()
        conexion.close()
        return jsonify(productos_db), 200
        
    except Exception as e:
        return jsonify({"error": f"Error al consultar catálogo: {str(e)}"}), 500

# --- AGREGAR COMPONENTE Y DESCONTAR STOCK (POST) ---
@app.route('/api/carrito', methods=['POST'])
def agregar_al_carrito():
    try:
        datos = request.get_json()
        id_solicitado = datos.get('producto_id')
        cantidad_solicitada = datos.get('cantidad')
        
        # Validación del Frontend 
        if id_solicitado == -1 or id_solicitado is None:
            conexion = obtener_conexion_db()
            cursor = conexion.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT id, producto_id, nombre, categoria, CAST(precio_unitario AS FLOAT) as precio_unitario, cantidad FROM carrito")
            estado_carrito = cursor.fetchall()
            cursor.close()
            conexion.close()
            return jsonify({"carrito_actualizado": estado_carrito}), 200
            
        conexion = obtener_conexion_db()
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        
        # 1. Validar componente 
        cursor.execute("SELECT * FROM productos WHERE id = %s", (id_solicitado,))
        producto = cursor.fetchone()
        
        if not producto:
            cursor.close()
            conexion.close()
            return jsonify({"error": "El componente solicitado no existe en el inventario"}), 404
            
        # 2. Validar stock
        if cantidad_solicitada > producto['stock']:
            cursor.close()
            conexion.close()
            return jsonify({"error": f"Stock insuficiente en pañol. Unidades disponibles: {producto['stock']}"}), 400
            
        # 3. agregar al 'carrito'
        cursor.execute("""
            INSERT INTO carrito (producto_id, nombre, categoria, precio_unitario, cantidad)
            VALUES (%s, %s, %s, %s, %s)
        """, (producto['id'], producto['nombre'], producto['categoria'], producto['precio'], cantidad_solicitada))
        
        # 4. Descontar  unidades del stock 
        cursor.execute("""
            UPDATE productos 
            SET stock = stock - %s 
            WHERE id = %s
        """, (cantidad_solicitada, producto['id']))
        
        # 5. estado del carrito modificado 
        cursor.execute("SELECT id, producto_id, nombre, categoria, CAST(precio_unitario AS FLOAT) as precio_unitario, cantidad FROM carrito")
        estado_carrito = cursor.fetchall()
        
        conexion.commit() 
        cursor.close()
        conexion.close()
        
        return jsonify({
            "mensaje": "Componente asignado y stock actualizado en pañol con éxito",
            "carrito_actualizado": estado_carrito
        }), 201
        
    except Exception as e:
        return jsonify({"error": f"Error al procesar la asignación: {str(e)}"}), 500

# --- ENDPOINT 4: OBTENER TOTALES ACUMULADOS DE LA ORDEN (GET) ---
@app.route('/api/carrito/total', methods=['GET'])
def obtener_total_carrito():
    try:
        conexion = obtener_conexion_db()
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT 
                COALESCE(SUM(cantidad), 0) as cantidad_total_componentes,
                COALESCE(CAST(SUM(precio_unitario * cantidad) AS FLOAT), 0.0) as costo_total_orden
            FROM carrito
        """)
        totales = cursor.fetchone()
        
        cursor.close()
        conexion.close()
        return jsonify(totales), 200
        
    except Exception as e:
        return jsonify({"error": f"Error al calcular totales: {str(e)}"}), 500

# --- ENDPOINT 5: ELIMINAR COMPONENTE Y RESTAURAR STOCK (DELETE) ---
@app.route('/api/carrito/<int:producto_id>', methods=['DELETE'])
def eliminar_del_carrito(producto_id):
    try:
        conexion = obtener_conexion_db()
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        
        # 1. Comprobar componente 
        cursor.execute("SELECT * FROM carrito WHERE producto_id = %s", (producto_id,))
        item = cursor.fetchone()
        
        if not item:
            cursor.close()
            conexion.close()
            return jsonify({"error": "El componente no se encuentra en la orden de retiro"}), 404
            
        # 2. Devolvemos las unidades reservadas al stock original 
        cursor.execute("""
            UPDATE productos 
            SET stock = stock + %s 
            WHERE id = %s
        """, (item['cantidad'], producto_id))
        
        # 3. Eliminar el registro en la tabla del carrito
        cursor.execute("DELETE FROM carrito WHERE producto_id = %s", (producto_id,))
        
        # 4. Recuperar la lista 
        cursor.execute("SELECT id, producto_id, nombre, categoria, CAST(precio_unitario AS FLOAT) as precio_unitario, cantidad FROM carrito")
        estado_carrito = cursor.fetchall()
        
        conexion.commit()
        cursor.close()
        conexion.close()
        
        return jsonify({
            "mensaje": "Componente eliminado de la orden ",
            "carrito_actualizado": estado_carrito
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Error al eliminar componente: {str(e)}"}), 500
# --- ENDPOINT 6: DAR DE ALTA UN NUEVO PRODUCTO (POST) ---
@app.route('/api/productos', methods=['POST'])
def agregar_nuevo_producto():
    try:
        datos = request.get_json()
        
        nombre = datos.get('nombre')
        categoria = datos.get('categoria')
        nro_serie = datos.get('nro_serie')
        marca = datos.get('marca')
        modelo = datos.get('modelo')
        precio = datos.get('precio')
        stock = datos.get('stock')
        
        # Validamos los campos obligatorios
        if not all([nombre, categoria, nro_serie, marca, modelo, precio is not None, stock is not None]):
            return jsonify({"error": "Todos los campos son obligatorios para dar de alta un producto"}), 400
            
        conexion = obtener_conexion_db()
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        
        # Insertamos el nuevo insumo en la base de datos
        cursor.execute("""
            INSERT INTO productos (nombre, categoria, nro_serie, marca, modelo, precio, stock)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
        """, (nombre, categoria, nro_serie, marca, modelo, float(precio), int(stock)))
        
        nuevo_id = cursor.fetchone()['id']
        conexion.commit()
        
        cursor.close()
        conexion.close()
        
        return jsonify({
            "mensaje": f"Producto '{nombre}' dado de alta exitosamente en el pañol con ID {nuevo_id}."
        }), 201
        
    except Exception as e:
        return jsonify({"error": f"Error al dar de alta el producto: {str(e)}"}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)