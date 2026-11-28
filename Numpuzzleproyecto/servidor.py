from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import random

# Detecta automáticamente la ruta exacta de la carpeta donde está servidor.py
CARPETA_ACTUAL = os.path.dirname(os.path.abspath(__file__))


def generar_tablero(n, mezclas):
    tablero = []
    contador = 1
    for f in range(n):
        fila = []
        for c in range(n):
            if f == n - 1 and c == n - 1:
                fila.append(0)
            else:
                fila.append(contador)
                contador += 1
        tablero.append(fila)

    vf, vc = n - 1, n - 1
    direcciones = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for _ in range(mezclas):
        df, dc = random.choice(direcciones)
        nf, nc = vf + df, vc + dc
        if 0 <= nf < n and 0 <= nc < n:
            tablero[vf][vc], tablero[nf][nc] = tablero[nf][nc], tablero[vf][vc]
            vf, vc = nf, nc

    return tablero


class ManejadorPuzzle(BaseHTTPRequestHandler):

    def enviar_archivo(self, nombre_archivo, tipo_contenido):
        ruta = os.path.join(CARPETA_ACTUAL, nombre_archivo)
        self.send_response(200)
        self.send_header("Content-type", tipo_contenido)
        self.end_headers()
        with open(ruta, "rb") as f:
            self.wfile.write(f.read())

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.enviar_archivo("interfaz.html", "text/html; charset=utf-8")

        elif self.path == "/estilos.css":
            self.enviar_archivo("estilos.css", "text/css; charset=utf-8")

        elif self.path == "/interaccion.js":
            self.enviar_archivo(
                "interaccion.js", "application/javascript; charset=utf-8"
            )

        elif self.path.startswith("/nuevo?nivel="):
            nivel = int(self.path.split("=")[1])
            config = {1: (3, 30), 2: (4, 80), 3: (5, 150)}
            n, mezclas = config.get(nivel, (3, 30))
            tablero = generar_tablero(n, mezclas)

            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"n": n, "tablero": tablero}).encode())

    def do_POST(self):
        if self.path == "/verificar":
            longitud = int(self.headers["Content-Length"])
            datos = json.loads(self.rfile.read(longitud))
            tablero = datos["tablero"]
            n = len(tablero)

            esperado = 1
            gano = True
            for f in range(n):
                for c in range(n):
                    if f == n - 1 and c == n - 1:
                        if tablero[f][c] != 0:
                            gano = False
                    else:
                        if tablero[f][c] != esperado:
                            gano = False
                        esperado += 1

            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"gano": gano}).encode())


if __name__ == "__main__":
    servidor = HTTPServer(("localhost", 8000), ManejadorPuzzle)
    print("Servidor corriendo en: http://localhost:8000")
    servidor.serve_forever()
    