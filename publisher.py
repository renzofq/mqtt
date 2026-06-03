import time
import random
import json
import paho.mqtt.client as mqtt

# Configuración del Broker Público de Pruebas
BROKER = "broker.hivemq.com"
PUERTO = 1883
TOPICO = "unmsm/fisi/cc/sensor/temperatura"

def conectar_mqtt():
    # Inicializar cliente MQTT utilizando la API moderna v2
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    
    print(f"Conectando al broker {BROKER}...")
    client.connect(BROKER, PUERTO, 60)
    return client

def main():
    cliente = conectar_mqtt()
    cliente.loop_start() 
    
    # Lista de cámaras a monitorear
    camaras = ["camara_01", "camara_02"]
    contador = 0
    
    try:
        while True:
            # Seleccionar cámara de forma intercalada
            id_camara = camaras[contador % len(camaras)]
            topico_dinamico = f"unmsm/callao/camara/{id_camara}/telemetria"
            
            # Generar datos simulados del sensor
            temperatura = round(random.uniform(-5.0, 3.5), 2)
            datos_sensor = {
                "sensor_id": 404 if id_camara == "camara_01" else 505,
                "timestamp": time.time(),
                "valor": temperatura,
                "unidad": "Celsius"
            }
            
            # --- SIMULACIÓN DE FALLAS INTENCIONALES (Cada 4 envíos) ---
            contador += 1
            provocar_falla = (contador % 4 == 0)
            mensaje = ""
            
            if provocar_falla:
                tipo_falla = random.choice(["exceso_temp", "tipo_dato_invalido", "json_corrupto"])
                
                if tipo_falla == "exceso_temp":
                    # Falla de negocio: Supera los 4.5°C arruinando la cadena de frío
                    datos_sensor["valor"] = 150
                    # Serializar diccionario a JSON string
                    mensaje = json.dumps(datos_sensor)
                    print(f"[FALLA SIMULADA] Inyectando temperatura crítica (150°C) en {id_camara}")
                    
                elif tipo_falla == "tipo_dato_invalido":
                    # Falla de validación: Se envía un String en lugar de Float
                    datos_sensor["valor"] = "CORRUPTO"
                    # Serializar diccionario a JSON string
                    mensaje = json.dumps(datos_sensor)
                    print(f"[FALLA SIMULADA] Inyectando tipo de dato inválido (String) en {id_camara}")
                    
                elif tipo_falla == "json_corrupto":
                    # Falla de parseo: Texto plano que romperá el json.loads
                    mensaje = "{'sensor_id': 404, 'valor': mal_formado"
                    print(f"[FALLA SIMULADA] Inyectando estructura JSON corrupta en {id_camara}")
            else:
                # Envío normal
                mensaje = json.dumps(datos_sensor)
            
            # Publicar el mensaje con QoS 1
            info = cliente.publish(topico_dinamico, mensaje, qos=1)
            info.wait_for_publish()
            
            if not provocar_falla:
                print(f"[PUBLISHER] Enviado a {topico_dinamico}: {mensaje}")
                
            time.sleep(3)
            
    except KeyboardInterrupt:
        print("\nDeteniendo publicador...")
    finally:
        cliente.loop_stop()
        cliente.disconnect()

if __name__ == "__main__":
    main()