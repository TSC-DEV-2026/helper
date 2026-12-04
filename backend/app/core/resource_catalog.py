from pydantic import BaseModel

from app.schemas.agent import AgentOut
from app.schemas.conversation import ConversationDetailOut, ConversationOut

# nome da coleção → (*Out do detalhe, *Out/*ListOut da lista)
RESOURCES: dict[str, tuple[type[BaseModel], type[BaseModel]]] = {
    "agents": (AgentOut, AgentOut),
    "conversations": (ConversationDetailOut, ConversationOut),
}


def catalog_item(name: str) -> dict | None:
    pair = RESOURCES.get(name)
    if pair is None:
        return None
    out_schema, list_schema = pair
    return {
        "name": name,
        "fields": list(out_schema.model_fields.keys()),
        "list_fields": list(list_schema.model_fields.keys()),
    }


def catalog_items() -> list[dict]:
    return [item for item in (catalog_item(name) for name in RESOURCES) if item is not None]
