"""
memory_reader.py
使用 GLM-4-Flash 读取最近 N 天的完整对话历史，生成结构化摘要，
并将摘要写回 MEMORY.md 的 [AI总结] 区块。
"""

import os
import glob
from datetime import datetime, timedelta
from zhipuai import ZhipuAI
from config import GLM_API_KEY, GLM_MODEL, SESSIONS_DIR, MEMORY_FILE, RECENT_DAYS, PROJECTS_DIR


def load_recent_sessions(days: int = RECENT_DAYS) -> str:
    """读取最近 N 天的 session 文件，合并为一段文本。"""
    all_text = []
    for i in range(days - 1, -1, -1):
        date_str = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        path = os.path.join(SESSIONS_DIR, f"{date_str}.md")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            all_text.append(f"\n\n===== {date_str} =====\n{content}")

    return "\n".join(all_text) if all_text else ""


def load_projects() -> str:
    """读取 projects/ 下所有项目记忆文件。"""
    if not os.path.exists(PROJECTS_DIR):
        return ""
    texts = []
    for md_file in glob.glob(os.path.join(PROJECTS_DIR, "*.md")):
        with open(md_file, "r", encoding="utf-8") as f:
            texts.append(f"## 项目：{os.path.basename(md_file)}\n{f.read()}")
    return "\n\n".join(texts)


def generate_summary(raw_history: str, projects_info: str) -> str:
    """调用 GLM-4-Flash，生成结构化记忆摘要。"""
    client = ZhipuAI(api_key=GLM_API_KEY)

    system_prompt = """你是一个对话记忆整理助手。你的任务是分析用户与AI助手的历史对话，
提取关键信息，生成结构化的 Markdown 摘要，供下次会话恢复上下文使用。
输出必须包含以下章节（用中文）：
1. 当前进行中的项目（名称、状态、关键代码路径）
2. 重要技术决策（架构选择、工具选型、解决方案）
3. 待办事项（TODO列表，标明优先级）
4. 关键代码片段（最重要的函数/配置，保留原始代码）
5. 遇到的问题与解决方案
输出风格：简洁、信息密度高，便于快速恢复上下文。"""

    user_content = f"""以下是最近的完整对话历史和项目信息：

{f"=== 项目信息 ==={chr(10)}{projects_info}" if projects_info else ""}

=== 对话历史 ===
{raw_history if raw_history else "（暂无历史对话）"}

请生成结构化摘要。"""

    response = client.chat.completions.create(
        model=GLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        max_tokens=2000,
        temperature=0.3,
    )

    return response.choices[0].message.content


def update_memory_file(summary: str):
    """将 GLM 生成的摘要写入 MEMORY.md 的 [AI总结] 区块。"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    # 读取现有 MEMORY.md
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        original = f.read()

    # 替换或追加 AI总结区块
    ai_block_start = "## AI总结（自动生成）"
    ai_block = f"""{ai_block_start}
> 最后更新：{now}，由 GLM-4-Flash 自动生成

{summary}
"""

    if ai_block_start in original:
        # 替换已有区块
        before = original[:original.index(ai_block_start)]
        new_content = before + ai_block
    else:
        new_content = original.rstrip() + "\n\n" + ai_block

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"[memory_reader] MEMORY.md 已更新（{now}）")


def main():
    print("[memory_reader] 正在读取历史记忆...")
    history = load_recent_sessions()
    projects = load_projects()

    if not history and not projects:
        print("[memory_reader] 暂无历史记录，跳过摘要生成。")
        return

    print(f"[memory_reader] 读取到 {len(history)} 字符的历史，调用 GLM-4-Flash 生成摘要...")
    summary = generate_summary(history, projects)

    update_memory_file(summary)
    print("[memory_reader] 完成！")
    print("\n===== 摘要预览 =====")
    print(summary[:500] + ("..." if len(summary) > 500 else ""))


if __name__ == "__main__":
    main()
