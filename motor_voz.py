import queue
import sys
import json
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import websocket  # Recuerda instalarlo usando: pip install websocket-client

# 1. Crear una cola (Queue) para almacenar los fragmentos de audio en tiempo real
cola_audio = queue.Queue()

def callback_microfono(indata, frames, time, status):
    """Esta función es llamada automáticamente por sounddevice por cada bloque de audio"""
    if status:
        print(f"Estado del micrófono: {status}", file=sys.stderr)
    cola_audio.put(bytes(indata))

# 2. Carga del Modelo Acústico Local de Vosk
modelo_path = "modelos/vosk-model-small-es-0.42"
try:
    model = Model(modelo_path)
except Exception:
    print(f"Error: No se encontró el modelo de Vosk en la ruta '{modelo_path}'.")
    print("Descárgalo de alphacephei.com/vosk/models e insértalo en esa carpeta.")
    sys.exit(1)

# 3. Configuración del Diccionario de Comando y Control
comandos_permitidos = '["tango", "joropo", "siguiente", "volver", "inicio", "audio", "pausar", "[unk]"]'
rec = KaldiRecognizer(model, 16000, comandos_permitidos)

# 4. Conectar al WebSocket de Django de manera local (100% Offline)
print("Conectando con el servidor local de CyberPuppets...")
try:
    ws = websocket.WebSocket()
    ws.connect("ws://127.0.0.1:8000/ws/voice/")
    print("¡Conexión exitosa con el backend local!")
except Exception as e:
    print(f"Error de conexión: {e}")
    print("Asegúrate de que el servidor de Django esté corriendo antes de iniciar este script.")
    sys.exit(1)

print("\n=== MOTOR DE VOZ OFFLINE CYBERPUPPETS ===")
print("Escuchando comandos locales de voz con SoundDevice...")

try:
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1, callback=callback_microfono):
        
        while True:
            data = cola_audio.get()
            
            if rec.AcceptWaveform(data):
                resultado = json.loads(rec.Result())
                texto_detectado = resultado.get("text", "")
                
                if texto_detectado and texto_detectado != "[unk]":
                    print(f"¡Comando detectado!: {texto_detectado}")
                    
                    # Enviar el comando en tiempo real mediante el WebSocket local
                    payload = json.dumps({"comando": texto_detectado})
                    try:
                        ws.send(payload)
                    except Exception:
                        print("Conexión perdida. Intentando reconectar con Django...")
                        try:
                            ws.connect("ws://127.0.0.1:8000/ws/voice/")
                        except Exception:
                            pass
                        
except KeyboardInterrupt:
    print("\nMotor de voz detenido por el usuario.")
    ws.close()