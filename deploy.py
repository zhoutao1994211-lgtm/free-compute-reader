# -*- coding: utf-8 -*-
"""
一键部署脚本 - Claude Code 记忆系统
双击运行即可，自动完成所有配置。

适用于 Windows + Python 3.8+
"""

import os
import sys
import subprocess
import json
import shutil
from pathlib import Path

# 强制 stdout 使用 utf-8，解决 Windows 中文乱码
if sys.stdout.encoding != "utf-8":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ============================================================
# 配置区 - 从同目录的 secrets.py 读取敏感信息
# secrets.py 不上传 GitHub，只在本地存放
# ============================================================
_secrets_path = Path(__file__).parent / "secrets.py"
if not _secrets_path.exists():
    print("  [X] 未找到 secrets.py，请先创建（参考 secrets.example.py）")
    input("按回车退出...")
    sys.exit(1)

import importlib.util
_spec = importlib.util.spec_from_file_location("secrets", _secrets_path)
_secrets = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_secrets)

GITHUB_TOKEN = _secrets.GITHUB_TOKEN
GITHUB_USER  = _secrets.GITHUB_USER
GLM_API_KEY  = _secrets.GLM_API_KEY

MEMORY_REPO  = f"https://github.com/{GITHUB_USER}/-skills.git"
PROJECT_REPO = f"https://github.com/{GITHUB_USER}/free-compute-reader.git"

CLAUDE_DIR        = Path.home() / ".claude"
CLOUD_MEMORY_DIR  = CLAUDE_DIR / "cloud-memory"
PROJECT_DIR       = Path("h:/XIAO CHENG SHU/免费算力读取")
WORK_DIR          = Path("h:/XIAO CHENG SHU")
# ============================================================

def log(msg, level="INFO"):
    icons = {"INFO": "[OK]", "STEP": "-->", "WARN": "[!]", "ERROR": "[X]"}
    print(f"  {icons.get(level, ' - ')} {msg}")

