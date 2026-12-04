from fastapi import APIRouter, Depends, Query

from app.api.dependencies.auth import Actor, require_member
from app.api.responses import json_data
from app.api.serialization import dump_one, dump_page
from app.core.exceptions import AppError
from app.core.resource_catalog import catalog_item, catalog_items
from app.schemas.common import Envelope, Page
from app.schemas.meta import ResourceOut

router = APIRouter(prefix="/meta", tags=["meta"])


@router.get(
    "/health",
    response_model=Envelope[dict],
    summary="Saúde da API",
    description="Sem autenticação. Usado para checar se a API subiu.",
)
def health():
    return json_data({"status": "ok"})


@router.get(
    "/resources",
    response_model=Envelope[Page[ResourceOut]],
    summary="Catálogo de recursos",
    description="Chaves aceitas em ?fields= de cada coleção. Paginado; filtro name opcional.",
)
def list_resources(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    fields: str | None = Query(default=None, max_length=500),
    name: str | None = Query(default=None, max_length=64),
    _actor: Actor = Depends(require_member),
):
    items = catalog_items()
    if name and name.strip():
        items = [item for item in items if item["name"] == name.strip().lower()]
    total = len(items)
    start = (page - 1) * limit
    return json_data(dump_page(items[start : start + limit], total, page, limit, ResourceOut, fields))


@router.get(
    "/resources/{name}",
    response_model=Envelope[ResourceOut],
    summary="Detalhe do recurso no catálogo",
    description="Campos do detalhe e da lista de uma coleção.",
)
def get_resource(
    name: str,
    fields: str | None = Query(default=None, max_length=500),
    _actor: Actor = Depends(require_member),
):
    item = catalog_item(name)
    if item is None:
        raise AppError(404, "Recurso não encontrado")
    return json_data(dump_one(item, ResourceOut, fields))
