import os
import json
import redis
import docker

# --- 1. CONEXIÓN A REDIS ---
REDIS_HOST = os.getenv('REDIS_HOST', 'redis-service')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
print(f"[Worker] Conectando a Redis en {REDIS_HOST}:{REDIS_PORT}...")
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# --- 2. CONEXIÓN A DOCKER (TCP para Kind) ---
DOCKER_HOST = os.getenv('DOCKER_HOST', 'tcp://host.docker.internal:2375')
try:
    client = docker.DockerClient(base_url=DOCKER_HOST)
    client.version()
except Exception:
    client = docker.from_env()

print("[Worker] Conexiones establecidas. Esperando envíos...")

# --- 3. BUCLE PRINCIPAL ---
while True:
    _, message = r.blpop("queue:assignments")
    task = json.loads(message)
    assignment_id = task["assignment_id"]
    code = task["code"]
    
    r.set(f"status:{assignment_id}", "Processing")
    veredicto = "WA"

    try:
        # Definimos la entrada que el problema espera
        input_data = "20 22" 
        
        # Limpiamos saltos de línea de Windows
        clean_code = code.replace('\r\n', '\n').replace('\r', '\n')

        # Usamos json.dumps para enviar el código como un string seguro 
        # y evitar que caracteres como 'EOF' o comillas rompan el Bash
        code_json = json.dumps(clean_code)
        
        # Comando: Escribe el código en un archivo y luego le pasa el echo de la entrada
        ejecucion = f"echo {code_json} > solution.py && echo '{input_data}' | python3 solution.py"

        container_output = client.containers.run(
            image="python:3.10-slim",
            command=["sh", "-c", ejecucion],
            detach=False,
            stdout=True,
            stderr=True,
            remove=True,
            network_disabled=True,
            mem_limit="50m"
        )
        
        output = container_output.decode("utf-8").strip()
        print(f"[Worker] Salida detectada: '{output}'")
        
        if output == "42": 
            veredicto = "AC"
            
    except docker.errors.ContainerError as e:
        # Captura errores de sintaxis o ejecución del alumno
        print(f"[Worker] RE - Error de ejecución:\n{e.stderr.decode('utf-8')}")
        veredicto = "RE"
    except Exception as e:
        print(f"[Worker] Error de sistema: {e}")
        veredicto = "RE"

    r.set(f"status:{assignment_id}", veredicto)
    print(f"[Worker] Envío {assignment_id} procesado: {veredicto}")