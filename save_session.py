"""
save_session.py
将本次对话内容以结构化 Markdown 格式保存到 sessions/YYYY-MM-DD.md，
并自动 git commit & push 到云端仓库。

用法：
  python save_session.py --user "用户问题" --assistant "Claude回答" [--code "代码片段"]
  或直接编辑 session 文件后调用 push_to_cloud()
"""

import os
import sys
import subprocess
import argparse
from datetime import datetime
from config import SESSIONS_DIR, PROJECTS_DIR, GIT_REPO_DIR


def get_session_path(date_str: str = None) -> str:
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    os.makedirs(SESSIONS_DIR, exist_ok=True)
    return os.path.join(SESSIONS_DIR, f"{date_str}.md")


def append_exchange(user_msg: str, assistant_msg: str, code: str = "", tags: list = None):
    """将一次问答追加到今天的 session 文件。"""
    path = get_session_path()
    now = datetime.now().strftime("%H:%M:%S")
    tag_str = f"\n**标签**: {', '.join(tags)}" if tags else ""

    entry = f"""
---
### [{now}] 用户
{user_msg}

### [{now}] Claude
{assistant_msg}
{tag_str}
"""
    if code:
        entry += f"""
**代码片段**:
```
{code}
```
"""

    # 如果文件不存在，先写标题
    if not os.path.exists(path):
        date_str = datetime.now().strftime("%Y-%m-%d")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# 对话记录 - {date_str}\n\n")

    with open(path, "a", encoding="utf-8") as f:
        f.write(entry)

    print(f"[save_session] 已追加到 {path}")
    return path


def save_project_note(project_name: str, content: str):
    """保存/更新某个项目的专属记忆文件。"""
    os.makedirs(PROJECTS_DIR, exist_ok=True)
    path = os.path.join(PROJECTS_DIR, f"{project_name}.md")
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# 项目记忆：{project_name}\n\n")
        f.write(f"> 最后更新：{now}\n\n")
        f.write(content)

    print(f"[save_session] 项目记忆已保存：{path}")
    return path


def push_to_cloud(message: str = None):
    """git add + commit + push。"""
    if message is None:
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        message = f"auto: sync memory {date_str}"

    try:
        subprocess.run(
            ["git", "add", "claude-memory/"],
            cwd=GIT_REPO_DIR, check=True, capture_output=True
        )
        result = subprocess.run(
            ["git", "diff", "--cached", "--quiet"],
            cwd=GIT_REPO_DIR, capture_output=True
        )
        if result.returncode == 0:
            print("[save_session] 没有新内容需要提交。")
            return

        subprocess.run(
            ["git", "commit", "-m", message],
            cwd=GIT_REPO_DIR, check=True, capture_output=True
        )
        subprocess.run(
            ["git", "push", "origin", "main"],
            cwd=GIT_REPO_DIR, check=True, capture_output=True
        )
        print(f"[save_session] 已推送到云端：{message}")
    except subprocess.CalledProcessError as e:
        print(f"[save_session] Git 操作失败：{e.stderr.decode()}")


def main():
    parser = argparse.ArgumentParser(description="保存对话记录到云端记忆")
    parser.add_argument("--user", required=True, help="用户的问题/指令")
    parser.add_argument("--assistant", required=True, help="Claude的回答")
    parser.add_argument("--code", default="", help="关键代码片段（可选）")
    parser.add_argument("--tags", default="", help="标签，逗号分隔（可选）")
    parser.add_argument("--no-push", action="store_true", help="只保存不推送")

    args = parser.parse_args()
    tags = [t.strip() for t in args.tags.split(",")] if args.tags else []

    append_exchange(args.user, args.assistant, args.code, tags)

    if not args.no_push:
        push_to_cloud()


if __name__ == "__main__":
    main()
