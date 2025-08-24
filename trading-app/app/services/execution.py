import time
from dataclasses import dataclass
from typing import Dict, Any
from app.utils.config import settings
from broker.zerodha_client import kite_rest

@dataclass
class PaperExecution:
    slippage_bps: float = settings.SLIPPAGE_BPS
    latency_ms: int = settings.FILL_LATENCY_MS

    def _apply_slippage(self, price: float, side: str) -> float:
        adj = price * (self.slippage_bps / 10000.0)
        return price + adj if side.upper() == 'BUY' else price - adj

    def execute(self, side: str, symbol: str, qty: int, price: float) -> dict:
        time.sleep(self.latency_ms / 1000.0)
        fill_price = self._apply_slippage(price, side)
        return {'side': side, 'symbol': symbol, 'qty': qty, 'price': float(fill_price), 'status': 'FILLED', 'mode': 'PAPER'}

class LiveExecution:
    def __init__(self):
        self.kite = kite_rest()

    def execute(self, side: str, symbol: str, qty: int, price: float) -> Dict[str, Any]:
        try:
            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NFO,
                tradingsymbol=symbol,
                transaction_type=self.kite.TRANSACTION_TYPE_BUY if side.upper()=='BUY' else self.kite.TRANSACTION_TYPE_SELL,
                quantity=qty,
                product=self.kite.PRODUCT_MIS,
                order_type=self.kite.ORDER_TYPE_MARKET if price <= 0 else self.kite.ORDER_TYPE_LIMIT,
                price=price if price > 0 else None,
                validity=self.kite.VALIDITY_DAY,
            )
            return {'status': 'SUBMITTED', 'order_id': order_id, 'side': side, 'symbol': symbol, 'qty': qty, 'price': price, 'mode': 'LIVE'}
        except Exception as e:
            return {'status': 'ERROR', 'error': str(e), 'side': side, 'symbol': symbol, 'qty': qty, 'price': price, 'mode': 'LIVE'}

class ExecutionService:
    def __init__(self):
        self.impl = PaperExecution() if settings.is_paper else LiveExecution()

    def execute(self, side: str, symbol: str, qty: int, price: float) -> Dict[str, Any]:
        return self.impl.execute(side, symbol, qty, price)
