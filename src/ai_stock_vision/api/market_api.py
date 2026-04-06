import glob
import json
import os
import re
from typing import Dict, Optional, Any
from datetime import datetime, timedelta
import akshare as ak
import pandas as pd


class MarketDataAPI:
    """市场数据 API — 封装市场级 akshare 调用，按日期 JSON 缓存"""

    def __init__(self):
        self.data_dir = os.path.join(os.path.expanduser('~'), '.ai_stock_vision', 'data')
        self._ensure_data_dir()
        self._cache: Dict[str, Any] = {}
        self._data_dates: Dict[str, str] = {}

    def _ensure_data_dir(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _cache_path(self, prefix: str, date_key: str) -> str:
        return os.path.join(self.data_dir, f'{prefix}_{date_key}.json')

    def _load_cache(self, prefix: str, date_key: str) -> Optional[Any]:
        mem_key = f'{prefix}_{date_key}'
        if mem_key in self._cache:
            return self._cache[mem_key]
        path = self._cache_path(prefix, date_key)
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._cache[mem_key] = data
            return data
        return None

    def _save_cache(self, prefix: str, date_key: str, data: Any):
        mem_key = f'{prefix}_{date_key}'
        self._cache[mem_key] = data
        path = self._cache_path(prefix, date_key)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @staticmethod
    def _latest_trading_date() -> str:
        d = datetime.now()
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        return d.strftime('%Y%m%d')

    @staticmethod
    def _current_month_str() -> str:
        return datetime.now().strftime('%Y%m')

    def _get_latest_cached(self, prefix: str):
        """查找指定前缀的最新缓存文件，返回 (data, cache_suffix) 或 None"""
        pattern = os.path.join(self.data_dir, f'{prefix}_*.json')
        files = sorted(glob.glob(pattern), reverse=True)
        for path in files:
            basename = os.path.basename(path)
            suffix = basename[len(prefix) + 1:-5]  # 去掉 prefix_ 和 .json
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if data:
                    return data, suffix
            except Exception:
                continue
        return None

    @staticmethod
    def _format_date_for_display(cache_suffix: str) -> str:
        """将缓存后缀转为可读日期: 20260404→2026-04-04, 当年_202604→2026-04"""
        m = re.search(r'(\d{4})(\d{2})(\d{2})', cache_suffix)
        if m:
            return f'{m.group(1)}-{m.group(2)}-{m.group(3)}'
        m = re.search(r'(\d{4})(\d{2})', cache_suffix)
        if m:
            return f'{m.group(1)}-{m.group(2)}'
        return cache_suffix

    # ── 1. 沪市总貌 ───────────────────────────────────────
    def get_sse_summary(self) -> Optional[pd.DataFrame]:
        date_key = self._latest_trading_date()
        cached = self._load_cache('sse_summary', date_key)
        if cached:
            self._data_dates['sse_summary'] = self._format_date_for_display(date_key)
            return pd.DataFrame(cached)
        try:
            df = ak.stock_sse_summary()
            if df is not None and not df.empty:
                self._save_cache('sse_summary', date_key, df.to_dict(orient='records'))
                self._data_dates['sse_summary'] = self._format_date_for_display(date_key)
                return df
        except Exception as e:
            print(f"获取沪市总貌失败: {e}")
        latest = self._get_latest_cached('sse_summary')
        if latest:
            data, suffix = latest
            self._data_dates['sse_summary'] = self._format_date_for_display(suffix) + '(缓存)'
            print(f"使用历史缓存: sse_summary ({suffix})")
            return pd.DataFrame(data)
        return None

    # ── 2. 深市总貌 ───────────────────────────────────────
    def get_szse_summary(self, date: Optional[str] = None) -> Optional[pd.DataFrame]:
        if date is None:
            date = self._latest_trading_date()
        cached = self._load_cache('szse_summary', date)
        if cached:
            self._data_dates['szse_summary'] = self._format_date_for_display(date)
            return pd.DataFrame(cached)
        try:
            df = ak.stock_szse_summary(date='20260406')
            if df is not None and not df.empty:
                self._save_cache('szse_summary', date, df.to_dict(orient='records'))
                self._data_dates['szse_summary'] = self._format_date_for_display(date)
                return df
        except Exception as e:
            print(f"获取深市总貌失败: {e}")
        latest = self._get_latest_cached('szse_summary')
        if latest:
            data, suffix = latest
            self._data_dates['szse_summary'] = self._format_date_for_display(suffix) + '(缓存)'
            print(f"使用历史缓存: szse_summary ({suffix})")
            return pd.DataFrame(data)
        return None

    # ── 3. 行业板块成交 ──────────────────────────────────
    def get_szse_sector_summary(self, symbol: str = "当年",
                                date: Optional[str] = None) -> Optional[pd.DataFrame]:
        if date is None:
            date = self._current_month_str()
        cache_key = f'{symbol}_{date}'
        cached = self._load_cache('szse_sector', cache_key)
        if cached:
            self._data_dates['szse_sector'] = self._format_date_for_display(date)
            return pd.DataFrame(cached)
        try:
            df = ak.stock_szse_sector_summary(symbol=symbol, date="202603")
            if df is not None and not df.empty:
                self._save_cache('szse_sector', cache_key, df.to_dict(orient='records'))
                self._data_dates['szse_sector'] = self._format_date_for_display(date)
                return df
        except Exception as e:
            print(f"获取行业板块成交失败: {e}")
        latest = self._get_latest_cached('szse_sector')
        if latest:
            data, suffix = latest
            self._data_dates['szse_sector'] = self._format_date_for_display(suffix) + '(缓存)'
            print(f"使用历史缓存: szse_sector ({suffix})")
            return pd.DataFrame(data)
        return None

    # ── 4. 地区交易排名 ──────────────────────────────────
    def get_szse_area_summary(self, date: Optional[str] = None) -> Optional[pd.DataFrame]:
        if date is None:
            date = self._current_month_str()
        cached = self._load_cache('szse_area', date)
        if cached:
            self._data_dates['szse_area'] = self._format_date_for_display(date)
            return pd.DataFrame(cached)
        try:
            df = ak.stock_szse_area_summary(date='202603')
            if df is not None and not df.empty:
                self._save_cache('szse_area', date, df.to_dict(orient='records'))
                self._data_dates['szse_area'] = self._format_date_for_display(date)
                return df
        except Exception as e:
            print(f"获取地区交易排名失败: {e}")
        latest = self._get_latest_cached('szse_area')
        if latest:
            data, suffix = latest
            self._data_dates['szse_area'] = self._format_date_for_display(suffix) + '(缓存)'
            print(f"使用历史缓存: szse_area ({suffix})")
            return pd.DataFrame(data)
        return None
