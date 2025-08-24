# Strategy builder maps policy to concrete orders
from typing import List, Dict

def pick_strike_by_delta(chain: list[dict], target_delta: float, call: bool) -> dict:
    td = 0.2 + (abs(target_delta) * 0.3)
    desired = td if call else -td
    best = min(chain, key=lambda x: abs(x.get('delta', 0) - desired))
    return best

def build_orders(policy_decision: dict, chain: list[dict], lot_size: int = 25) -> List[Dict]:
    struct = policy_decision['structure']
    tenor = policy_decision['tenor']
    target = policy_decision['delta_target']
    c = [o for o in chain if o.get('tenor')==tenor]
    orders: List[Dict] = []
    if struct == 'Hold' or not c:
        return orders
    if struct == 'LongCall':
        leg = pick_strike_by_delta(c, target, call=True)
        orders.append({'side': 'BUY', 'symbol': leg['symbol'], 'qty': lot_size, 'price': leg.get('ltp', 0)})
    elif struct == 'LongPut':
        leg = pick_strike_by_delta(c, target, call=False)
        orders.append({'side': 'BUY', 'symbol': leg['symbol'], 'qty': lot_size, 'price': leg.get('ltp', 0)})
    elif struct == 'BullCallSpread':
        buy = pick_strike_by_delta(c, target, call=True)
        short_candidates = [x for x in c if x.get('is_call') and x.get('delta',0) < buy.get('delta',0)]
        if short_candidates:
            sell = min(short_candidates, key=lambda x: abs(x.get('delta',0) - (buy.get('delta',0)-0.15)))
            orders.append({'side': 'BUY', 'symbol': buy['symbol'], 'qty': lot_size, 'price': buy.get('ltp', 0)})
            orders.append({'side': 'SELL', 'symbol': sell['symbol'], 'qty': lot_size, 'price': sell.get('ltp', 0)})
    elif struct == 'BearPutSpread':
        buy = pick_strike_by_delta(c, target, call=False)
        short_candidates = [x for x in c if (not x.get('is_call')) and abs(x.get('delta',0)) < abs(buy.get('delta',0))]
        if short_candidates:
            sell = min(short_candidates, key=lambda x: abs(abs(x.get('delta',0)) - (abs(buy.get('delta',0))-0.15)))
            orders.append({'side': 'BUY', 'symbol': buy['symbol'], 'qty': lot_size, 'price': buy.get('ltp', 0)})
            orders.append({'side': 'SELL', 'symbol': sell['symbol'], 'qty': lot_size, 'price': sell.get('ltp', 0)})
    return orders
