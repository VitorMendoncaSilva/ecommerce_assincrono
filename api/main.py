import json
import pika
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()
pedidos = {}

class Pedido(BaseModel):
    produto: str

def auth(c: HTTPAuthorizationCredentials = Depends(security)):
    if c.credentials != "meu-token":
        raise HTTPException(status_code=401, detail="Token inválido")

@app.post("/pedidos")
def criar_pedido(pedido: Pedido, _: str = Depends(auth)):
    
    pid = len(pedidos) + 1
    pedidos[pid] = {"id": pid, "produto": pedido.produto, "status": "Pendente"}
    
    
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
        channel = connection.channel()
        
        
        channel.queue_declare(queue='fila_pedidos', durable=True)
        
        
        channel.basic_publish(
            exchange='',
            routing_key='fila_pedidos',
            body=json.dumps(pedidos[pid]),
            properties=pika.BasicProperties(
                delivery_mode=2, 
            )
        )
        connection.close()
    except Exception as e:
        
        print(f"Erro ao enviar para o RabbitMQ: {e}")

    
    return pedidos[pid]

@app.get("/pedidos/{pid}")
def consultar(pid: int, _: str = Depends(auth)):
    return pedidos.get(pid, {"erro": "não encontrado"})


@app.put("/pedidos/{pid}")
def atualizar_status(pid: int, dados: dict, _: str = Depends(auth)):
    if pid in pedidos:
        pedidos[pid]["status"] = dados.get("status", pedidos[pid]["status"])
        print(f" [API] Pedido {pid} atualizado para: {pedidos[pid]['status']}")
        return pedidos[pid]
    raise HTTPException(status_code=404, detail="Pedido não encontrado")
