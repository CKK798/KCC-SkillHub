# KCC SkillHub v1.0.0

KCC SkillHub 是运行在 Windows 本机的技能检索与任务准备工具。它扫描本地 `SKILL.md`，帮助你找到技能、组合任务，并生成可以复制给不同 AI 助手的任务提示词。其他工具或下载的技能可以通过添加本地目录进行检索。

## 环境与启动

需要 Python 3.9 或更新版本，无需安装额外 Python 包。Windows 用户可双击 `start.bat`，或在项目目录运行：

```powershell
python app.py
```

在浏览器打开 <http://127.0.0.1:8765>；在终端按 `Ctrl+C` 停止服务。页面和服务运行在本机。若未安装 Python，请从 [Python 官网](https://www.python.org/downloads/)下载，安装时勾选加入 PATH；安装后重新打开终端。Git 是可选依赖，仅查看本地 Git 来源线索需要它。页面的“检查运行环境”会提示 Git 和默认技能目录状态。

## 使用方法

1. 默认扫描当前用户目录下的 `.codex/skills` 和 `.agents/skills`。展开“筛选与扫描设置”，可添加其他工具的技能目录或下载的本地仓库，再重新扫描。额外目录保存在当前浏览器中。
2. 首页显示去重后的技能总数和技能列表；展开“查看扫描目录与错误”可查看各目录数量及错误。重叠目录的单目录数量可能重复。
3. 输入技能名称、用途或场景关键词，或点击场景标签搜索；勾选需要的技能。可在设置中查看已选择项或筛选初步检查状态。
4. 点击“准备任务”，调整技能顺序，选择目标工具的文件访问方式与任务方式，填写任务描述；项目目录、相关文件、期望结果和任务场景可选。
5. 点击“生成调用内容”，检查或编辑结果后复制到目标 AI 助手。网页聊天无法访问本机时，需要自行上传或粘贴对应技能及相关材料。修改任务或技能选择后需重新生成，避免复制过期内容。
6. 点击技能详情可查看路径、初步结构信息、本地 Git 来源线索，以及部分文件检查结果。

## 功能边界

- 扫描只读取目录，不安装、更新或修改技能。识别对象是目录中的 `SKILL.md`，不保证兼容所有工具的技能格式。
- 元数据解析仅支持部分 front matter 格式；文件检查仅识别部分 Markdown 相对链接、Git LFS 指针和脚本，不能证明依赖完整或技能安全。
- 仓库信息是本地所在 Git 仓库的线索，不保证是技能的原始来源。扫描授权令牌一小时后过期，重新扫描即可。
- 复制任务不代表任务已提交，也不代表目标工具已发现、加载或执行技能。
- 安装、Git 导入、完整依赖检查、更新备份和执行反馈尚未实现。

## 验证

```powershell
node tests/home-check.js
python -m py_compile app.py
```

以上检查覆盖部分首页逻辑和后端语法，不能替代浏览器测试。建议在浏览器检查搜索、选择、排序、生成、过期提示和复制，并分别检查窄屏、键盘操作及减少动画设置。

## 后续方向

技能原文预览、收藏和常用组合、来源筛选、更多工具默认目录发现，以及更完整的元数据和依赖检查。安装、更新和备份恢复需要单独设计预览、冲突处理与恢复流程。

## 提示词设计参考

技能是包含 `SKILL.md` 和可选资源的工作流，不等同于单段提示词。不同产品的发现与加载方式不同：参见 [OpenAI Skills](https://developers.openai.com/plugins/concepts/skills)、[Claude Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) 和 [VS Code Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills)。本工具按是否可访问本地文件区分输出，不检测或保证目标工具实际加载技能。

参考同类工具：[Vercel skills CLI](https://github.com/vercel-labs/skills) 侧重跨 Agent 的技能发现与安装；SkillHub 当前侧重本地只读检索和任务提示词准备。
