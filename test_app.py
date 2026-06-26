import unittest
import json
from app import app

class TestAPIOficinaTecnica(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        app.config['TESTING'] = True

    def test_01_obtener_productos(self):
        
        respuesta = self.client.get('/api/productos')
        datos = json.loads(respuesta.data)
        
        self.assertEqual(respuesta.status_code, 200)
        self.assertIsInstance(datos, list)
        if len(datos) > 0:
            self.assertIn('nombre', datos[0])
            self.assertIn('stock', datos[0])
            self.assertIn('categoria', datos[0])

    def test_02_agregar_al_carrito_exito(self):
      
        pedido = {"producto_id": 1, "cantidad": 1}
        respuesta = self.client.post('/api/carrito', 
                                    data=json.dumps(pedido), 
                                    content_type='application/json')
        datos = json.loads(respuesta.data)
        
        self.assertEqual(respuesta.status_code, 201)
        self.assertIn("mensaje", datos)
        self.assertIn("carrito_actualizado", datos)

    def test_03_agregar_al_carrito_stock_insuficiente(self):
        
        pedido = {"producto_id": 1, "cantidad": 9999}
        respuesta = self.client.post('/api/carrito', 
                                    data=json.dumps(pedido), 
                                    content_type='application/json')
        datos = json.loads(respuesta.data)
        
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("error", datos)
        self.assertIn("Stock insuficiente", datos['error'])

if __name__ == '__main__':
    unittest.main()