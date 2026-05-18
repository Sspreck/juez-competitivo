# Juez en Línea - Programacion Competitiva 

Este proyecto consiste en un **Juez en Línea (Online Judge)** diseñado bajo una arquitectura de microservicios desacoplados y altamente disponibles, capaz de recibir código fuente de competidores, encolarlo de forma segura y evaluarlo dentro de sandboxes aislados. 

El sistema está diseñado para demostrar principios de **Self-Healing (Autorrecuperación)** e **Ingeniería del Caos** utilizando **Docker Compose** para desarrollo local y **Kubernetes** para la orquestación nativa de la nube.


## 🏗️ Arquitectura del Sistema

El sistema se compone de tres microservicios principales comunicados de forma asíncrona:

1. **`api-service` (FastAPI):** Puerta de entrada del sistema. Recibe las soluciones de los usuarios por HTTP, genera un ID único y delega el procesamiento pesado encolando la tarea en Redis.
2. **`redis-server` (Redis Queue):** Actúa como el Broker de Mensajes y buffer de velocidad. Desacopla la API del Worker, garantizando tolerancia a fallos: si el Worker se cae, los envíos se quedan a salvo en la cola.
3. **`worker-service` (Python + Docker SDK):** El motor de evaluación. Consume las tareas de Redis, se comunica con el socket de Docker anfitrión y levanta micro-contenedores aislados (`Alpine Linux`) para ejecutar el código del alumno de forma segura sin comprometer el servidor principal.

 

## 🛠️ Tecnologías Utilizadas

* **Backend:** Python 3.10 (FastAPI, Uvicorn)
* **Cola de Mensajes:** Redis (Alpine-based)
* **Aislamiento de Código:** Docker SDK (Metodología Docker-outside-of-Docker)
* **Orquestación:** Kubernetes (Deployments, Services, LoadBalancers, Liveness Probes)

 

## 🚀 Instrucciones de Despliegue Local (Fase Desarrollo)

Para levantar todo el entorno de desarrollo con un solo comando utilizando **Docker Compose**, asegúrate de tener Docker Desktop corriendo en Windows 11 y ejecuta en la raíz del proyecto:

```bash
docker-compose up --build
```
Esto compilará las imágenes locales y expondrá:

API (Swagger UI): http://localhost:8000/docs

Redis Interno: Puerto 6379 (mapeado localmente al 6375)

 

## ☸️ Despliegue en Producción (Fase Orquestación con Kubernetes)

Para migrar la arquitectura a un entorno de producción resiliente dentro del clúster de Kubernetes, sigue estos pasos:

1. Construcción de Imágenes Locales
Antes de aplicar los manifiestos, asegúrate de que las imágenes estén en el entorno de Docker de tu máquina:

```Bash
docker build -t api-service:v1 ./api-service
docker build -t juez-worker:v1 ./worker
```

2. Aplicar Manifiestos de Kubernetes
Navega a la carpeta kubernetes/ y despliega los componentes en orden de dependencia:

```Bash
# 1. Levantar la base de datos/cola de mensajes
kubectl apply -f redis.yaml

# 2. Levantar el evaluador autónomo con Self-Healing
kubectl apply -f worker.yaml

# 3. Levantar la API expuesta al exterior
kubectl apply -f api.yaml

# 4. Crear un tunel de redireccionamiento
kubectl port-forward service/api-service 8000:8000
```
3. Verificar el Estado del Clúster
Asegúrate de que todos los Pods estén en estatus Running:

```Bash
kubectl get pods
```

## 🛡️ Pruebas de Tolerancia a Fallos (Self-Healing)
El worker-service cuenta con una directiva livenessProbe basada en el comando pgrep que monitorea la salud del script de evaluación cada 10 segundos.

### Simulación de Caos:
Para demostrar la autorrecuperación de la infraestructura ante un fallo crítico de hardware, puedes eliminar un Pod del worker de forma súbita mientras el sistema recibe peticiones:

```Bash
kubectl delete pod <NOMBRE_DEL_POD_WORKER> --grace-period=0 --force
```
* Resultado Esperado: Kubernetes detectará la pérdida instantáneamente, mantendrá los mensajes a salvo en el redis-service y creará un nuevo Pod de reemplazo de inmediato, manteniendo la tasa de pérdida de peticiones de la API en 0%.