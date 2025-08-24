from pydantic import BaseModel

class OrderIn(BaseModel):
    side: str
    symbol: str
    qty: int
    price: float

class OrderOut(OrderIn):
    id: int
    status: str

class MetricsOut(BaseModel):
    pnl: float
    hit_rate: float
    trades: int

class ConfigOut(BaseModel):
    risk_max_lots: int
    risk_daily_loss: float
    risk_trade_loss: float
    no_new_trades_after: str
