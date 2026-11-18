# KCC SkillHub

Windows 本地技能检索和任务准备原型。需要 Python 3。

运行 `python app.py`，然后打开 http://127.0.0.1:8765 。按 Ctrl+C 停止。

默认扫描用户的 `.codex/skills` 和 `.agents/skills`；也可输入本地目录扫描。扫描不会安装或修改技能。可搜索、多选、调整顺序、生成和复制 Codex 任务。

当前为早期原型：未实现技能安装、Git 导入、依赖完整性检查、更新备份和实际执行反馈。扫描结果不代表 Codex 已发现或加载技能；仅检查 SKILL.md 本身是否为 LFS 指针。
