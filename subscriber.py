import json
import time
import paho.mqtt.client as mqtt
from pydantic import BaseModel, Field, ValidationError

# Definimos el esquema de datos esperado usando Pydantic
class LecturaSensor(BaseModel):
    sensor_id: int
    timestamp: float
    valor: float = Field(..., ge=-50.0, le=100.0) # Validación de límites físicos de temperatura
    unidad: str

BROKER = "broker.hivemq.com"
PUERTO = 1883
# El '+' es para las demas camaras
TOPICO = "unmsm/callao/camara/+/telemetria" # el comodin
log = "log_errores.txt"

def logerror(mensaje_error, payload_crudo):
    """Escribe los fallos de validación o JSON en un archivo de texto."""
    timestamp_actual = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(log, "a", encoding="utf-8") as archivo:
        archivo.write(f"[{timestamp_actual}] ERROR: {mensaje_error} | Payload: {payload_crudo}\n")

# Callback cuando el cliente recibe una confirmación de conexión (CONNACK) del broker
def on_connect(client, userdata, flags, rc, properties):
    if rc == 0:
        print("Conectado exitosamente al Broker MQTT")
        # Suscribirse al tópico de interés
        client.subscribe(TOPICO)
        print(f"Suscrito a: {TOPICO}")
    else:
        print(f"Error de conexión. Código de retorno: {rc}")

# Callback cuando llega un mensaje publicado al tópico suscrito
def on_message(client, userdata, msg):
    raw_payload = msg.payload.decode()
    topico_dividido = msg.topic.split('/')
    
    # Extraer el ID de la cámara desde el tópico: unmsm/callao/camara/[ID_CAMARA]/telemetria
    # El ID está en la posición 3 del array (empezando en 0)
    id_camara = topico_dividido[3] if len(topico_dividido) > 3 else "Desconocida"
    
    print(f"\n[SUBSCRIBER] Mensaje recibido desde la {id_camara}")
    
    try:
        # Intentar transformar de JSON plano a Objeto Validado por Pydantic
        datos_json = json.loads(raw_payload)
        lectura = LecturaSensor(**datos_json)
        
        # La alerta de si pasa Pydantic pero supera el umbral de los 5°C
        if lectura.valor > 5.0:
            print("\n" + "!" * 70)
            print(f"[PELIGRO] ¡Pérdida de cadena de frío en {id_camara.upper()}!")
            print(f"-> Valor Crítico Registrado: {lectura.valor}°C")
            print("!" * 70 + "\n")
        else:
            #Procesar lectura validada de forma segura
            print(f"-> Datos Validados Correctamente en {id_camara}. Temp: {lectura.valor} {lectura.unidad}")
        
    except json.JSONDecodeError:
        error_msg = "Los datos recibidos no corresponden a un formato JSON válido."
        print(f"[ALERTA DE SISTEMA] {error_msg} (Registrado en Log)")
        logerror(error_msg, raw_payload)
        
    except ValidationError as e:
        error_msg = f"Violación de integridad de datos (Pydantic ValidationError): {e.errors()}"
        print(f"[ALERTA DE SEGURIDAD] Datos corruptos detectados en {id_camara}. (Registrado en Log)")
        logerror(error_msg, raw_payload)

def main():
    cliente = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    
    cliente.on_connect = on_connect
    cliente.on_message = on_message
    
    cliente.connect(BROKER, PUERTO, 60)
    # Iniciar bucle síncrono infinito para escuchar mensajes de red
    cliente.loop_forever()

if __name__ == "__main__":
    main()