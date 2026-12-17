# Cohort FDE ｜ 03 Study Design RC2

用户已确认 01、02 两个 RC2 软件版本。原包未改动，releases.lock 保留其 SHA-256。03 为独立验收包，未合入主菜单。优先阅读 outputs/literature/Evidence-Review.md，前版对照见 Skill03-Review.md。无需安装软件也可阅读 outputs 下五份 report.md。

## 三步运行
1. 解压后 Windows 双击 demo.cmd，或用 Python 3.10+ 执行 python demo.py。仅使用标准库。五个原有示例分别生成新的 UTC 时间目录。每个目录有报告及 results.json，后者含参数、来源、输入文件摘要和结果。留存输入原件，改版请另存，不覆盖旧版。
2. 支持 SKILL.md 的 AI 可读取 cohort-design 目录和本说明。只提供获准的非敏感设计信息与汇总参数，勿输入明细或上传内部资料。AI 或研究者负责编码问题、选择规则、填充偏倚表和证据。默认演练和计算脚本不联网、不理解自由文本、不核实来源真实性。命令行示例：
   
       python cohort-design/scripts/design.py examples/fiber-review.json --scope examples/scope.json --dictionary examples/fiber.csv
       python cohort-design/scripts/design.py examples/rr.json

3. 在包目录运行 python -m unittest -v。可选独立复核需 NumPy，运行 python verify_rr.py。演练数据完全虚构。未进行 Windows 实机、独立研究者或外部 AI 加载测试。

## 输入约定
复制最相近的 JSON 另存。question 对应 01 的 summary，horizon 写明期限，mode 为 planning 或 simulation。exposure_shape 与 estimand 对应 method，支持 continuous/RR → rr，continuous/HR → cox，two_groups/risk_difference → groups，single/proportion → precision。未定使用 pending。若有重复测量、未处理的删失、聚类、预测建模、复杂调整等超出方法的情形，必须在 complexities 数组逐项写明，程序停止简化计算。程序无法从文字自动识别这些条件。

checks 记录六项核查，selection、measurement、confounding、followup、timing、ascertainment 分别表示选择、测量、混杂、随访、时间、结局。unknown 表示待核，flag 表示关键阻断，reviewed 表示外部已核对。规划路径中 flag 阻断，unknown 只提示。bias 每行依次为风险、机制、处理和回流模块。required_fields 为 02 拟核对键，字典检查只匹配列名。next 为人工决定清单。01 与 02 的演练资料只读复用，不导入任何许可状态。

scenarios 每项含 name、params 和逐参数 sources。缺失值用 null，来源注明出处、年份、适用性或研究者选择。不确定时删空情景列表，保留审查。所有概率用小数，alpha 为双侧，capacity 是计划可招募人数。四种算法的其他参数见 cohort-design/references/methods.md。不要用样例假设替代实测值；中文“模拟”标签会触发规划拦截，但此检查不能识别全部错误来源。所有输出均为明文讨论稿。无机构批准、身份认证或执行能力。

## RC2 多文献演练

第六个示例读取 examples/evidence.json，生成证据报告与 audit.json。先看 cohort-design/references/evidence.md。离线演练不用安装外部服务。根目录 Skill03-Review.md 仅作为 RC1 的模拟对照。01、02 的原始输入与判定不变。

    python cohort-design/scripts/evidence.py examples/evidence.json
    python cohort-design/scripts/evidence.py examples/evidence.json --exercise examples/rr.json META
    python cohort-design/scripts/feedback.py outputs/literature

第一条只核对资料，第二条额外运行独立 RR 演练。第三条由人亲自操作，在选定报告目录记录意见及文件指纹，不能批准项目或自动回写。改版时将路径换成新生成的目录。口径不符的来源不可列入直接候选。设计引擎和文献审查是分开运行的，仍需人核对新输入，不能阻止手动绕开。程序识别的是明示字段和来源标签，不能验证论文真伪或发现所有重叠队列。

有网络的受控环境可单独运行以下可选检索命令，阅读发送内容后输入 PUBLIC。只可输入公开主题词，不含内部标识。PubMed 返回摘要数字句供筛查，需 AI 或人核对全文后录入证据表，不是无人值守全文抽取。接口仅做模拟响应测试，实际检索本轮通过联网文献工具完成。

    python cohort-design/scripts/search.py "dietary fiber AND incident diabetes AND cohort" --limit 10
