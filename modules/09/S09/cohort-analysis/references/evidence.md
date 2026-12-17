# 09 方法依据与边界

2026-12-17 定向核对。计划项目来自初版 Cohort FDE 的 09 设计要求。以下资料用于校验方法，不替研究者确定假设、模型或分析人群。

|来源|用于本模块|边界|
|---|---|---|
|[Watson 等，观察性研究分析计划模板](https://pmc.ncbi.nlm.nih.gov/articles/PMC12547492/)|预先记录目标与方法，保留变更说明|模板不能确认预设的真实性|
|[STROBE 队列清单](https://strobe-statement.org/download/strobe-checklist-cohort-studies-pdf/)，12、16、17 项|核对混杂、失访、缺失、敏感性和估计精度|报告清单不等于设计质量评分|
|[Austin 等，2016，竞争风险](https://pubmed.ncbi.nlm.nih.gov/26858290/)|区分累积发生和瞬时率，讨论竞争事件|未实现时间事件模型拟合|
|[SciPy relative_risk](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.contingency.relative_risk.html) 与 [confidence_interval](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats._result_classes.RelativeRiskResult.confidence_interval.html)|独立核对两组风险比及 Katz 对数近似区间|稀疏表拒算条件沿用项目早期实现，四格均至少 5 只是软件限制，不能保证近似准确|

比较组事件数 a、人数 n₁，参照组事件数 c、人数 n₀。RR = (a/n₁)/(c/n₀)。SE[ln(RR)] = √(1/a − 1/n₁ + 1/c − 1/n₀)。95% 区间 = exp[ln(RR) ± 1.95996398454 × SE]。只适用于界面列明的独立二项计数场景。

## RC2 扩展

- [R survival · coxph](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/coxph.html) 与 [cox.zph](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/cox.zph.html) 用于核实风险集、并列事件处理和比例风险诊断接口。三套实现使用 Breslow 约定，R 脚本额外请求残差检验。
- [R splines · ns](https://stat.ethz.ch/R-manual/R-devel/library/splines/help/ns.html) 说明自然立方样条的边界限制。网页及 R 模板用截断幂基，Python 复核用自然三次插值基，比较对比量和曲线，不直接比较不同基的系数。
- [Altman 与 Bland，BMJ 2003](https://www.bmj.com/content/326/7382/219) 指出分别检验亚组不能替代组间差异检验。本例用一自由度似然比检验比较加性线性预测子与加入 X×G 的模型，检验乘法尺度交互。
- [限制性立方样条的节点讨论](https://pmc.ncbi.nlm.nih.gov/articles/PMC10910934/) 提示节点影响拟合。教学情景固定四个位置，未按观察到的 P 值挑选节点。
