
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_criar_pedido():
    r = client.post(
        "/pedidos",
        headers={"Authorization":"Bearer meu-token"},
        json={"produto":"Notebook"}
    )
    assert r.status_code == 200
