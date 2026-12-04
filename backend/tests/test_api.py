from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_openapi_sem_patch_e_com_resumo():
    schema = client.get("/openapi.json").json()
    for path, operations in schema["paths"].items():
        for method, op in operations.items():
            assert method in {"get", "post", "put", "delete"}, f"{method} {path}"
            assert op.get("summary") and op.get("description"), f"{method} {path}"


def test_sem_login_401_no_envelope():
    response = client.get("/api/v1/conversations")
    assert response.status_code == 401
    assert response.json() == {"data": None, "error": {"message": "Não autenticado"}}


def test_mutation_sem_csrf_403():
    response = client.post("/api/v1/auth/login", json={"cpf": "11111111111", "password": "x"})
    assert response.status_code == 403
    assert response.json()["error"]["message"] == "CSRF inválido"


def test_get_define_cookie_csrf():
    fresh = TestClient(app)
    response = fresh.get("/api/v1/meta/health")
    assert response.status_code == 200
    assert response.headers.get("x-csrf-token-new")
    assert "q9c=" in response.headers.get("set-cookie", "")
