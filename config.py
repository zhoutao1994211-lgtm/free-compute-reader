import os

# 智谱AI配置
GLM_API_KEY = os.environ.get("GLM_API_KEY", "b326d28865ea4a49a9245fdc2475349c.TPrc3kIEEvtmNEwi")
GLM_MODEL = "glm-4-flash"

# 记忆路径配置
MEMORY_ROOT = r"C:/Users/MSI/.claude/cloud-memory/claude-memory"
SESSIONS_DIR = f"{MEMORY_ROOT}/sessions"
PROJECTS_DIR = f"{MEMORY_ROOT}/projects"
MEMORY_FILE = f"{MEMORY_ROOT}/MEMORY.md"

# 读取最近几天的 session
RECENT_DAYS = 7

# git 仓库根目录（用于 push）
GIT_REPO_DIR = r"C:/Users/MSI/.claude/cloud-memory"
