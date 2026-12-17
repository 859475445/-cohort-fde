# Cohort FDE ｜ 01 RC2

项目顺序见 Cohort-FDE-Roadmap.md。本包仅修订 01，不替换旧项目或其复核状态。

**首选方式**　将 cohort-scope 目录交给支持 SKILL.md 的 AI 或提供其中的 SKILL.md 与 references 下三个文件。无需提供示例。说“按这个技能帮助我设计队列”，然后自由描述。研究者已陈述时无需再次回答。要求 AI 先读 evidence.md，按 contract.md 输出四项草案和结构化输入。只用可公开的非敏感描述，禁止传入真实参与者记录。对话宿主适配仍待验证。

**体验示例**　先看 Skill01-Fiber-Draft.md。在 Python 3.10+ 的 Windows 中解压后双击 demo.cmd 或在目录运行 python cohort-scope/scripts/scope.py examples/fiber.json。读完选 A、B 或回车。新版本位于用户主目录 CohortFDE-Scope-RC2/项目代号/R编号。A 不发起研究，B 记录希望修改的点。按 contract.md 重新生成新版本；旧文件仍在。演练选择不算正式审批。

**本地工具**　用自己经核对的 JSON 替换命令中的 examples/fiber.json。不带文件时只保存原始思路和空白核对表。命令行没有内置大模型，不能独立理解自然语言、自动检索或代为修订。文献已人工整理，不是持续更新服务。RC1 文件不能直接导入，原案例已手工转换。含部分标识拦截但不保证脱敏。明文、单用户、无认证，不接入真实受试者流程。

**验收**　运行 python -m unittest -v。另请独立研究者用自己的一段话检查是否被要求重填、能否看出每项选择改变了什么、能否回到证据和旧版、能否暂缓或拒绝。程序测试不等于独立用户验收。未进行 Windows 实机、外部 AI 自动加载、机构合规或独立研究员验证。