def run(cmd, cwd=None, check=True):
    result = subprocess.run(
        cmd, shell=True, cwd=cwd,
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout.strip()

def step(title):
    print(f"\n{'='*50}")
    print(f"  {title}")
    print(f"{'='*50}")

# ────────────────────────────────────────────────
# 步骤 1：检查 Python 版本
# ────────────────────────────────────────────────
step("步骤 1/7：检查 Python 环境")
if sys.version_info < (3, 8):
    print("  [✗] 需要 Python 3.8 或以上版本")
    input("按回车退出...")
    sys.exit(1)
log(f"Python {sys.version.split()[0]} ✓")

# ────────────────────────────────────────────────
# 步骤 2：安装依赖
# ────────────────────────────────────────────────
step("步骤 2/7：安装 Python 依赖")
log("安装 zhipuai...", "STEP")
try:
    run(f'"{sys.executable}" -m pip install zhipuai -q')
    log("zhipuai 安装完成")
except Exception as e:
    log(f"安装失败: {e}", "ERROR")
    input("按回车退出...")
    sys.exit(1)

# ────────────────────────────────────────────────
# 步骤 3：检查 / 安装 git
# ────────────────────────────────────────────────
step("步骤 3/7：检查 Git")
try:
    ver = run("git --version")
    log(ver)
except Exception:
    log("未检测到 Git，请先安装：https://git-scm.com/download/win", "ERROR")
    input("按回车退出...")
    sys.exit(1)

# ────────────────────────────────────────────────
# 步骤 4：克隆 / 更新云端记忆仓库
# ────────────────────────────────────────────────
step("步骤 4/7：同步云端记忆仓库")
CLAUDE_DIR.mkdir(parents=True, exist_ok=True)
repo_url_with_token = MEMORY_REPO.replace(
    "https://", f"https://{GITHUB_TOKEN}@"
)
if CLOUD_MEMORY_DIR.exists():
    log("仓库已存在，执行 git pull...", "STEP")
    try:
        run("git pull origin main", cwd=CLOUD_MEMORY_DIR)
        log("记忆仓库已是最新")
    except Exception as e:
        log(f"pull 失败（跳过）: {e}", "WARN")
else:
    log("克隆记忆仓库...", "STEP")
    run(f'git clone "{repo_url_with_token}" "{CLOUD_MEMORY_DIR}"')
    log("记忆仓库克隆完成")

# ────────────────────────────────────────────────
# 步骤 5：克隆 / 更新项目代码
# ────────────────────────────────────────────────
step("步骤 5/7：部署免费算力读取项目")
WORK_DIR.mkdir(parents=True, exist_ok=True)
project_url_with_token = PROJECT_REPO.replace(
    "https://", f"https://{GITHUB_TOKEN}@"
)
if PROJECT_DIR.exists():
    log("项目已存在，执行 git pull...", "STEP")
    try:
        run("git pull origin main", cwd=PROJECT_DIR)
        log("项目代码已是最新")
    except Exception as e:
        log(f"pull 失败（跳过）: {e}", "WARN")
else:
    log("克隆项目代码...", "STEP")
    run(f'git clone "{project_url_with_token}" "{PROJECT_DIR}"')
    log("项目克隆完成")

# ────────────────────────────────────────────────
# 步骤 6：写入 CLAUDE.md 和 settings.json
# ────────────────────────────────────────────────
step("步骤 6/7：写入 Claude Code 配置")

claude_md_content = r"""# Claude Code 全局配置

## 云端记忆系统

每次会话开始时，**必须**按顺序执行以下操作：

1. 从 GitHub 拉取最新记忆：
   ```
   cd /c/Users/MSI/.claude/cloud-memory && git pull origin main
   ```
2. 运行 GLM 记忆读取器（自动生成结构化摘要并更新 MEMORY.md）：
   ```
   cd "h:/XIAO CHENG SHU/免费算力读取" && python memory_reader.py
   ```
3. 读取更新后的记忆文件：`C:/Users/MSI/.claude/cloud-memory/claude-memory/MEMORY.md`

每次会话结束时（或有重要信息时），保存完整对话历史：
- **必须**将本次对话完整内容（问题+回答+代码）追加到 `C:/Users/MSI/.claude/cloud-memory/claude-memory/sessions/YYYY-MM-DD.md`
  - 格式：`### [HH:MM] 用户\n{问题}\n### [HH:MM] Claude\n{回答}\n**代码片段**: ...`
  - 内容要详细，保留完整的问答内容，不要省略
- 如有跨会话重要信息，更新 `MEMORY.md` 的基础信息区块
- 提交并推送：`cd /c/Users/MSI/.claude/cloud-memory && git add claude-memory/ && git commit -m "auto: sync memory" && git push origin main`

## 记忆存储规范

sessions 文件存储**完整对话历史**，要求：
- 保留用户的每个问题原文
- 保留 Claude 的完整回答（不省略）
- 保留关键代码片段（完整代码，不截断）
- 记录技术决策和重要结论
- 记录项目文件路径和状态

## 用户信息
- GitHub: zhoutao1994211-lgtm
- 工作目录: h:\XIAO CHENG SHU

# currentDate
Today's date is {date}.
"""

import datetime
claude_md_content = claude_md_content.replace(
    "{date}", datetime.date.today().isoformat()
)

claude_md_path = CLAUDE_DIR / "CLAUDE.md"
with open(claude_md_path, "w", encoding="utf-8") as f:
    f.write(claude_md_content)
log(f"CLAUDE.md 已写入：{claude_md_path}")

# settings.json：添加 stop hook（会话结束自动 push）
settings_path = CLAUDE_DIR / "settings.json"
if settings_path.exists():
    with open(settings_path, "r", encoding="utf-8") as f:
        try:
            settings = json.load(f)
        except Exception:
            settings = {}
else:
    settings = {}

# 确保 hooks.stop 存在且包含 git push
hooks = settings.setdefault("hooks", {})
stop_hooks = hooks.setdefault("Stop", [])
push_cmd = 'cd /c/Users/MSI/.claude/cloud-memory && git add claude-memory/ && git commit -m "auto: sync memory" --allow-empty && git push origin main'
already_has = any(
    push_cmd in str(h) for h in stop_hooks
)
if not already_has:
    stop_hooks.append({
        "hooks": [{"type": "command", "command": push_cmd}]
    })
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
    log("settings.json stop hook 已配置")
else:
    log("settings.json stop hook 已存在，跳过")

# ────────────────────────────────────────────────
# 步骤 7：配置 git 用户信息
# ────────────────────────────────────────────────
step("步骤 7/7：配置 Git 用户信息")
try:
    run(f'git config --global user.name "{GITHUB_USER}"')
    run(f'git config --global user.email "zhoutao1994211@gmail.com"')
    log("Git 用户信息配置完成")
except Exception as e:
    log(f"Git 配置失败（可手动设置）: {e}", "WARN")

# 配置 remote 带 token（方便后续 push 不输密码）
try:
    remote_url = f"https://{GITHUB_TOKEN}@github.com/{GITHUB_USER}/-skills.git"
    run(f'git remote set-url origin "{remote_url}"', cwd=CLOUD_MEMORY_DIR)
    log("记忆仓库 remote URL 已配置（含 token）")
except Exception as e:
    log(f"remote 配置失败: {e}", "WARN")

# ────────────────────────────────────────────────
# 完成
# ────────────────────────────────────────────────
print(f"""
{'='*50}
  部署完成！
{'='*50}

  已完成：
  [OK] zhipuai 依赖已安装
  [OK] 云端记忆仓库已同步
  [OK] 免费算力读取项目已部署
  [OK] CLAUDE.md 配置已写入
  [OK] Git 信息已配置

  现在可以直接打开 Claude Code 开始使用。
  每次会话启动时会自动读取云端记忆。

""")
input("按回车关闭窗口...")
