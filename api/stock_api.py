import json
import os
from typing import Dict, Optional, Any
import akshare as ak
from datetime import datetime, timedelta

class StockDataAPI:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '..','data')
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def load_from_json(self, file_path: str) -> Optional[Dict[str, Any]]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data
        except FileNotFoundError:
            print(f"错误: 文件 {file_path} 不存在")
            return None
        except json.JSONDecodeError as e:
            print(f"错误: JSON解析失败 - {e}")
            return None
        except Exception as e:
            print(f"错误: 加载数据时发生异常 - {e}")
            return None

    def save_to_json(self, data: Dict[str, Any], file_path: str) -> bool:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"错误: 保存数据时发生异常 - {e}")
            return False

    def _get_stock_name(self, stock_code: str) -> str:
        try:
            df = ak.stock_individual_info_em(symbol=stock_code)
            for _, row in df.iterrows():
                if row['item'] == '股票简称':
                    return str(row['value'])
        except Exception:
            pass
        return stock_code

    def _format_volume(self, volume) -> str:
        wan_shou = float(volume) / 10000
        return f"{wan_shou:.1f}万手"

    def _format_amount(self, amount) -> str:
        yi = float(amount) / 100000000
        return f"{yi:.1f}亿"

    def _fetch_historical_data(self, stock_code: str) -> list:
        cache_path = os.path.join(self.data_dir, f'hist_{stock_code}.json')
        today = datetime.now().strftime('%Y-%m-%d')
        one_year_ago = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

        if os.path.exists(cache_path):
            with open(cache_path, 'r', encoding='utf-8') as f:
                cached = json.load(f)
            if cached:
                last_date = cached[-1]['date']
                if last_date >= today:
                    return cached
                start_date = last_date
                end_date = today
            else:
                start_date = one_year_ago
                end_date = today
                cached = []
        else:
            start_date = one_year_ago
            end_date = today
            cached = []

        try:
            df = ak.stock_zh_a_hist(symbol=stock_code, period="daily",
                                    start_date=start_date.replace('-', ''),
                                    end_date=end_date.replace('-', ''),
                                    adjust="qfq")
        except Exception as e:
            print(f"获取历史数据失败: {e}")
            return cached

        new_items = []
        for _, row in df.iterrows():
            item = {
                'date': str(row['日期'])[:10],
                'open': str(round(float(row['开盘']), 2)),
                'high': str(round(float(row['最高']), 2)),
                'low': str(round(float(row['最低']), 2)),
                'close': str(round(float(row['收盘']), 2)),
                'volume': self._format_volume(row['成交量']),
            }
            new_items.append(item)

        if new_items:
            existing_dates = {item['date'] for item in cached}
            for item in new_items:
                if item['date'] not in existing_dates:
                    cached.append(item)
            cached.sort(key=lambda x: x['date'])
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(cached, f, ensure_ascii=False, indent=2)

        return cached

    def fetch_real_time_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
        today = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(days=10)).strftime('%Y%m%d')

        try:
            df = ak.stock_zh_a_hist(symbol=stock_code, period="daily",
                                    start_date=start_date,
                                    end_date=today,
                                    adjust="qfq")
        except Exception as e:
            print(f"获取实时数据失败: {e}")
            return None

        if df is None or df.empty:
            print(f"未找到股票数据: {stock_code}")
            return None

        last = df.iloc[-1]
        if len(df) >= 2:
            prev = df.iloc[-2]
            prev_close = float(prev['收盘'])
        else:
            prev_close = float(last['开盘'])

        current_price = round(float(last['收盘']), 2)
        change_amount = round(current_price - prev_close, 2)
        change_percent = round(change_amount / prev_close * 100, 2) if prev_close else 0

        change_percent_str = f"+{change_percent}" if change_percent >= 0 else f"{change_percent}"
        change_amount_str = f"+{change_amount}" if change_amount >= 0 else f"{change_amount}"

        stock_name = self._get_stock_name(stock_code)
        historical_data = self._fetch_historical_data(stock_code)

        return {
            'stock_code': stock_code,
            'stock_name': stock_name,
            'current_price': str(current_price),
            'change_percent': change_percent_str,
            'change_amount': change_amount_str,
            'open_price': str(round(float(last['开盘']), 2)),
            'prev_close': str(round(prev_close, 2)),
            'high_price': str(round(float(last['最高']), 2)),
            'low_price': str(round(float(last['最低']), 2)),
            'volume': self._format_volume(last['成交量']),
            'amount': self._format_amount(last['成交额']),
            'timestamp': str(last['日期'])[:10],
            'historical_data': historical_data,
        }

    def load_example_data(self) -> Optional[Dict[str, Any]]:
        example_file = os.path.join(self.data_dir, 'example_data.json')
        return self.load_from_json(example_file)

    def validate_stock_data(self, data: Dict[str, Any]) -> bool:
        required_fields = [
            'stock_code', 'stock_name', 'current_price',
            'change_percent', 'change_amount'
        ]

        for field in required_fields:
            if field not in data:
                print(f"验证失败: 缺少必需字段 {field}")
                return False

        return True

    def get_stock_by_code(self, stock_code: str) -> Optional[Dict[str, Any]]:
        data = self.load_example_data()
        if data and data.get('stock_code') == stock_code:
            return data
        try:
            if os.path.exists(self.data_dir):
                for filename in os.listdir(self.data_dir):
                    if filename.endswith('.json') and filename.startswith('stock_'):
                        file_path = os.path.join(self.data_dir, filename)
                        data = self.load_from_json(file_path)
                        if data and data.get('stock_code') == stock_code:
                            return data
        except Exception as e:
            print(f"扫描数据文件出错: {e}")

        real_time_data = self.fetch_real_time_data(stock_code)
        if real_time_data:
            return real_time_data

        cache_path = os.path.join(self.data_dir, f'hist_{stock_code}.json')
        if os.path.exists(cache_path):
            try:
                with open(cache_path, 'r', encoding='utf-8') as f:
                    cached = json.load(f)
                if cached:
                    last = cached[-1]
                    prev = cached[-2] if len(cached) >= 2 else last
                    prev_close = float(prev['close'])
                    current_price = float(last['close'])
                    change_amount = round(current_price - prev_close, 2)
                    change_percent = round(change_amount / prev_close * 100, 2) if prev_close else 0
                    change_percent_str = f"+{change_percent}" if change_percent >= 0 else f"{change_percent}"
                    change_amount_str = f"+{change_amount}" if change_amount >= 0 else f"{change_amount}"
                    return {
                        'stock_code': stock_code,
                        'stock_name': stock_code,
                        'current_price': last['close'],
                        'change_percent': change_percent_str,
                        'change_amount': change_amount_str,
                        'open_price': last['open'],
                        'prev_close': str(round(prev_close, 2)),
                        'high_price': last['high'],
                        'low_price': last['low'],
                        'volume': last['volume'],
                        'amount': '--',
                        'timestamp': last['date'],
                        'historical_data': cached,
                    }
            except Exception as e:
                print(f"离线回退读取缓存失败: {e}")

        print(f"未找到股票代码: {stock_code}")
        return None
