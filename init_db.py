import psycopg2

def inicializar_base_datos():
    try:
        # 1. Conexión inicial al motor PostgreSQL 
        conexion_servidor = psycopg2.connect(
            host="localhost",
            user="postgres",
            password="J4v13r",
            port="5432"
        )
        conexion_servidor.autocommit = True
        cursor_servidor = conexion_servidor.cursor()

        # Comprobamos base de datos 
        cursor_servidor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'oficina_tecnica_db'")
        if not cursor_servidor.fetchone():
            cursor_servidor.execute("CREATE DATABASE oficina_tecnica_db")
            print("¡Base de datos 'oficina_tecnica_db' creada con éxito!")
        
        cursor_servidor.close()
        conexion_servidor.close()

        # 2. Conexión directa a la base de datos 
        conexion = psycopg2.connect(
            host="localhost",
            database="oficina_tecnica_db",
            user="postgres",
            password="J4v13r", 
            port="5432"
        )
        cursor = conexion.cursor()

        # 3. Crear tabla de PRODUCTOS 
        # Usamos SERIAL para que el ID autoincremental 
        # Líneas para limpiar las tablas anteriores y recargar todo de cero
        cursor.execute("DROP TABLE IF EXISTS carrito CASCADE")
        cursor.execute("DROP TABLE IF EXISTS productos CASCADE")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id SERIAL PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                categoria VARCHAR(50) NOT NULL,
                nro_serie VARCHAR(50) NOT NULL UNIQUE,
                marca VARCHAR(50) NOT NULL,
                modelo VARCHAR(50) NOT NULL,
                precio NUMERIC(10, 2) NOT NULL,
                stock INTEGER NOT NULL
            )
        ''')

        # 4. Crear tabla de CARRITO 
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS carrito (
                id SERIAL PRIMARY KEY,
                producto_id INTEGER NOT NULL,
                nombre VARCHAR(100) NOT NULL,
                categoria VARCHAR(50) NOT NULL,
                precio_unitario NUMERIC(10, 2) NOT NULL,
                cantidad INTEGER NOT NULL,
                FOREIGN KEY (producto_id) REFERENCES productos (id) ON DELETE CASCADE
            )
        ''')

        # 5. Insertar los productos iniciales obligatorios
        cursor.execute('SELECT COUNT(*) FROM productos')
        if cursor.fetchone()[0] == 0:
            productos_iniciales = [
            
                ("Camara Domo IP 4MP", "CCTV", "HKV-987234-X", "Hikvision", "DS-2CD1143G0", 45000.0, 15),
                ("Grabador NVR 8 Canales", "CCTV", "HKV-112233-N", "Hikvision", "DS-7608NI-K1", 135000.0, 8),
                ("Switch Administrable de 24 Bocas", "informatica", "c-2563-30", "gigabit", "PNET-24ETM", 108000.0, 10),
                ("Disco Duro SkyHawk 4TB (CCTV/Server)", "informatica", "ST-4000VX013", "Seagate", "SkyHawk v26", 95000.0, 12),
                ("Router de Red LAN/WAN", "comunicaciones", "r-1234-56", "cisco", "ISR 4451", 250000.0, 5),
                ("Access Point Corporativo Wi-Fi 6", "comunicaciones", "U6-PLUS-US", "Ubiquiti", "UniFi U6+", 115000.0, 7)
            ]
            
            
        
            cursor.executemany('''
                INSERT INTO productos (nombre, categoria, nro_serie, marca, modelo, precio, stock)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', productos_iniciales)
            print("¡Catálogo inicial de hardware insertado con éxito!")

        conexion.commit()
        cursor.close()
        conexion.close()
        print("¡Base de datos en PostgreSQL inicializada de forma completa y segura!")

    except Exception as error:
        print(f"Error al conectar o inicializar PostgreSQL: {error}")

if __name__ == '__main__':
    inicializar_base_datos()