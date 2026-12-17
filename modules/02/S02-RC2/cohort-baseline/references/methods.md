# 方法依据及适用范围

2026-12-16 定向核查，未作系统综述。以下资料提供框架，不提供跨研究通用的缺失阈值或临床范围。

- [Kahn 等 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5051581/) 把数据质量分为合规性、完整性和合理性。对应格式与编码、缺列与缺失、范围和时间顺序。内部一致并不能证明测量准确。
- [OHDSI DataQualityDashboard](https://ohdsi.github.io/DataQualityDashboard/articles/CheckTypeDescriptions) 借鉴参数化检查。本工具仅实现一部分通用规则，未实现 OMOP 全套检查。
- [STROBE 第14项](https://www.strobe-statement.org/checklists/) 支持逐变量说明缺失人数。缺失率分母和暂停报告规则是本项目的透明约定。
- [RECORD](https://doi.org/10.1371/journal.pmed.1001885) 使用既有健康资料时保留代码表、映射过程、覆盖、筛选及链接依据。现版不执行链接。
- [STROBE-nut](https://doi.org/10.1371/journal.pmed.1002036) 和 [NCI Dietary Assessment Primer](https://epi.grants.cancer.gov/dietary-assessment-primer/) 用于营养案例的工具、食物成分库、重复测量和误差说明，不将案例内容作为通用字典。
