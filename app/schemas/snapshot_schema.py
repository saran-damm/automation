from pydantic import BaseModel
from typing import List


class InventoryItemSchema(BaseModel):
    name: str
    description: str
    price: str
    add_to_cart_button_id: str


class SnapshotResponse(BaseModel):
    session_id: str
    page_title: str
    current_url: str
    inventory_items: List[InventoryItemSchema]
    visible_buttons: List[str]
    navigation_present: bool
    cart_present: bool