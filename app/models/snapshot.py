from dataclasses import dataclass
from typing import List


@dataclass
class InventoryItem:
    name: str
    description: str
    price: str
    add_to_cart_button_id: str


@dataclass
class PageSnapshot:
    session_id: str
    page_title: str
    current_url: str
    inventory_items: List[InventoryItem]
    visible_buttons: List[str]
    navigation_present: bool
    cart_present: bool