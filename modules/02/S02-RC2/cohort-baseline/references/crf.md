# 基线 CRF 编制与验收

参考 [CDISC CDASH](https://www.cdisc.org/standards/foundational/cdash) 对采集与后端变量追溯的思路，及 [受控术语](https://www.cdisc.org/standards/terminology/controlled-terminology) 对值域的说明。本项目使用自定义编码，未声称符合 CDASH、SDTM 或达到监管申报标准。

复制 examples/fiber_form.json，按本项目替换标题、版本、用途、缺失码及题目。逐项核对必要性、可读性、回答人、计量单位、选项穷尽性、可拒答性及适用范围。核录来自已有记录，派生来自研究者指定的算法或计算结果，询问面向参与者。候选条目不是强制采集项。

items 按表单顺序列出 field 字典键、group 分组、mode 询问/核录/派生、prompt 原文、hint 填写说明。分类项 options 用字典枚举码映射显示文字。数值项 integer 可指定整数。可选 show 为 [前置分类字段,[可显示的码]]，只允许单个前置字段且必须在前面出现。更复杂的组合条件应提交人工讨论。适用且有缺失码时记相应原因，跳过时应留空，若有值则记跳过误填。前置未判时该项缺失率暂停。每个字段映射一次；项目统一的工具版本等另记在项目日志，不参与逐行核算。

本版对照规则由字典和表单联合定义。只运行 qc.py 不会执行 show 或整数检查。crf.py 的 --synthetic 为虚构试填独立入口，按 sim_id 加字典字段顺序输入；sim_id 使用唯一 SIM 加数字。与旧版通用明细演练的 row_key 分开。不得用真实记录。不要向 AI 提交个人资料。表单是方案演练工具，不提供采集服务。
