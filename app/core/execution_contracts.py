from enum import Enum


class TestType(str, Enum):
    AUTHENTICATION = "authentication"
    NAVIGATION = "navigation"
    ELEMENT_VISIBILITY = "element_visibility"
    FORM_INTERACTION = "form_interaction"
    CONTENT_VALIDATION = "content_validation"
    CLICK_ACTION = "click_action"
    STATE_VALIDATION = "state_validation"
    WORKFLOW = "workflow"
    URL_VALIDATION = "url_validation"


class SelectorBy(str, Enum):
    ID = "id"
    CSS = "css"
    XPATH = "xpath"
    NAME = "name"
    CLASS_NAME = "class_name"


class ActionType(str, Enum):
    # clicks
    CLICK_BY_ID = "click_by_id"
    CLICK_BY_CSS = "click_by_css"
    CLICK_BY_TEXT = "click_by_text"  # link or button text

    # input
    FILL_INPUT_BY_ID = "fill_input_by_id"
    FILL_INPUT_BY_NAME = "fill_input_by_name"

    # select / checkbox
    SELECT_DROPDOWN_BY_CSS = "select_dropdown_by_css"
    CHECK_CHECKBOX_BY_CSS = "check_checkbox_by_css"
    UNCHECK_CHECKBOX_BY_CSS = "uncheck_checkbox_by_css"

    # assertions / waits
    ASSERT_TEXT_PRESENT = "assert_text_present"
    ASSERT_ELEMENT_PRESENT_BY_CSS = "assert_element_present_by_css"
    ASSERT_URL_CONTAINS = "assert_url_contains"
    WAIT_FOR_ELEMENT_BY_CSS = "wait_for_element_by_css"

    # misc
    TAKE_SCREENSHOT = "take_screenshot"
    REFRESH_PAGE = "refresh_page"
    ASSERT_ELEMENT_TEXT_BY_CSS = "assert_element_text_by_css"
    CLICK_IF_PRESENT_BY_ID = "click_if_present_by_id"