import threading
from fastapi import FastAPI
from app.routes import router
from app.utils.config import settings
from app.utils.logging import configure_logging
from app.models import Base
from app.db import engine
from app.worker import Worker

configure_logging(settings.LOG_LEVEL)
app = FastAPI(title='BankNIFTY AI Agent (Paper/Live)')
app.include_router(router)

@app.on_event('startup')
def startup():
    Base.metadata.create_all(bind=engine)
    if settings.ENABLE_WORKER:
        t = threading.Thread(target=Worker().run_forever, daemon=True)
        t.start()

@app.get('/')
def root():
    return {'service': 'banknifty-ai', 'env': settings.ENV, 'mode': settings.TRADING_MODE}
