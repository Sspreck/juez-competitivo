import os
import uuid
import json
from fastapi import FastAPI, UploadFile, File, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import redis

app = FastAPI(title="API Juez Competitivo")

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conexión a Redis
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# Servir archivos PDF desde la carpeta /problems
PDF_DIR = "./problems"
os.makedirs(PDF_DIR, exist_ok=True)
app.mount("/download", StaticFiles(directory=PDF_DIR), name="problems")


# --- ESTA DEBE SER LA ÚNICA RUTA RAÍZ DEL ARCHIVO ---
@app.get("/", response_class=HTMLResponse)
async def get_index():
    html_path = "./templates/index.html"
    if not os.path.exists(html_path):
        raise HTTPException(status_code=404, detail="Archivo index.html no encontrado")
    with open(html_path, "r", encoding="utf-8") as f:
        return f.read()


@app.post("/submit")
async def submit_code(problem_id: str = Query(...), file: UploadFile = File(...)):
    if not file.filename.endswith('.py'):
        raise HTTPException(status_code=400, detail="Solo se admiten archivos de Python (.py)")
    
    code_content = await file.read()
    assignment_id = str(uuid.uuid4())[:8]

    payload = {
        "assignment_id": assignment_id,
        "problem_id": problem_id,
        "code": code_content.decode("utf-8")
    }

    r.set(f"status:{assignment_id}", "In Queue")
    r.rpush("queue:assignments", json.dumps(payload))

    return {"status": "Enqueued", "assignment_id": assignment_id}


@app.get("/status/{assignment_id}")
async def get_status(assignment_id: str):
    status = r.get(f"status:{assignment_id}")
    if not status:
        raise HTTPException(status_code=404, detail="Envío no encontrado")
    return {"assignment_id": assignment_id, "status": status}