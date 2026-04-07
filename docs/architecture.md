# AI Stock Vision - 项目架构文档

本文档包含项目的 Mermaid 流程图，涵盖架构总览、数据流程和类关系。

---

## 1. 整体架构图
![整体架构图](./1.png)
```mermaid
graph TB
    subgraph Entry["入口"]
        MAIN["__main__.py<br/>入口文件"]
    end

    subgraph GUI["GUI 层 (tkinter + matplotlib)"]
        SV["StockViewer<br/>主协调器"]

        subgraph Panels["面板 Panels"]
            SB["SidebarPanel<br/>搜索 + 自选股"]
            SI["StockInfoPanel<br/>股票信息展示"]
            CP["ChartPanel<br/>图表展示"]
            CC["ChatPanel<br/>AI 对话"]
            MP["MarketPanel<br/>市场总览(懒加载)"]
        end

        subgraph ChartManagers["图表管理器"]
            CM["ChartManager<br/>个股图表"]
            MCM["MarketChartManager<br/>市场2x2图表"]
        end

        CONST["constants.py<br/>颜色/字体"]
        STYLES["styles.py<br/>TTK样式"]
    end

    subgraph API["API 层"]
        SAPI["StockDataAPI<br/>股票数据"]
        MAPI["MarketDataAPI<br/>市场数据"]
        QL["QuickListManager<br/>自选股管理"]
        OC["OpenClawClient<br/>AI聊天客户端"]
    end

    subgraph External["外部服务"]
        AK["akshare<br/>股票数据源"]
        OAI["OpenAI 兼容 API<br/>frp-net.com:37886"]
        CACHE["本地缓存<br/>~/.ai_stock_vision/data/"]
    end

    MAIN -->|"创建 root"| SV
    SV --> SB
    SV --> SI
    SV --> CP
    SV --> CC
    SV --> MP
    CP --> CM
    MP --> MCM
    SB --> QL
    SB --> SAPI
    MP --> MAPI
    CC --> OC

    SAPI --> AK
    SAPI --> CACHE
    MAPI --> AK
    MAPI --> CACHE
    OC --> OAI
    QL --> CACHE

    CONST -.-> SB
    CONST -.-> SI
    CONST -.-> CP
    CONST -.-> MP
    STYLES -.-> SV
```

---

## 2. 数据流程图
![数据流图](./2.png)
```mermaid
flowchart TD
    subgraph 用户操作
        A["用户输入股票代码"]
        B["用户双击自选股"]
        C["用户点击'加入监控'"]
        D["用户切换图表类型/周期"]
        E["用户点击'总结新闻'"]
        F["用户切换到市场总览Tab"]
        G["用户点击'刷新市场数据'"]
    end

    subgraph StockViewer["StockViewer (协调器)"]
        SV_SEARCH["_on_stock_searched()"]
        SV_ADD["_on_add_to_quick_list()"]
        SV_TAB["_on_tab_changed()"]
    end

    subgraph API调用
        API1["StockDataAPI<br/>get_stock_by_code()"]
        API2["QuickListManager<br/>add_stock() / save()"]
        API3["OpenClawClient<br/>chat_stream()"]
        API4["MarketDataAPI<br/>get_sse/sector/area/hot()"]
    end

    subgraph 外部数据
        EXT1["akshare 库"]
        EXT2["OpenAI API"]
        EXT3["本地JSON缓存"]
    end

    subgraph 结果展示
        R1["StockInfoPanel<br/>更新股票信息"]
        R2["ChartPanel<br/>绘制K线/走势图"]
        R3["SidebarPanel<br/>自选股列表更新"]
        R4["ChatPanel<br/>AI流式回复"]
        R5["MarketPanel<br/>4张市场图表"]
    end

    %% 股票搜索流程
    A --> SV_SEARCH
    B --> SV_SEARCH
    SV_SEARCH --> API1
    API1 --> EXT1
    API1 --> EXT3
    EXT1 -->|"股票数据"| R1
    EXT3 -->|"缓存数据"| R1
    SV_SEARCH -->|"historical_data"| R2

    %% 加入监控流程
    C --> SV_ADD
    SV_ADD --> API2
    API2 --> EXT3
    API2 --> R3

    %% 图表切换
    D --> R2

    %% AI对话流程
    E --> API3
    API3 --> EXT2
    EXT2 -->|"流式文本"| R4

    %% 市场总览流程
    F --> SV_TAB
    SV_TAB -->|"首次访问才加载"| R5
    G --> API4
    API4 --> EXT1
    API4 --> R5
```

---

