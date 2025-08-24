import logging, time
from datetime import datetime
from sqlalchemy.orm import Session
import numpy as np
from app.db import SessionLocal
from app.models import Order, Position, Metric
from app.services.policy import Policy
from app.services.execution import ExecutionService
from app.services.risk import RiskLimits, Costs
from app.services.strategy_builder import build_orders
from app.utils.config import settings

class Worker:
    def __init__(self):
        self.log = logging.getLogger('worker')
        self.policy = Policy()
        self.exec = ExecutionService()
        self.risk = RiskLimits()
        self.costs = Costs()
        self.feature_state = np.zeros(8, dtype=np.float32)

    def features_from_snapshot(self) -> np.ndarray:
        return self.feature_state

    def get_option_chain(self):
        base = 'BANKNIFTY25SEP'
        chain = []
        for k in [48000, 48500, 49000]:
            d = {48000: 0.30, 48500: 0.20, 49000: 0.10}[k]
            chain.append({'symbol': f'{base}{k}CE','ltp':100.0+(49000-k)*0.2,'delta':d,'is_call':True,'tenor':'near'})
        for k in [48000, 47500, 47000]:
            d = {48000: -0.30, 47500: -0.20, 47000: -0.10}[k]
            chain.append({'symbol': f'{base}{k}PE','ltp':95.0+(k-47000)*0.2,'delta':d,'is_call':False,'tenor':'near'})
        return chain

    def pnl_today(self, db: Session) -> float:
        day = datetime.utcnow().strftime('%Y-%m-%d')
        m = db.query(Metric).filter(Metric.day == day).first()
        return m.pnl if m else 0.0

    def run_forever(self):
        while True:
            try:
                with SessionLocal() as db:
                    feats = self.features_from_snapshot()
                    decision = self.policy.act(feats)
                    chain = self.get_option_chain()
                    orders = build_orders(decision, chain, lot_size=min(25 * self.risk.max_lots, 25))
                    if not orders:
                        time.sleep(1.0); continue
                    if not self.risk.trading_window_ok():
                        self.log.info('no_new_trades_after cutoff reached, skipping'); time.sleep(1.0); continue
                    if self.pnl_today(db) <= self.risk.max_daily_loss:
                        self.log.warning('Daily loss limit breached. Halting new trades.'); time.sleep(5.0); continue
                    for o in orders:
                        px = self.exec.execute(o['side'], o['symbol'], o['qty'], o['price'])
                        status = px.get('status', 'FILLED' if settings.is_paper else 'SUBMITTED')
                        rec = Order(side=o['side'], symbol=o['symbol'], qty=o['qty'], price=px.get('price', o['price']), status=status, meta={'policy': decision, 'exec': px})
                        db.add(rec)
                    db.commit()
                    self.log.info(f'Placed {len(orders)} orders ({settings.TRADING_MODE}).')
            except Exception as e:
                self.log.exception('Worker loop error: %s', e)
                time.sleep(2.0)
