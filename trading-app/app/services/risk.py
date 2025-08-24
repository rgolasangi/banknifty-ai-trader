from dataclasses import dataclass
from datetime import datetime, time
from app.utils.config import settings

@dataclass
class Costs:
    brokerage_per_order: float = settings.BROKERAGE_PER_ORDER
    stt_rate: float = settings.STT_RATE
    exch_txn_rate: float = settings.EXCH_TXN_RATE
    sebi_rate: float = settings.SEBI_RATE
    gst_rate: float = settings.GST_RATE
    stamp_rate: float = settings.STAMP_RATE

    def charges(self, turnover_buy: float, turnover_sell: float, orders: int):
        brokerage = self.brokerage_per_order * orders
        stt = self.stt_rate * turnover_sell
        exch = self.exch_txn_rate * (turnover_buy + turnover_sell)
        sebi = self.sebi_rate * (turnover_buy + turnover_sell)
        gst = self.gst_rate * (brokerage + exch)
        stamp = self.stamp_rate * turnover_buy
        total = brokerage + stt + exch + sebi + gst + stamp
        return {'brokerage': brokerage, 'stt': stt, 'exch': exch, 'sebi': sebi, 'gst': gst, 'stamp': stamp, 'total': total}

@dataclass
class RiskLimits:
    max_lots: int = settings.RISK_MAX_LOTS
    max_daily_loss: float = settings.RISK_DAILY_LOSS
    max_trade_loss: float = settings.RISK_TRADE_LOSS
    no_new_trades_after: str = settings.NO_NEW_TRADES_AFTER

    def trading_window_ok(self) -> bool:
        try:
            hh, mm = map(int, self.no_new_trades_after.split(':'))
            cutoff = time(hh, mm)
        except Exception:
            cutoff = time(14, 45)
        now = datetime.now().time()
        return now < cutoff
