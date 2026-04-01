import json
import os
from typing import Dict, Optional, Any, List
import akshare as ak
from datetime import datetime, timedelta


class StockDataAPI:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _history_path(self, stock_code: str) -> str:
        return os.path.join(self.data_dir, f'history_{stock_code}.json')

    def _to_tx_symbol(self, stock_code: str) -> str:
        if stock_code.startswith(('sh', 'sz', 'bj')):
            return stock_code
        if stock_code.startswith(('6', '9')):
            return f'sh{stock_code}'
        if stock_code.startswith(('0', '3')):
            return f'sz{stock_code}'
        if stock_code.startswith(('8', '4')):
            return f'bj{stock_code}'
        return f'sz{stock_code}'

    def _format_volume(self, volume) -> str:
        wan_shou = float(volume) / 10000
        return f"{wan_shou:.1f}万手"

    def _load_history(self, stock_code: str) -> List[dict]:
        path = self._history_path(stock_code)
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def _save_history(self, stock_code: str, data: list):
        path = self._history_path(stock_code)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _fetch_and_update(self, stock_code: str) -> list:
        cached = self._load_history(stock_code)
        today = datetime.now().strftime('%Y%m%d')
        symbol = self._to_tx_symbol(stock_code)

        if cached:
            last_date = cached[-1]['date'].replace('-', '')
            if last_date >= today:
                return cached
            start_date = last_date
        else:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y%m%d')

        try:
            df = ak.stock_zh_a_hist_tx(symbol=symbol,
                                       start_date=start_date, end_date=today,
                                       adjust="qfq")
        except Exception as e:
            print(f"获取历史数据失败: {e}")
            return cached

        new_items = []
        for _, row in df.iterrows():
            item = {
                'date': str(row['date'])[:10],
                'open': str(round(float(row['open']), 2)),
                'high': str(round(float(row['high']), 2)),
                'low': str(round(float(row['low']), 2)),
                'close': str(round(float(row['close']), 2)),
                'volume': self._format_volume(row['amount']),
            }
            new_items.append(item)

        if new_items:
            existing_dates = {item['date'] for item in cached}
            for item in new_items:
                if item['date'] not in existing_dates:
                    cached.append(item)
            cached.sort(key=lambda x: x['date'])
            self._save_history(stock_code, cached)

        return cached

    def get_stock_by_code(self, stock_code: str) -> Optional[Dict[str, Any]]:
        historical_data = self._fetch_and_update(stock_code)

        if not historical_data:
            return None

        today = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(days=10)).strftime('%Y%m%d')
        symbol = self._to_tx_symbol(stock_code)

        try:
            df = ak.stock_zh_a_hist_tx(symbol=symbol,
                                       start_date=start_date, end_date=today,
                                       adjust="qfq")
        except Exception as e:
            print(f"获取最新数据失败: {e}")
            df = None

        if df is not None and not df.empty:
            last = df.iloc[-1]
            prev_close = float(df.iloc[-2]['close']) if len(df) >= 2 else float(last['open'])
            current_price = round(float(last['close']), 2)
            open_price = round(float(last['open']), 2)
            high_price = round(float(last['high']), 2)
            low_price = round(float(last['low']), 2)
            volume = self._format_volume(last['amount'])
            timestamp = str(last['date'])[:10]
        else:
            last = historical_data[-1]
            prev = historical_data[-2] if len(historical_data) >= 2 else last
            prev_close = float(prev['close'])
            current_price = float(last['close'])
            open_price = float(last['open'])
            high_price = float(last['high'])
            low_price = float(last['low'])
            volume = last['volume']
            timestamp = last['date']

        change_amount = round(current_price - prev_close, 2)
        change_percent = round(change_amount / prev_close * 100, 2) if prev_close else 0
        change_percent_str = f"+{change_percent}" if change_percent >= 0 else f"{change_percent}"
        change_amount_str = f"+{change_amount}" if change_amount >= 0 else f"{change_amount}"

        return {
            'stock_code': stock_code,
            'stock_name': stock_code,
            'current_price': str(current_price),
            'change_percent': change_percent_str,
            'change_amount': change_amount_str,
            'open_price': str(round(open_price, 2)),
            'prev_close': str(round(prev_close, 2)),
            'high_price': str(round(high_price, 2)),
            'low_price': str(round(low_price, 2)),
            'volume': volume,
            'amount': '--',
            'timestamp': timestamp,
            'historical_data': historical_data,
        }
