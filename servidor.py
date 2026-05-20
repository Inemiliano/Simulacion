import json
import os
import webbrowser
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler

ARCHIVO_RANKING = "ranking.json"

class ServidorCompleto(BaseHTTPRequestHandler):
    
    def do_GET(self):
        print(f"Solicitud: {self.path}")
        
        # Ruta para el ranking
        if self.path == "/ranking":
            try:
                with open(ARCHIVO_RANKING, "r") as f:
                    datos = json.load(f)
            except:
                datos = []
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(datos).encode())
            return
        
        # Ruta para archivos de assets (imágenes, sonidos, música)
        if self.path.startswith("/assets/"):
            # Convertir /assets/musica.mp3 a assets/musica.mp3
            ruta_archivo = self.path[1:]  # Elimina la primera barra
            
            if os.path.exists(ruta_archivo):
                with open(ruta_archivo, "rb") as f:
                    contenido = f.read()
                
                # Determinar el tipo MIME según la extensión
                if ruta_archivo.endswith(".mp3"):
                    self.send_response(200)
                    self.send_header('Content-type', 'audio/mpeg')
                    self.end_headers()
                    self.wfile.write(contenido)
                    print(f"Servido: {ruta_archivo}")
                elif ruta_archivo.endswith(".wav"):
                    self.send_response(200)
                    self.send_header('Content-type', 'audio/wav')
                    self.end_headers()
                    self.wfile.write(contenido)
                    print(f"Servido: {ruta_archivo}")
                elif ruta_archivo.endswith(".png"):
                    self.send_response(200)
                    self.send_header('Content-type', 'image/png')
                    self.end_headers()
                    self.wfile.write(contenido)
                elif ruta_archivo.endswith(".jpg") or ruta_archivo.endswith(".jpeg"):
                    self.send_response(200)
                    self.send_header('Content-type', 'image/jpeg')
                    self.end_headers()
                    self.wfile.write(contenido)
                else:
                    self.send_response(200)
                    self.send_header('Content-type', 'application/octet-stream')
                    self.end_headers()
                    self.wfile.write(contenido)
            else:
                print(f"Archivo no encontrado: {ruta_archivo}")
                self.send_error(404, f"Archivo no encontrado: {ruta_archivo}")
            return
        
        # Ruta para el archivo HTML
        if self.path == "/" or self.path == "/juego.html":
            try:
                with open("juego.html", "r", encoding="utf-8") as f:
                    html = f.read()
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(html.encode('utf-8'))
                print("Servido: juego.html")
            except FileNotFoundError:
                self.send_error(404, "juego.html no encontrado")
            return
        
        # Si no es ninguna de las anteriores
        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"404 - Recurso no encontrado")
    
    def do_POST(self):
        if self.path == "/ranking":
            try:
                longitud = int(self.headers.get('Content-Length', 0))
                datos_post = self.rfile.read(longitud)
                datos = json.loads(datos_post.decode('utf-8'))
                
                with open(ARCHIVO_RANKING, "w", encoding="utf-8") as f:
                    json.dump(datos, f, indent=2, ensure_ascii=False)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b'{"status": "ok"}')
                print(f"Ranking guardado: {len(datos)} registros")
            except Exception as e:
                print(f"Error: {e}")
                self.send_response(500)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Silenciar mensajes de log normales
        pass

def abrir_navegador():
    time.sleep(1.5)
    print("\nAbriendo navegador...")
    webbrowser.open("http://localhost:8000/juego.html")

if __name__ == "__main__":
    print("=" * 60)
    print("  SERVIDOR DE AVIONES")
    print("=" * 60)
    print(f"Directorio actual: {os.getcwd()}")
    print("-" * 60)
    
    # Verificar que juego.html existe
    if os.path.exists("juego.html"):
        print("[OK] juego.html encontrado")
    else:
        print("[ERROR] juego.html NO encontrado")
    
    # Verificar carpeta assets
    if os.path.exists("assets"):
        print("[OK] Carpeta assets encontrada")
        archivos = os.listdir("assets")
        for a in archivos:
            print(f"     - {a}")
    else:
        print("[WARN] Carpeta assets NO encontrada (los sonidos no funcionaran)")
    
    print("-" * 60)
    print(f"Servidor en: http://localhost:8000")
    print(f"Juego en: http://localhost:8000/juego.html")
    print(f"Ranking: {ARCHIVO_RANKING}")
    print("-" * 60)
    print("Presiona Ctrl+C para detener el servidor")
    print("=" * 60)
    
    threading.Thread(target=abrir_navegador, daemon=True).start()
    
    try:
        HTTPServer(("", 8000), ServidorCompleto).serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido")