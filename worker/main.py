import json
import time
import pika
import requests  

def processar_pedido(ch, method, properties, body):
    pedido = json.loads(body)
    pid = pedido['id']
    print(f" [x] Pedido recebido para processamento: {pedido['produto']} (ID: {pid})")
    
    
    print(f" [... ] Processando pagamento do pedido {pid}...")
    time.sleep(5)
    
    
    url = f"http://localhost:8000/pedidos/{pid}"
    headers = {"Authorization": "Bearer meu-token"}
    payload = {"status": "Aprovado"}
    
    try:
        response = requests.put(url, json=payload, headers=headers)
        if response.status_code == 200:
            print(f" [✓] Pedido {pid} PROCESSADO e atualizado na API para APROVADO!")
        else:
            print(f" [!] Erro ao atualizar na API. Status: {response.status_code}")
    except Exception as e:
        print(f" [!] Não foi possível conectar na API para atualizar o status: {e}")
    
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

def iniciar_worker():
    print(" [*] Worker aguardando mensagens na fila_pedidos. Para sair pressione CTRL+C")
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='fila_pedidos', durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='fila_pedidos', on_message_callback=processar_pedido)
    channel.start_consuming()

if __name__ == '__main__':
    try:
        iniciar_worker()
    except KeyboardInterrupt:
        print('Worker desligado.')
