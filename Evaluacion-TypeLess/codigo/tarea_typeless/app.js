const clave = "typeless_eval_tareas";
const form = document.querySelector("#formulario");
const nombre = document.querySelector("#nombre");
const valor = document.querySelector("#valor");
const filas = document.querySelector("#filas");
const mensaje = document.querySelector("#mensaje");
const cancelar = document.querySelector("#cancelar");
let registros = JSON.parse(localStorage.getItem(clave) || "[]");
let editando = -1;
// JS_UTILIDADES en TypeLess
function guardar() {
    localStorage.setItem(clave, JSON.stringify(registros));
}

function limpiar() {
    form.reset();
    editando = -1;
    cancelar.hidden = true;
}
// FIN JS_UTILIDADES
// JS_DIBUJAR en TypeLess
function dibujar() {
    filas.replaceChildren();
    if (registros.length === 0) {
        mensaje.textContent = "No hay tareas registradas";
        return;
    }
    mensaje.textContent = "";

    registros.forEach((registro, indice) => {
        const fila = filas.insertRow();
        fila.insertCell().textContent = registro.nombre;
        fila.insertCell().textContent = Number(registro.valor).toFixed(2);
        const acciones = fila.insertCell();

        const editar = document.createElement("button");
        editar.textContent = "Editar";
        editar.onclick = () => {
            nombre.value = registro.nombre;
            valor.value = registro.valor;
            editando = indice;
            cancelar.hidden = false;
        }
        acciones.append(editar);

        const eliminar = document.createElement("button");
        eliminar.textContent = "Eliminar";
        eliminar.onclick = () => {
            if (!confirm("Eliminar registro?")) return;
            registros.splice(indice, 1);
            guardar();
            limpiar();
            dibujar();
        };
        acciones.append(eliminar);
    });
}
// FIN JS_DIBUJAR en TypeLess

form.addEventListener("submit", (evento) => {
    evento.preventDefault();
    const dato = {
        nombre: nombre.value.trim(),
        valor: Number(valor.value)
    };

    if (!dato.nombre || !valor.value.trim() || !Number.isInteger(dato.valor) || dato.valor < 1 || dato.valor > 5) {
        mensaje.textContent = "Datos invalidos";
        return;
    }

    if (editando === -1) registros.push(dato);
    else registros[editando] = dato;

    guardar();
    limpiar();
    dibujar();
});

cancelar.onclick = () => {
    limpiar();
    dibujar();
}

dibujar();