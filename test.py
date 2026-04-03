#!/usr/bin/env python3
"""
OpenClaw CLI Chat Tool - 使用 OpenAI 兼容 HTTP API 与 OpenClaw Gateway 对话
"""

import sys
from openai import OpenAI

# ============ 配置 ============
GATEWAY_URL = "http://192.168.1.105:18789/v1"
GATEWAY_TOKEN = "seborid"  # 替换为你的 gateway.auth.token
SESSION_ID = "cli-chat-session"       # 固定 session ID 实现持久化
MODEL = "openclaw/default"            # 使用默认 agent

def main():
    client = OpenAI(
        api_key=GATEWAY_TOKEN,
        base_url=GATEWAY_URL,
    )
    
    print("=" * 50)
    print("OpenClaw CLI Chat")
    print("=" * 50)
    print("输入消息进行对话，输入 'quit' 或 'exit' 退出")
    print("输入 'clear' 清除对话历史（开始新 session）")
    print("=" * 50)
    print()
    
    session_id = SESSION_ID
    
    while True:
        try:
            # 读取用户输入
            user_input = input("你: ").strip()
            
            if not user_input:
                continue
            
            # 命令处理
            if user_input.lower() in ("quit", "exit"):
                print("再见！")
                break
            
            if user_input.lower() == "clear":
                # 更换 session ID 来清除历史
                import time
                session_id = f"cli-chat-{int(time.time())}"
                print("已清除对话历史，开始新会话")
                print()
                continue
            
            # 发送消息并获取流式响应
            print("AI: ", end="", flush=True)
            
            stream = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": user_input}],
                user=session_id,
                stream=True,
            )
            
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    print(chunk.choices[0].delta.content, end="", flush=True)
            
            print()  # 换行
            print()
            
        except KeyboardInterrupt:
            print("\n再见！")
            break
        except Exception as e:
            print(f"\n错误: {e}")
            print()

if __name__ == "__main__":
    main()