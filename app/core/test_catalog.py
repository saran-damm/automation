from typing import List, Dict

SUPPORTED_TEST_TYPES: List[str] = [
    "product_interaction",
    "content_validation",
]

TEST_TYPE_DESCRIPTIONS: Dict[str, str] = {
    "product_interaction": "User-like interaction flows (e.g., add product to cart and validate cart badge).",
    "content_validation": "Validate visible content correctness (e.g., price text is present on the page).",
}