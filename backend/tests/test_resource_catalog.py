from pydantic import BaseModel

from app.core.resource_catalog import RESOURCES, catalog_item, catalog_items
from app.schemas.agent import AgentOut
from app.schemas.conversation import ConversationDetailOut, ConversationOut


def test_agents_reflete_o_schema_out():
    item = catalog_item("agents")
    assert item is not None
    assert item["fields"] == list(AgentOut.model_fields.keys())
    assert "password" not in item["fields"]


def test_conversations_detalhe_e_lista_diferentes():
    item = catalog_item("conversations")
    assert item is not None
    assert item["fields"] == list(ConversationDetailOut.model_fields.keys())
    assert item["list_fields"] == list(ConversationOut.model_fields.keys())
    assert "messages" in item["fields"]
    assert "messages" not in item["list_fields"]


def test_nome_inexistente_devolve_none():
    assert catalog_item("tenants") is None


def test_registry_so_tem_schemas_pydantic():
    for detail, listing in RESOURCES.values():
        assert issubclass(detail, BaseModel)
        assert issubclass(listing, BaseModel)


def test_catalog_items_lista_todos():
    assert {item["name"] for item in catalog_items()} == set(RESOURCES)
