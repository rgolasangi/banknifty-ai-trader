from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Order, Position, Metric
from app.schemas import OrderIn, OrderOut, MetricsOut, ConfigOut
from app.services.execution import ExecutionService
from app.services.risk import RiskLimits
from app.utils.config import settings
router = APIRouter()

@router.get('/health')
def health():
    return {'ok': True, 'mode': settings.TRADING_MODE}

@router.get('/metrics', response_model=MetricsOut)
def metrics(db: Session = Depends(get_db)):
    from datetime import datetime
    day = datetime.utcnow().strftime('%Y-%m-%d')
    m = db.query(Metric).filter(Metric.day == day).first()
    return MetricsOut(pnl=m.pnl if m else 0.0, hit_rate=m.hit_rate if m else 0.0, trades=m.trades if m else 0)

@router.get('/positions')
def positions(db: Session = Depends(get_db)):
    pos = db.query(Position).filter_by(closed=False).all()
    return [{'symbol': p.symbol, 'qty': p.qty, 'avg_price': p.avg_price, 'open_ts': p.open_ts} for p in pos]

@router.post('/orders', response_model=OrderOut)
def submit_order(o: OrderIn, db: Session = Depends(get_db)):
    execsvc = ExecutionService()
    px = execsvc.execute(o.side, o.symbol, o.qty, o.price)
    status = px.get('status', 'FILLED' if settings.is_paper else 'SUBMITTED')
    rec = Order(side=o.side, symbol=o.symbol, qty=o.qty, price=px.get('price', o.price), status=status, meta=px)
    db.add(rec); db.commit(); db.refresh(rec)
    return OrderOut(id=rec.id, side=rec.side, symbol=rec.symbol, qty=rec.qty, price=rec.price, status=rec.status)

@router.get('/config', response_model=ConfigOut)
def get_config():
    r = RiskLimits()
    return ConfigOut(risk_max_lots=r.max_lots, risk_daily_loss=r.max_daily_loss, risk_trade_loss=r.max_trade_loss, no_new_trades_after=r.no_new_trades_after)
