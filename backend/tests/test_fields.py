from pydantic import BaseModel

from app.core.fields import apply_fields, parse_fields


class Sample(BaseModel):
    id: int
    name: str
    description: str
    number: int


class SmallSample(BaseModel):
    id: int
    name: str
    number: int


PAYLOAD = {"id": 1, "name": "a", "description": "b", "number": 2, "password_hash": "x"}


def test_sem_fields_devolve_chaves_do_schema():
    assert apply_fields(PAYLOAD, None, Sample) == {"id": 1, "name": "a", "description": "b", "number": 2}


def test_recorte_pedido_interseccao():
    assert apply_fields(PAYLOAD, "id,name,description", Sample) == {"id": 1, "name": "a", "description": "b"}


def test_campo_ausente_no_schema_some():
    assert apply_fields(PAYLOAD, "id,name,description", SmallSample) == {"id": 1, "name": "a"}


def test_campo_fora_do_schema_nao_vaza():
    assert "password_hash" not in apply_fields(PAYLOAD, "password_hash,id", Sample)


def test_nomes_invalidos_sao_ignorados():
    assert parse_fields("id;drop,items.id, ,name") == ["name"]
