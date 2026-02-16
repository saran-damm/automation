from fastapi import FastAPI
from app.core.logging import configure_logging
from app.services.selenium.driver_factory import ChromeDriverFactory
from app.services.selenium.session_manager import SeleniumSessionManager
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.testcases import router as testcases_router
from app.api.v1.endpoints.execute_from_cases import router as execute_from_cases_router

configure_logging()

app = FastAPI(title="Selenium LLM POC")

driver_factory = ChromeDriverFactory()
session_manager = SeleniumSessionManager(driver_factory)


app.include_router(
    prefix="/api/v1",
    router=health_router,
)
app.include_router(
    testcases_router,
    prefix="/api/v1"
)
app.include_router(
    execute_from_cases_router,
    prefix="/api/v1"
)
@app.get("/")
def root():
    return {"status": "running"}