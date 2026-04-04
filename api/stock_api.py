import json
import os
import ast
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

    def _info_path(self, stock_code: str) -> str:
        return os.path.join(self.data_dir, f'info_{stock_code}.json')

    def _now_path(self, stock_code: str) -> str:
        return os.path.join(self.data_dir, f'now_{stock_code}.json')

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

    def _to_xq_symbol(self, stock_code: str) -> str:
        code = self._strip_prefix(stock_code)
        if code.startswith(('6', '9')):
            return f'SH{code}'
        if code.startswith(('0', '3')):
            return f'SZ{code}'
        if code.startswith(('8', '4')):
            return f'BJ{code}'
        return f'SZ{code}'

    def _strip_prefix(self, stock_code: str) -> str:
        for prefix in ('sh', 'sz', 'bj', 'SH', 'SZ', 'BJ'):
            if stock_code.startswith(prefix):
                return stock_code[len(prefix):]
        return stock_code

    def _format_volume(self, volume) -> str:
        wan_shou = float(volume) / 10000
        return f"{wan_shou:.1f}万手"

    def _format_market_cap(self, value) -> str:
        yi = float(value) / 100000000
        return f"{yi:.2f}亿"

    def _parse_industry(self, raw) -> str:
        try:
            d = ast.literal_eval(str(raw))
            return d.get('ind_name', '--')
        except Exception:
            return str(raw) if raw and raw != 'None' else '--'

    def _get_stock_info(self, stock_code: str) -> dict:
        code = self._strip_prefix(stock_code)
        path = self._info_path(code)

        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)

        try:
            symbol = self._to_xq_symbol(code)
            df = ak.stock_individual_basic_info_xq(symbol=symbol)
            info = {}
            for _, row in df.iterrows():
                info[row['item']] = row['value']
            result = {
                'stock_name': info.get('org_short_name_cn', code),
                'industry': self._parse_industry(info.get('affiliate_industry', '--')),
                'total_market_cap': '--',
            }
        except Exception:
            result = {
                'stock_name': code,
                'industry': '--',
                'total_market_cap': '--',
            }

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        return result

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
        stock_info = self._get_stock_info(stock_code)
        historical_data = self._fetch_and_update(stock_code)

        if not historical_data:
            return None

        today = datetime.now().strftime('%Y%m%d')
        last_date = historical_data[-1]['date'].replace('-', '')

        # 历史数据已是最新（包含今天），直接用缓存，不再额外请求
        if last_date >= today and len(historical_data) >= 2:
            last = historical_data[-1]
            prev = historical_data[-2]
            current_price = float(last['close'])
            prev_close = float(prev['close'])
            open_price = float(last['open'])
            high_price = float(last['high'])
            low_price = float(last['low'])
            volume = last['volume']
            timestamp = last['date']
        else:
            # 缓存不是今天，才发请求获取最新数据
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
            'stock_name': stock_info['stock_name'],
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
            'industry': stock_info['industry'],
            'total_market_cap': stock_info['total_market_cap'],
        }

    def get_stock_from_cache(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """仅从本地缓存读取股票数据，不发网络请求"""
        code = self._strip_prefix(stock_code)

        # 读取 info 缓存
        info_path = self._info_path(code)
        if not os.path.exists(info_path):
            return None
        with open(info_path, 'r', encoding='utf-8') as f:
            stock_info = json.load(f)

        # 读取 history 缓存
        historical_data = self._load_history(code)
        if not historical_data or len(historical_data) < 2:
            return None

        last = historical_data[-1]
        prev = historical_data[-2]
        current_price = float(last['close'])
        prev_close = float(prev['close'])

        change_amount = round(current_price - prev_close, 2)
        change_percent = round(change_amount / prev_close * 100, 2) if prev_close else 0
        change_percent_str = f"+{change_percent}" if change_percent >= 0 else f"{change_percent}"
        change_amount_str = f"+{change_amount}" if change_amount >= 0 else f"{change_amount}"

        return {
            'stock_code': stock_code,
            'stock_name': stock_info['stock_name'],
            'current_price': str(current_price),
            'change_percent': change_percent_str,
            'change_amount': change_amount_str,
            'open_price': last['open'],
            'prev_close': str(prev_close),
            'high_price': last['high'],
            'low_price': last['low'],
            'volume': last['volume'],
            'amount': '--',
            'timestamp': last['date'],
            'historical_data': historical_data,
            'industry': stock_info['industry'],
            'total_market_cap': stock_info.get('total_market_cap', '--'),
        }

    def fetch_all_realtime(self):
        """调用 akshare 获取全市场 A 股实时行情，返回 DataFrame"""
        import pandas as pd
        try:
            df = ak.stock_zh_a_spot_em()
            return df
        except Exception as e:
            print(f"获取实时行情失败: {e}")
            return pd.DataFrame()

    def save_realtime_snapshot(self, df, stock_codes: List[str]) -> Dict[str, dict]:
        """从全量 DataFrame 中提取指定股票的实时数据，追加写入 now_{code}.json"""
        if df.empty:
            return {}

        today = datetime.now().strftime('%Y-%m-%d')
        now_time = datetime.now().strftime('%H:%M:%S')
        results = {}

        for code in stock_codes:
            stripped = self._strip_prefix(code)
            row = df[df['代码'] == stripped]
            if row.empty:
                continue

            r = row.iloc[0]
            price = round(float(r.get('最新价', 0)), 2)
            volume = int(float(r.get('成交量', 0)))
            amount = float(r.get('成交额', 0))
            avg_price = round(amount / volume, 2) if volume > 0 else price
            name = str(r.get('名称', code))

            path = self._now_path(stripped)

            # 读取已有数据
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    existing = json.load(f)
            else:
                existing = None

            # 日期不同则覆盖
            if existing is None or existing.get('date') != today:
                data = {
                    'code': stripped,
                    'name': name,
                    'date': today,
                    'points': []
                }
            else:
                data = existing

            # 追加当前时间点
            data['points'].append({
                'time': now_time,
                'price': price,
                'volume': volume,
                'avg_price': avg_price,
            })

            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            results[code] = {
                'code': stripped,
                'name': name,
                'price': price,
                'change_percent': round(float(r.get('涨跌幅', 0)), 2),
                'change_amount': round(float(r.get('涨跌额', 0)), 2),
            }

        return results

    def load_realtime_data(self, stock_code: str) -> Optional[dict]:
        """读取 now_{code}.json 实时数据"""
        stripped = self._strip_prefix(stock_code)
        path = self._now_path(stripped)
        if not os.path.exists(path):
            return None
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
