# 免费算力读取

使用智谱 GLM-4-Flash 驱动的 Claude Code 智能记忆系统，自动读取、总结和存储完整对话历史。

## 功能

- **memory_reader.py**：读取最近 7 天完整对话历史，调用 GLM-4-Flash 生成结构化摘要，写入 MEMORY.md
- **save_session.py**：将完整问答记录追加到今日 session 文件，并推送到 GitHub

## 安装

```bash
pip install zhipuai
```

## 使用

### 读取并更新记忆摘要
```bash
python memory_reader.py
```

### 保存对话记录
```bash
python save_session.py --user "用户问题" --assistant "Claude回答" --code "可选代码" --tags "标签1,标签2"
```

## 配置

编辑 `config.py` 修改 API Key 和路径设置。

## 集成到 Claude Code

在 `CLAUDE.md` 中添加：
```
每次会话开始，运行：python "h:/XIAO CHENG SHU/免费算力读取/memory_reader.py"
```
