"""Day21 周复盘：命令行 ChatGPT —— 把这周学的拼成一个能用的工具

跑法（交互模式，自己聊）：
    .venv\\Scripts\\python.exe -X utf8 code\\day21_cli_chat.py

跑法（演示模式，四轮自动对话，亲眼看见「历史是自己带的」）：
    .venv\\Scripts\\python.exe -X utf8 code\\day21_cli_chat.py --demo

这周学的每样东西，在这一个文件里都有对应：
  Day17  钥匙放 .env；回执先看 finish_reason，再看 content
  Day18  system 里写清楚它是谁、怎么说话（四件套）
  Day15  temperature 是个旋钮，聊天途中用 /temp 随时拧
  Day14  上下文窗口有限：历史条数和 token 消耗摆给你看
  新东西  多轮对话 = 你自己把历史每轮都发回去（模型本身什么都不记得）

交互模式里的命令：
  /reset    清空对话历史（system 设定保留）
  /temp 0.2 把温度改成 0.2（0~2 之间）
  /tokens   看累计花了多少 token
  /history  看当前历史有几条、各是什么
  /exit     退出
"""

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"

SYSTEM = (
    "你是一个命令行里的简洁助手。规则：\n"
    "1. 回答尽量短，能一句说清的不写两句。\n"
    "2. 不确定的事直接说不知道，不要编。\n"
    "3. 代码问题给最小可运行的示例，不要长篇解释。"
)


def load_key():
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if not env_file.exists():
        return None
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("DEEPSEEK_API_KEY="):
            return line.strip().split("=", 1)[1].strip()
    return None


def ask(key, messages, temperature):
    """发一轮请求。注意：messages 是全部历史，不是这一轮的话。"""
    body = {"model": MODEL, "messages": messages, "temperature": temperature}
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    choice = data["choices"][0]
    usage = data.get("usage") or {}
    return choice["message"]["content"], usage, choice.get("finish_reason")


def usage_line(usage):
    p = usage.get("prompt_tokens") or 0
    c = usage.get("completion_tokens") or 0
    return f"prompt {p} + completion {c} = {p + c}"


def demo(key):
    """四轮自动对话：亲眼验证「历史是自己带的，模型本身不记得」。"""
    temperature = 0.7
    history = [{"role": "system", "content": SYSTEM}]

    print("=" * 68)
    print("演示：先告诉它一个事实，再问它还记不记得")
    print("=" * 68)

    script = [
        "记住：我家猫叫豆沙，今年三岁。",
        "我家猫叫什么？几岁？",
    ]
    for i, text in enumerate(script, 1):
        history.append({"role": "user", "content": text})
        print(f"\n--- 第 {i} 轮 ---")
        print(f"你 > {text}")
        print(f"（这次发出去的历史：{len(history)} 条——你看，每轮都把全部历史重新发一遍）")
        reply, usage, fr = ask(key, history, temperature)
        history.append({"role": "assistant", "content": reply})
        warn = "" if fr == "stop" else f"  ⚠ finish_reason={fr}，话可能被截断"
        print(f"助手 > {reply}")
        print(f"  [{usage_line(usage)} tokens{warn}]")

    print()
    print("=" * 68)
    print("现在 /reset：清空历史，只保留 system 设定")
    print("=" * 68)
    history = [{"role": "system", "content": SYSTEM}]
    text = "我家猫叫什么？几岁？"
    history.append({"role": "user", "content": text})
    print(f"\n你 > {text}")
    print(f"（这次发出去的历史：{len(history)} 条——豆沙那两轮没了）")
    reply, usage, fr = ask(key, history, temperature)
    print(f"助手 > {reply}")
    print(f"  [{usage_line(usage)} tokens]")
    print()
    print("看明白了吗：reset 之后它就不知道了。不是它「失忆」——")
    print("是它本来就没有记忆，前两次能答对，是因为历史里带着答案。")


def chat(key):
    temperature = 0.7
    history = [{"role": "system", "content": SYSTEM}]
    total_tokens = 0

    print("命令行 ChatGPT（Day21 复盘版）")
    print("命令：/reset 清空历史｜/temp 0.2 调温度｜/tokens 看消耗｜/history 看历史｜/exit 退出")
    print("直接输入就开始聊。每轮发出去的都是全部历史，留意右下角的历史条数怎么涨。")

    while True:
        try:
            text = input("\n你 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n（退出）")
            break
        if not text:
            continue

        if text in ("/exit", "/quit"):
            break

        if text == "/reset":
            history = history[:1]
            print("（历史已清空，只保留 system 设定。再问它刚才说过的事，它就该不知道了。）")
            continue

        if text.startswith("/temp"):
            parts = text.split()
            try:
                temperature = float(parts[1])
                if not 0 <= temperature <= 2:
                    raise ValueError
                print(f"（温度已改为 {temperature}）")
            except (IndexError, ValueError):
                print("（用法：/temp 0.2，数字要在 0~2 之间）")
            continue

        if text == "/tokens":
            est = sum(len(m["content"]) for m in history) // 2
            print(f"（累计真实消耗：{total_tokens} tokens；当前历史估算约 {est} tokens）")
            continue

        if text == "/history":
            print(f"（当前历史 {len(history)} 条）")
            for i, m in enumerate(history):
                preview = m["content"].replace("\n", " ")[:40]
                print(f"  {i:>2} {m['role']:<9} {preview}")
            continue

        history.append({"role": "user", "content": text})
        try:
            reply, usage, fr = ask(key, history, temperature)
        except Exception as exc:
            history.pop()  # 这轮没成功，别把坏记录留在历史里
            print(f"调用失败：{type(exc).__name__} {exc}（这轮已从历史移除，可以重试）")
            continue

        history.append({"role": "assistant", "content": reply})
        total_tokens += (usage.get("prompt_tokens") or 0) + (usage.get("completion_tokens") or 0)
        warn = "" if fr == "stop" else f"  ⚠ finish_reason={fr}，话可能被截断"
        print(f"\n助手 > {reply}")
        print(f"  [{usage_line(usage)}｜累计 {total_tokens}｜历史 {len(history)} 条{warn}]")


def main():
    key = load_key()
    if not key:
        print("没找到钥匙，先按 Day17 把 .env 填好。")
        return
    if "--demo" in sys.argv:
        demo(key)
    else:
        chat(key)


if __name__ == "__main__":
    main()
