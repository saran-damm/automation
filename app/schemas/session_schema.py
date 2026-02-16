from pydantic import BaseModel, HttpUrl


class LoginRequest(BaseModel):
    url: HttpUrl
    username: str
    password: str


class LoginResponse(BaseModel):
    session_id: str
    current_url: str
    page_title: str
    login_success: bool