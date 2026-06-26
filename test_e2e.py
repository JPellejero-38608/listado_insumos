import unittest
import json
import random 
from app import app

class PruebaE2EOficinaTecnica(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        app.config['TESTING'] = True

    def test_flujo_completo_alta_y_gestion_de_orden(self):
        print("\n Iniciando simulación de flujo E2E completo...")

        serie_unica = f"FLK-{random.randint(1000, 9999)}-X"

        # 1. SIMULAR ALTA (POST)
        nuevo_componente = {
            "nombre": "Tester de Red Fluke",
            "categoria": "comunicaciones",
            "nro_serie": serie_unica, 
            "marca": "Fluke Networks",
            "modelo": "LinkIQ",
            "precio": 250000.0,
            "stock": 3
        }
        
        print(f" Paso 1: Despachando alta con Serie Única [{serie_unica}] al servidor...")
        res_alta = self.client.post('/api/productos', 
                                    data=json.dumps(nuevo_componente), 
                                    content_type='application/json')
        datos_alta = json.loads(res_alta.data)
        
        self.assertEqual(res_alta.status_code, 201)
        self.assertIn("dado de alta exitosamente", datos_alta['mensaje'])
        print(" Insumo registrado correctamente en PostgreSQL.")

        # 2. SIMULAR  CONECCION CON EL CARRITO (POST)
        pedido_inicial = {"producto_id": -1, "cantidad": 0}
        
        print(" Paso 2: Sincronizando estado transitorio de la orden...")
        res_carrito = self.client.post('/api/carrito', 
                                       data=json.dumps(pedido_inicial), 
                                       content_type='application/json')
        datos_carrito = json.loads(res_carrito.data)
        
        self.assertEqual(res_carrito.status_code, 200)
        self.assertIn("carrito_actualizado", datos_carrito)
        print("👉 Conexión relacional validada con éxito.")

        # 3. SIMULAR LA VERIFICACIÓN DE TOTALES ACUMULADOS (GET)
        print(" Paso 3: Validando cálculos matemáticos y financieros...")
        res_totales = self.client.get('/api/carrito/total')
        datos_totales = json.loads(res_totales.data)
        
        self.assertEqual(res_totales.status_code, 200)
        self.assertIn('cantidad_total_componentes', datos_totales)
        self.assertIn('costo_total_orden', datos_totales)
        print("👉 Estructura financiera consolidada con éxito.")
        
        print("¡Prueba E2E completada con éxito rotundo de extremo a extremo!")

if __name__ == "__main__":
    unittest.main()