## 3. 类关系图
![类关系图](./3.png)
```mermaid
classDiagram
    class StockViewer {
        -_sidebar: SidebarPanel
        -_info_panel: StockInfoPanel
        -_chart_panel: ChartPanel
        -_chat_panel: ChatPanel
        -_market_panel: MarketPanel
        -_api: StockDataAPI
        -_notebook: ttk.Notebook
        +__init__(root)
        -_on_stock_searched(code)
        -_on_add_to_quick_list()
        -_on_tab_changed(event)
    }

    class SidebarPanel {
        -_on_stock_searched: Callable
        -_quick_list: QuickListManager
        -_api: StockDataAPI
        -_search_var: StringVar
        +__init__(parent, on_stock_searched)
        +add_stock(code, name)
        -_on_search()
        -_on_quick_list_select(code)
    }

    class StockInfoPanel {
        -_on_add_to_quick_list: Callable
        -current_data: dict
        +__init__(parent, on_add_to_quick_list)
        +update_display(data)
        +get_current_data() dict
    }

    class ChartPanel {
        -_chart_manager: ChartManager
        -historical_data: list
        -_current_chart_type: str
        -_current_period: str
        +__init__(parent)
        +update_chart(data)
        -_switch_chart_type(type)
        -_select_period(period)
    }

    class ChatPanel {
        -_client: OpenClawClient
        -_get_current_data: Callable
        -_chat_history: Text
        +__init__(parent, get_current_data)
        -_on_summary_news()
        -_on_manual_ask()
        -_stream_response(prompt)
        -_append_message(role, text)
    }

    class MarketPanel {
        -_chart_manager: MarketChartManager
        -_api: MarketDataAPI
        -_built: bool
        +__init__(parent)
        +is_built() bool
        +build_ui()
        +load_data()
        -_on_market_refresh()
    }

    class StockDataAPI {
        -cache_dir: Path
        +get_stock_by_code(code) dict
        +get_stock_from_cache(code) dict
        -_fetch_and_update(code)
        -_get_stock_info(code)
    }

    class MarketDataAPI {
        -_cache: dict
        -cache_dir: Path
        +get_sse_summary() DataFrame
        +get_xq_hot_follow() DataFrame
        +get_szse_sector_summary() DataFrame
        +get_szse_area_summary() DataFrame
    }

    class QuickListManager {
        -_listbox: Listbox
        -_stocks: list
        -_on_select: Callable
        +add_stock(code, name)
        +delete_selected()
        +on_double_click()
        +update_display()
        +load() / save()
    }

    class OpenClawClient {
        -base_url: str
        -token: str
        -session_id: str
        +chat_stream(prompt) Generator
        +clear_session()
    }

    class ChartManager {
        -_figure: Figure
        -_ax: Axes
        -_canvas: FigureCanvasTkAgg
        +update_chart(data, type, period)
        +draw_candlestick_chart(data)
        +draw_line_chart(data)
        -_on_chart_hover(event)
    }

    class MarketChartManager {
        -_figure: Figure
        -_axes: list
        +draw_sse_table(ax, data)
        +draw_xq_hot_follow(ax, data)
        +draw_sector_pie(ax, data)
        +draw_area_bar(ax, data)
        +refresh_all(data)
    }

    StockViewer --> SidebarPanel : owns
    StockViewer --> StockInfoPanel : owns
    StockViewer --> ChartPanel : owns
    StockViewer --> ChatPanel : owns
    StockViewer --> MarketPanel : owns (懒加载)
    StockViewer --> StockDataAPI : owns

    SidebarPanel --> QuickListManager : owns
    SidebarPanel --> StockDataAPI : owns
    ChartPanel --> ChartManager : owns
    ChatPanel --> OpenClawClient : owns
    MarketPanel --> MarketChartManager : owns
    MarketPanel --> MarketDataAPI : owns

    StockViewer ..> SidebarPanel : callback on_stock_searched
    StockViewer ..> StockInfoPanel : callback on_add_to_quick_list
    ChatPanel ..> StockInfoPanel : callback get_current_data
```

---

## 4. 主界面布局图
![主界面布局图](./4.png)
```mermaid
graph LR
    subgraph MainWindow["主窗口 (tk.Tk)"]
        direction TB

        subgraph Col0["列0: SidebarPanel"]
            direction TB
            S1["搜索框 + 查询按钮"]
            S2["自选股列表<br/>(QuickListManager)"]
            S3["添加/删除按钮"]
        end

        subgraph Col1["列1: Notebook"]
            direction TB
            subgraph Tab1["Tab: 个股行情"]
                direction TB
                T1A["StockInfoPanel<br/>股票名称/价格/涨跌"]
                T1B["ChartPanel<br/>K线图/走势线图<br/>1年/3月/1月/7天"]
            end
            subgraph Tab2["Tab: 市场总览"]
                direction TB
                T2A["MarketPanel (懒加载)"]
                T2B["2x2 市场图表"]
            end
        end

        subgraph Col2["列2: ChatPanel"]
            direction TB
            C1["总结新闻按钮"]
            C2["对话历史"]
            C3["手动提问输入框"]
        end
    end

    Col0 --- Col1 --- Col2
```

---

## 5. 缓存策略流程图
![缓存策略流程图](./5.png)
```mermaid
flowchart TD
    A["请求数据"] --> B{"内存缓存?"}
    B -->|是| C["返回内存缓存"]
    B -->|否| D{"磁盘缓存?"}
    D -->|是| E["加载磁盘缓存到内存"]
    E --> F{"数据是否过期?"}
    F -->|否| C
    F -->|是| G["调用 akshare API"]
    D -->|否| G
    G --> H{"API 成功?"}
    H -->|是| I["更新内存+磁盘缓存"]
    I --> J["返回新数据"]
    H -->|否| K{"有旧缓存?"}
    K -->|是| L["返回最新可用缓存"]
    K -->|否| M["返回错误"]
```
