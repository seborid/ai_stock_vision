"""
股票数据接口类
提供股票数据的加载、保存和API接口功能
"""
import json
import os
from typing import Dict, Optional, Any
from datetime import datetime


class StockDataAPI:
    """股票数据API类"""

    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), 'data')
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        """确保数据目录存在"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def load_from_json(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        从JSON文件加载股票数据

        Args:
            file_path: JSON文件路径

        Returns:
            包含股票数据的字典，如果加载失败返回None
        """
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
        """
        保存数据到JSON文件

        Args:
            data: 要保存的股票数据
            file_path: JSON文件路径

        Returns:
            保存成功返回True，失败返回False
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"错误: 保存数据时发生异常 - {e}")
            return False

    def fetch_real_time_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """
        获取实时股票数据（预留接口）

        Args:
            stock_code: 股票代码

        Returns:
            包含股票数据的字典，如果获取失败返回None

        Note:
            此方法为预留接口，可用于后续接入真实的股票API
            例如：
            - 新浪股票API
            - 腾讯股票API
            - 东方财富API
            - 或其他第三方数据源
        """
        # TODO: 实现真实的API调用
        # 示例实现框架：
        # try:
        #     import requests
        #     url = f"http://api.example.com/stock/{stock_code}"
        #     response = requests.get(url, timeout=10)
        #     if response.status_code == 200:
        #         return response.json()
        #     return None
        # except Exception as e:
        #     print(f"获取实时数据失败: {e}")
        #     return None

        print(f"提示: fetch_real_time_data 接口尚未实现真实API调用")
        return None

    def load_example_data(self) -> Optional[Dict[str, Any]]:
        """
        加载示例数据

        Returns:
            包含示例股票数据的字典，如果加载失败返回None
        """
        example_file = os.path.join(self.data_dir, 'example_data.json')
        return self.load_from_json(example_file)

    def validate_stock_data(self, data: Dict[str, Any]) -> bool:
        """
        验证股票数据的完整性

        Args:
            data: 股票数据字典

        Returns:
            数据有效返回True，否则返回False
        """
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
        """
        根据股票代码获取股票数据

        Args:
            stock_code: 股票代码

        Returns:
            包含股票数据的字典，如果未找到返回None
        """
        # 首先尝试从示例数据加载
        data = self.load_example_data()
        if data and data.get('stock_code') == stock_code:
            return data

        # 尝试从data目录下的其他JSON文件加载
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

        # 尝试从API获取实时数据
        real_time_data = self.fetch_real_time_data(stock_code)
        if real_time_data:
            return real_time_data

        print(f"未找到股票代码: {stock_code}")
        return None
