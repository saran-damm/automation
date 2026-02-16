from fastapi import APIRouter, Depends, HTTPException
from app.core.dependencies import get_session_manager
from app.services.selenium.session_manager import SeleniumSessionManager
from app.services.selenium.login_service import LoginService
from app.schemas.session_schema import LoginRequest, LoginResponse
from app.services.snapshot.extractor import SnapshotExtractor
from app.schemas.snapshot_schema import SnapshotResponse, InventoryItemSchema
from app.services.llm.client import LLMClient
from app.schemas.llm_schema import LLMAnalysisResponse

router = APIRouter()


@router.post("/session/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
):
    login_service = LoginService(session_manager)

    try:
        session = login_service.login(
            url=str(payload.url),
            username=payload.username,
            password=payload.password,
        )

        driver = session.driver

        return LoginResponse(
            session_id=session.session_id,
            current_url=driver.current_url,
            page_title=driver.title,
            login_success=True,
        )

    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    
@router.get("/session/{session_id}/snapshot", response_model=SnapshotResponse)
def get_snapshot(
    session_id: str,
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
):
    extractor = SnapshotExtractor(session_manager)

    snapshot = extractor.extract(session_id)

    return SnapshotResponse(
        session_id=snapshot.session_id,
        page_title=snapshot.page_title,
        current_url=snapshot.current_url,
        inventory_items=[
            InventoryItemSchema(
                name=item.name,
                description=item.description,
                price=item.price,
                add_to_cart_button_id=item.add_to_cart_button_id,
            )
            for item in snapshot.inventory_items
        ],
        visible_buttons=snapshot.visible_buttons,
        navigation_present=snapshot.navigation_present,
        cart_present=snapshot.cart_present,
    )


@router.get(
    "/session/{session_id}/analysis",
    response_model=LLMAnalysisResponse,
)
def analyze_snapshot(
    session_id: str,
    session_manager: SeleniumSessionManager = Depends(get_session_manager),
):
    extractor = SnapshotExtractor(session_manager)
    snapshot = extractor.extract(session_id)

    snapshot_dict = {
        "page_title": snapshot.page_title,
        "current_url": snapshot.current_url,
        "inventory_items": [
            {
                "name": item.name,
                "description": item.description,
                "price": item.price,
            }
            for item in snapshot.inventory_items
        ],
        "navigation_present": snapshot.navigation_present,
        "cart_present": snapshot.cart_present,
    }

    llm_client = LLMClient()
    result = llm_client.analyze_snapshot(snapshot_dict)

    return result