import tkinter as tk
from tkinter import ttk
import threading
from typing import Callable, Optional, Dict, Any

from ..constants import COLORS
from ...api.openclaw_client import OpenClawClient


class ChatPanel:
    """AI 聊天面板 — 完全自包含，仅通过回调获取当前股票数据"""

    def __init__(self, parent: tk.Widget, root: tk.Tk,
                 get_current_data: Callable[[], Optional[Dict[str, Any]]]):
        self._root = root
        self._get_current_data = get_current_data
        self._chat_responding = False
        self._openclaw = OpenClawClient()
        self._build_ui(parent)

    # ── UI 构建 ─────────────────────────────────────────

    def _build_ui(self, parent: tk.Widget):
        chat_panel = tk.Frame(parent, bg=COLORS['chat_bg'],
                              highlightbackground=COLORS['chat_border'],
                              highlightthickness=1)
        chat_panel.grid(row=0, column=2, sticky=(tk.W, tk.E, tk.N, tk.S),
                        padx=(5, 0))
        chat_panel.columnconfigure(0, weight=1)
        chat_panel.rowconfigure(1, weight=1)

        # Header
        header = tk.Label(
            chat_panel,
            text="OpenClaw AI 助手",
            font=('Arial', 13, 'bold'),
            bg=COLORS['chat_bg'], fg=COLORS['text_primary'],
            pady=10
        )
        header.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # Chat display
        chat_display_frame = tk.Frame(chat_panel, bg=COLORS['chat_bg'])
        chat_display_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S),
                                padx=5)
        chat_display_frame.columnconfigure(0, weight=1)
        chat_display_frame.rowconfigure(0, weight=1)

        self._chat_scroll = ttk.Scrollbar(chat_display_frame)
        self._chat_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))

        self._chat_display = tk.Text(
            chat_display_frame,
            wrap=tk.WORD,
            width=25,
            state='disabled',
            font=('Arial', 11),
            bg=COLORS['chat_bg'],
            fg=COLORS['text_primary'],
            relief='flat',
            yscrollcommand=self._chat_scroll.set,
            padx=8, pady=8
        )
        self._chat_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self._chat_scroll.config(command=self._chat_display.yview)

        self._chat_display.tag_configure('user_msg', foreground=COLORS['chat_user'])
        self._chat_display.tag_configure('ai_msg', foreground=COLORS['chat_ai'])

        # Button frame
        button_frame = tk.Frame(chat_panel, bg=COLORS['chat_bg'])
        button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=5, pady=(5, 5))

        tk.Button(
            button_frame,
            text="总结新闻",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=self._summarize_news
        ).pack(side=tk.LEFT, padx=(0, 5))

        tk.Button(
            button_frame,
            text="手动提问",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=self._ask_question
        ).pack(side=tk.LEFT)

        # Input frame
        input_frame = tk.Frame(chat_panel, bg=COLORS['chat_bg'])
        input_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), padx=5, pady=(0, 5))
        input_frame.columnconfigure(0, weight=1)

        self._chat_entry = tk.Entry(
            input_frame,
            font=('Arial', 11),
            relief='flat',
            bg='#f8f9fa'
        )
        self._chat_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5), ipady=6)

        tk.Button(
            input_frame,
            text="发送",
            font=('Arial', 10),
            bg=COLORS['primary'], fg='white',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=self._send_message
        ).grid(row=0, column=1)

        self._chat_entry.bind('<Return>', lambda e: self._send_message())

        # Welcome message
        self._append_message('ai_msg', '你好！我是 OpenClaw AI 助手，可以帮你总结股票新闻。')

    # ── 内部方法 ─────────────────────────────────────────

    def _append_message(self, tag, text):
        self._chat_display.config(state='normal')
        self._chat_display.insert(tk.END, text + '\n\n', tag)
        self._chat_display.config(state='disabled')
        self._chat_display.see(tk.END)

    def _send_message(self):
        text = self._chat_entry.get().strip()
        if not text or self._chat_responding:
            return
        self._chat_entry.delete(0, tk.END)
        self._append_message('user_msg', f'你: {text}')
        self._stream_response(text)

    def _summarize_news(self):
        if self._chat_responding:
            return
        data = self._get_current_data()
        if not data:
            self._append_message('ai_msg', '请先查询一只股票，我再为你总结新闻。')
            return
        stock_name = data.get('stock_name', '')
        stock_code = data.get('stock_code', '')
        prompt = f"请总结以下股票的最新新闻：{stock_name}（{stock_code}）"
        self._append_message('user_msg', f'总结新闻: {stock_name}')
        self._stream_response(prompt)

    def _stream_response(self, user_message: str):
        self._chat_responding = True
        self._chat_display.config(state='normal')
        self._chat_display.insert(tk.END, 'AI: ', 'ai_msg')
        self._chat_display.config(state='disabled')

        def _worker():
            try:
                for chunk in self._openclaw.chat_stream(user_message):
                    self._root.after(0, self._append_chunk, chunk)
            except Exception as e:
                self._root.after(0, self._append_chunk, f"\n[错误: {e}]")
            finally:
                self._root.after(0, self._finish_response)

        threading.Thread(target=_worker, daemon=True).start()

    def _append_chunk(self, text: str):
        self._chat_display.config(state='normal')
        self._chat_display.insert(tk.END, text, 'ai_msg')
        self._chat_display.config(state='disabled')
        self._chat_display.see(tk.END)

    def _finish_response(self):
        self._chat_display.config(state='normal')
        self._chat_display.insert(tk.END, '\n\n', 'ai_msg')
        self._chat_display.config(state='disabled')
        self._chat_display.see(tk.END)
        self._chat_responding = False

    def _ask_question(self):
        self._chat_entry.focus_set()
