

// Agrega estas funciones nuevas al inicio de interaccion.js:

const nombresNiveles = { 1: "Fácil (3x3)", 2: "Medio (4x4)", 3: "Difícil (5x5)" };

async function iniciarDesdeMenu(nivel) {
    // Oculta el menú y muestra la pantalla del juego
    document.getElementById("pantalla-menu").style.display = "none";
    document.getElementById("pantalla-juego").style.display = "block";
    document.getElementById("titulo-nivel").innerText = nombresNiveles[nivel];

    // Carga el nivel elegido desde Python
    await cargarNivel(nivel);
}

function volverAlMenu() {
    // Oculta el juego y regresa al menú principal
    document.getElementById("pantalla-juego").style.display = "none";
    document.getElementById("pantalla-menu").style.display = "block";
}

let matriz = [];
let n = 3;
let movimientos = 0;

async function cargarNivel(nivel) {
    // Solicita el tablero generado al servidor en Python
    const respuesta = await fetch(`/nuevo?nivel=${nivel}`);
    const datos = await respuesta.json();
    
    n = datos.n;
    matriz = datos.tablero;
    movimientos = 0;
    document.getElementById("contador").innerText = movimientos;
    dibujarTablero();
}

function dibujarTablero() {
    const contenedor = document.getElementById("tablero");
    contenedor.innerHTML = "";
    contenedor.style.gridTemplateColumns = `repeat(${n}, 1fr)`;
    contenedor.style.gridTemplateRows = `repeat(${n}, 1fr)`;

    for (let f = 0; f < n; f++) {
        for (let c = 0; c < n; c++) {
            const valor = matriz[f][c];
            const celda = document.createElement("div");

            if (valor === 0) {
                celda.className = "vacio";
            } else {
                celda.className = "ficha";
                celda.innerText = valor;
                celda.onclick = () => manejarClic(f, c);
            }
            contenedor.appendChild(celda);
        }
    }
}

function encontrarVacio() {
    for (let f = 0; f < n; f++) {
        for (let c = 0; c < n; c++) {
            if (matriz[f][c] === 0) return { f, c };
        }
    }
}

async function manejarClic(f, c) {
    const vacio = encontrarVacio();
    // Validar si la ficha clicada está junto al hueco vacío
    if (Math.abs(f - vacio.f) + Math.abs(c - vacio.c) === 1) {
        matriz[vacio.f][vacio.c] = matriz[f][c];
        matriz[f][c] = 0;
        movimientos++;
        document.getElementById("contador").innerText = movimientos;
        dibujarTablero();

        // Enviar estado actual a Python para verificar si ganó
        const res = await fetch("/verificar", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ tablero: matriz })
        });
        const resultado = await res.json();
        if (resultado.gano) {
            setTimeout(() => alert(`¡Felicidades! Resolviste el puzzle en ${movimientos} movimientos.`), 100);
        }
    }
}

// Iniciar automáticamente en Nivel 1 al abrir la página
cargarNivel(1);






