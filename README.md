# 股票行情查看器

一个基于Python tkinter和matplotlib的股票行情查看应用程序，支持显示股票基本信息和K线图/走势线图。

## 功能特性

- 📊 **实时行情显示**：显示股票名称、代码、当前价格、涨跌幅、涨跌额
- 📈 **K线图**：使用matplotlib绘制专业的K线图（红涨绿跌）
- 📉 **走势线图**：显示收盘价走势
- 🎨 **中国股市标准**：红色表示上涨，绿色表示下跌
- 💾 **数据接口**：支持JSON数据导入，预留API接口
- 🔄 **图表切换**：支持K线图和线图之间切换

## 环境要求

- Python 3.10+
- matplotlib >= 3.5.0
- tkinter（Python标准库，无需额外安装）

## 安装依赖

```bash
# 确保在conda的bdv环境中
conda activate bdv

# 安装matplotlib
pip install matplotlib
```

或者使用requirements.txt：

```bash
pip install -r requirements.txt
```

## 使用方法

### 启动程序

```bash
python main.py
```

### 程序功能

1. **查看默认股票**
   - 程序启动时会自动加载示例数据（贵州茅台 600519）

2. **查询其他股票**
   - 在"股票代码"输入框中输入6位股票代码
   - 点击"查询"按钮
   - 当前仅支持示例数据，可在`data/example_data.json`中添加更多股票

3. **切换图表**
   - 点击"K线图"按钮查看K线图
   - 点击"走势线图"按钮查看价格走势线图

## 项目结构

```
/Users/seborid/python/bdv/
├── main.py                    # 主程序入口
├── stock_viewer.py            # Tkinter界面类（包含matplotlib图表）
├── stock_api.py               # 数据接口类
├── requirements.txt           # 依赖列表
├── data/                      # 数据目录
│   └── example_data.json      # 示例数据文件
└── README.md                  # 说明文档
```

## 数据格式

JSON数据格式示例（参见`data/example_data.json`）：

```json
{
  "stock_code": "600519",
  "stock_name": "贵州茅台",
  "current_price": "1650.00",
  "change_percent": "+1.23",
  "change_amount": "+20.00",
  "open_price": "1630.00",
  "prev_close": "1630.00",
  "high_price": "1660.00",
  "low_price": "1625.00",
  "volume": "2.5万手",
  "amount": "40.8亿",
  "timestamp": "2026-03-25 08:29:02",
  "historical_data": [
    {
      "date": "2026-03-18",
      "open": "1600.00",
      "high": "1620.00",
      "low": "1595.00",
      "close": "1615.00",
      "volume": "2.1万手"
    }
  ]
}
```

## 扩展功能

### 接入真实API

在`stock_api.py`的`fetch_real_time_data()`方法中实现真实的API调用：

```python
def fetch_real_time_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
    # 实现真实的API调用
    import requests
    url = f"http://api.example.com/stock/{stock_code}"
    response = requests.get(url)
    return response.json()
```

### 添加更多股票

在`data/`目录下创建更多的JSON文件，或在`stock_api.py`中扩展数据加载逻辑。

## 颜色说明

- 🔴 **红色 (#FF0000)**：股票价格上涨
- 🟢 **绿色 (#00FF00)**：股票价格下跌
- ⚪ **灰色 (#808080)**：股票价格持平

## 注意事项

- matplotlib中文字体支持：程序会自动尝试使用系统字体
- 如需显示中文图表，请确保系统中有中文字体（如Arial Unicode MS、SimHei等）
- 程序为演示版本，使用的是静态JSON数据

## 开发说明

### 核心类

1. **StockDataAPI** (`stock_api.py`)
   - 数据加载和保存
   - 数据验证
   - API接口预留

2. **StockViewer** (`stock_viewer.py`)
   - Tkinter GUI界面
   - matplotlib图表绘制
   - K线图和线图实现

### 图表实现

- **K线图**：使用matplotlib的Rectangle和Line2D自定义绘制
- **线图**：使用matplotlib的plot函数绘制
- **颜色标准**：遵循中国股市红涨绿跌标准

## 许可证

MIT License
