import os
from kiteconnect import KiteConnect, KiteTicker
from app.utils.config import settings

_kite = None
_ticker = None

def kite_rest() -> KiteConnect:
    global _kite
    if _kite is None:
        api_key = os.getenv('Z_API_KEY') or settings.Z_API_KEY
        access_token = os.getenv('Z_ACCESS_TOKEN') or settings.Z_ACCESS_TOKEN
        if not api_key or not access_token:
            raise RuntimeError('Set Z_API_KEY and Z_ACCESS_TOKEN for LIVE mode')
        _kite = KiteConnect(api_key=api_key)
        _kite.set_access_token(access_token)
    return _kite

def kite_ticker() -> KiteTicker:
    global _ticker
    if _ticker is None:
        api_key = os.getenv('Z_API_KEY') or settings.Z_API_KEY
        access_token = os.getenv('Z_ACCESS_TOKEN') or settings.Z_ACCESS_TOKEN
        _ticker = KiteTicker(api_key, access_token)
    return _ticker
