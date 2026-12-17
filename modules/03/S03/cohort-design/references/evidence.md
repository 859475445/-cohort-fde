# 多文献参数审查 ｜ RC2

2026-12-17 使用联网搜索检索 PubMed、PMC 等公开页面。范围性检索，未穷尽数据库，不能宣称系统综述。此版核对了三篇全文，三项原始队列及一项与其中一队列重叠的荟萃分析。

- China dietary fiber diabetes incidence cohort CHNS total fiber hazard ratio per g China cohort
- dietary fiber incident diabetes cohort total fibre hazard ratio per 5 g prospective adults Japan Hisayama
- "dietary fiber" "incident diabetes" cohort 3 year follow up total fiber risk cohort adults
- EPIC Interact fibre incidence type 2 per 10 g daily total fibre table HR PMC4472947

优先原始成人纵向研究，有明确总膳食纤维、糖尿病新发及效应口径。保留无显著关联结果。仅糖尿病前期、单一来源纤维或不同暴露问题不当作本例总纤维效应。未找到可从本批材料直接移用的同口径三年全部类型糖尿病参考风险。以下参数表不输入研究者身份或受试者数据。

## 抽取规则

参照 examples/evidence.json。target 写人群 population、暴露 exposure、单位 unit、结局 endpoint、固定年限 years、效应量 measure、比较步长 step、测量工具 tool、调整集 adjustment。斜率示例仅为候选 RR 讨论，pending=true 表示选择仍开放。未知填 null，不能让两个未知匹配。每条记录保留稳定 ID、队列家族 family、原文链接、表与模型、分析分母与事件、来源人群及测量、观察期与调整、效应三元组 [点值,下限,上限]。中位随访年限不能填作固定风险窗。分组时 step=null。分层人数 parts 仅用于互斥且穷尽的同口径分层。表与正文冲突并列，不自动更正。重叠仅按已标注 family 提示，不做二次合并。

## 对项目所需的每个参数分别作答

|参数|本轮证据与决定|
|---|---|
|比较单位|用户指定每 5 克/日，保留连续尺度|
|目标效应|待用户选择。META 的 RR 只用于独立演练。分组 HR 不当作每克斜率。OR、HR、RR 不互换|
|参考风险|需同类人群在参照摄入水平的三年风险。不能将全队列粗比例、病例队列病例占比、发病密度或不同期限风险直接代入|
|暴露分布|CHNS 分位点可提示先核查本地人群。表1人数冲突未解。不同人群四分位中位数不拼成目标分布。优先取获准的本地汇总|
|测量工具|三日回顾、FFQ、能量密度与绝对克数分别核对。问卷量表须先核对适配性|
|不可分析比例|由同类流程的实际未测、无效和失访联合分布评估，避免重复扣减|
|最小有意义效应、双侧 α、效能、容量|研究者与统计师决定，不能由已发表显著性或资源缺口反推|

## 审阅和限制

先比较来源、时间窗、效应尺度、人群和调整。仅相同暴露、相同单位、相同比值尺度且具有对数线性依据时，按原比值的目标步长/原步长次幂换算。点值与两端分别变换。区间上下限只作压力测试，不是跨研究预测区间。结果相同也不能替代人工复核。先看个别研究再看汇总，不将同一研究的多个模型作为独立来源。

当前脚本只对报告正比值和区间的记录做结构比较，非比值、缺原始计数、无可比指标等应单列说明，不能填零占位。只实现连续 RR 演练桥接，其他方法另行审阅。程序不读取 PDF，作者或 AI 负责核对来源与语义。实际计算若需调整混杂需重新设计模拟。前版 RR 引擎只适用独立完整结局的单暴露情景。
