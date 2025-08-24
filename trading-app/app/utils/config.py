from pydantic import BaseSettings, Field

class Settings(BaseSettings):
    ENV: str = Field('dev')
    PORT: int = Field(10000)
    LOG_LEVEL: str = Field('INFO')
    DB_URL: str = Field('sqlite:///./paper.db')
    TRADING_MODE: str = Field('PAPER')
    Z_API_KEY: str | None = None
    Z_API_SECRET: str | None = None
    Z_ACCESS_TOKEN: str | None = None
    ENABLE_WORKER: bool = True
    SYMBOL_BANKNIFTY: str = 'BANKNIFTY'
    RISK_MAX_LOTS: int = 2
    RISK_DAILY_LOSS: float = -5000.0
    RISK_TRADE_LOSS: float = -2000.0
    NO_NEW_TRADES_AFTER: str = '14:45'
    SLIPPAGE_BPS: float = 3.0
    FILL_LATENCY_MS: int = 150
    BROKERAGE_PER_ORDER: float = 20.0
    STT_RATE: float = 0.0005
    EXCH_TXN_RATE: float = 0.00055
    SEBI_RATE: float = 10/1e8
    GST_RATE: float = 0.18
    STAMP_RATE: float = 0.00003
    class Config:
        env_file = '.env'
    @property
    def is_paper(self) -> bool:
        return (self.TRADING_MODE or 'PAPER').upper() == 'PAPER'
    @property
    def is_live(self) -> bool:
        return not self.is_paper
settings = Settings()
