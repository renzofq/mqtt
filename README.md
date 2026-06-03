(1) ¿Por qué no es viable utilizar una arquitectura síncrona HTTP REST para interconectar 10,000 sensores industriales
que reportan datos cada 100 milisegundos? Justifique su respuesta basándose en hilos de ejecución de servidor y sobrecarga de paquetes.

HTTP es un protocolo basado en el modelo de petición-respuesta. Por cada sensor que intenta enviar datos, el servidor web generalmente debe asignar o bloquear un hilo de ejecución (thread) dedicado para procesar la solicitud, esperar la lógica de negocio y devolver un código de estado (como el 200 OK).
Cuando miles de sensores reportan datos continuamente en intervalos de milisegundos, el servidor sufre una saturación inmediata.
El sistema se queda sin hilos disponibles en su thread pool, lo que provoca encolamiento masivo, altísima latencia y la caída del servidor.

(2) Explique en qué escenarios de desarrollo de software es imperativo utilizar el nivel QoS 2 en lugar de QoS 0.

El nivel QoS 2 (Exactly Once) es el nivel más alto y seguro de MQTT, pero también el más costoso en rendimiento porque requiere un saludo de 4 vías (4-way handshake) para asegurar que el mensaje llegue una y solo una vez.
Su uso cae cuando QoS 2 cuando la duplicidad del mensaje causa fallos críticos de lógica o pérdidas económicas, y donde la pérdida de datos tampoco es una opción.
Si el sistema puede tolerar duplicados mediante lógica de de-duplicación en el destino (idempotencia), se prefiere QoS 1. Si la precisión matemática absoluta y la no-duplicidad son obligatorias, QoS 2 es insustituible.

(3) Reflexión Ética / (RSU) El uso ineficiente de protocolos de red aumenta el procesamiento en centros de datos, incrementando la huella de carbono. ¿Cómo contribuye el diseño de protocolos eficientes como MQTT a la sostenibilidad tecnológica de las regiones rurales del Perú?

El diseño de software y la elección de protocolos no son neutrales, tienen un impacto ecológico y social directo. El uso de MQTT contribuye a la sostenibilidad de las regiones rurales.
En las zonas rurales del Perú, el acceso a internet suele depender de conexiones móviles inestables o enlaces satelitales con un ancho de banda limitado y costoso. Al consumir una fracción mínima de datos en comparación con HTTP, MQTT permite implementar telemetría sin saturar los enlaces locales y reduciendo los costos operativos de las comunidades u organizaciones rurales.
Los sensores rurales suelen estar alimentados por paneles solares pequeños o baterías de larga duración en lugares de difícil acceso. Al evitar el procesamiento pesado de cabeceras de texto y mantener conexiones ligeras, MQTT exige mucho menos uso de CPU en los microcontroladores de campo. Esto prolonga la vida útil de las baterías, reduciendo la generación de residuos tecnológicos.
A nivel global, la computación en la nube y los centros de datos consumen cantidades masivas de energía para refrigeración y procesamiento. Cuando los ingenieros optimizan el software desde el código, reducen los ciclos de reloj de CPU necesarios en los servidores para procesar la información. Menos procesamiento se traduce en menor consumo eléctrico en los servidores de monitoreo y por ende, en una reducción directa de las emisiones de gases de efecto invernadero.
