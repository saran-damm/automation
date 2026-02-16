from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_session_manager, get_catalog_store
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.testing.catalog import TestCatalogGenerator
from app.services.testing.catalog_store import InMemoryCatalogStore
from app.schemas.catalog_schema import CatalogResponse

router = APIRouter()


@router.get("/session/{session_id}/catalog", response_model=CatalogResponse)
def get_catalog(
    session_id: str,
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
    catalog_store: InMemoryCatalogStore = Depends(get_catalog_store),
):
    try:
        generator = TestCatalogGenerator(session_manager)
        tests = generator.generate(session_id)

        # Persist this catalog for later id→test resolution
        catalog_store.put(session_id=session_id, tests=tests)

        return CatalogResponse(session_id=session_id, available_tests=tests)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))