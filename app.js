// URL Base de nuestra API en Flask
const URL_API = "http://127.0.0.1:5000/api";

//cargar HTML 
document.addEventListener("DOMContentLoaded", () => {
    cargarCatologoProductos();
    cargarCarritoYTotales();
});

// --- FUNCION 1: TRAER PRODUCTOS DE POSTGRESQL Y DIBUJARLOS ---
function cargarCatologoProductos() {
    fetch(`${URL_API}/productos`)
        .then(respuesta => respuesta.json())
        .then(productos => {
            const tbody = document.getElementById("tabla-productos");
            tbody.innerHTML = ""; // Limpiamos la tabla 

            productos.forEach(p => {
                const fila = document.createElement("tr");
                fila.innerHTML = `
                    <td><strong>${p.id}</strong></td>
                    <td>${p.nombre} <br><small style="color:#64748b">${p.marca} - Mod: ${p.modelo}</small></td>
                    <td><span style="text-transform: uppercase; font-size:0.8rem; background:#e2e8f0; padding:2px 6px; border-radius:4px;">${p.categoria}</span></td>
                    <td><code>${p.nro_serie}</code></td>
                    <td>$${p.precio.toLocaleString('es-AR')}</td>
                    <td><span style="font-weight:bold; color: ${p.stock > 0 ? '#22c55e' : '#ef4444'}">${p.stock}</span></td>
                    <td>
                        <input type="number" id="cant-${p.id}" value="1" min="1" max="${p.stock}">
                    </td>
                    <td>
                        <button class="btn-add" onclick="agregarArticulo(${p.id})">Agregar</button>
                    </td>
                `;
                tbody.appendChild(fila);
            });
        })
        .catch(error => console.error("Error al cargar productos:", error));
}

// --- FUNCION 2: ENVIAR ELEMENTO AL CARRITO (POST) ---
function agregarArticulo(idProducto) {
    const inputCantidad = document.getElementById(`cant-${idProducto}`);
    const cantidad = parseInt(inputCantidad.value);

    const payload = {
        producto_id: idProducto,
        cantidad: cantidad
    };

    fetch(`${URL_API}/carrito`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    })
    .then(respuesta => {
        if (!respuesta.ok) {
            return respuesta.json().then(err => { throw new Error(err.error); });
        }
        return respuesta.json();
    })
    .then(data => {
        alert(data.mensaje);
        cargarCatologoProductos();
        cargarCarritoYTotales();
    })
    .catch(error => {
        alert(` Operación rechazada: ${error.message}`); 
    });
}

// --- FUNCION 3: CARGAR COMPONENTES RESERVADOS Y TOTALES FINANCIEROS ---
function cargarCarritoYTotales() {
    fetch(`${URL_API}/carrito`, { 
        method: "POST", 
        headers: { "Content-Type": "application/json" }, 
        body: JSON.stringify({ producto_id: -1, cantidad: 0 }) 
    }) 
    .then(res => res.json())
    .then(data => {
        const tbody = document.getElementById("tabla-carrito");
        tbody.innerHTML = "";
        
        const lista = data.carrito_actualizado || [];
        if(lista.length === 0) {
            tbody.innerHTML = `<tr><td colspan="4" style="text-align:center; color:#94a3b8; font-style:italic;">Ningún componente asignado a la orden</td></tr>`;
            return;
        }

        lista.forEach(item => {
            const fila = document.createElement("tr");
            fila.innerHTML = `
                <td>${item.nombre}</td>
                <td>${item.cantidad}</td>
                <td>$${(item.precio_unitario * item.cantidad).toLocaleString('es-AR')}</td>
                <td>
                    <button class="btn-delete" onclick="removerArticulo(${item.producto_id})"></button>
                </td>
            `;
            tbody.appendChild(fila);
        });
    })
    .catch(err => console.log("Carrito inicial en espera."));

    fetch(`${URL_API}/carrito/total`)
        .then(res => res.json())
        .then(totales => {
            document.getElementById("total-items").innerText = totales.cantidad_total_componentes || 0;
            document.getElementById("total-dinero").innerText = (totales.costo_total_orden || 0).toLocaleString('es-AR', {minimumFractionDigits: 2});
        });
}

// --- FUNCION 4: REMOVER COMPONENTE ---
function removerArticulo(idProducto) {
    fetch(`${URL_API}/carrito/${idProducto}`, {
        method: "DELETE"
    })
    .then(res => res.json())
    .then(data => {
        cargarCatologoProductos();
        cargarCarritoYTotales();
    })
    .catch(error => console.error("Error al remover:", error));
}

// --- FUNCION 5: ENVIAR FORMULARIO DE ALTA AL BACKEND (POST) ---
document.getElementById("form-alta-producto").addEventListener("submit", function(evento) {
    evento.preventDefault(); 

    const payload = {
        nombre: document.getElementById("form-nombre").value,
        categoria: document.getElementById("form-categoria").value,
        nro_serie: document.getElementById("form-serie").value,
        marca: document.getElementById("form-marca").value,
        modelo: document.getElementById("form-modelo").value,
        precio: parseFloat(document.getElementById("form-precio").value),
        stock: parseInt(document.getElementById("form-stock").value)
    };

    fetch(`${URL_API}/productos`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    })
    .then(respuesta => {
        if (!respuesta.ok) { 
            return respuesta.json().then(err => { throw new Error(err.error); });
        }
        return respuesta.json();
    })
    .then(data => {
        alert(data.mensaje);
        document.getElementById("form-alta-producto").reset(); 
        cargarCatologoProductos(); 
    })
    .catch(error => {
        alert(` Error en la carga: ${error.message}`);
    });
}); 