# 02 Baseline QC · RC2

先读 Skill02-Review.md。01 RC2 沿用原交付，压缩包校验值在 Skill01.lock。02 单独运行，尚未合并到旧总菜单。Python 3.10+ 标准库。Windows 解压后双击 demo.cmd，或运行 python demo.py。五个示例分别产生新的 outputs/时间目录。包内预生成结果按模式命名。

## 带自己的研究问题
向支持 SKILL.md 的宿主提供 cohort-baseline 目录及本说明，仅给允许披露的研究范围和非敏感材料。AI 或研究者整理字典，程序不自动从自由文本识别变量。01 输入的 summary 和 items 用于追溯，不自动验证与字典语义一致。不要直接将膳食字典用于其他项目。可独立执行以下命令。

    python cohort-baseline/scripts/qc.py plan examples/fiber.csv --scope examples/scope.json
    python cohort-baseline/scripts/qc.py counts examples/fiber.csv examples/counts.csv
    python cohort-baseline/scripts/qc.py synthetic examples/mock.csv examples/mock_rows.csv --order survey_day start_day
    python -m unittest -v

## 数据约定
UTF-8 CSV，保持列顺序。复制示例修改，先人工核对。字典 field、label、role、when、source、unit、kind、rule、missing、status、basis、owner 对应变量名、定义、用途、时间、来源、单位、类型、规则、缺失码、状态、依据与责任角色。编号请用角色及版本代号。字段名小写字母开头。状态为候选、待核、方案定义或模拟。number 的闭区间按下限:上限填写，* 表示没有依据设置界限。enum 用 | 分隔，日期 YYYY-MM-DD。空串或指定缺失码计缺失。UNK 未知、REF 拒答、NM 未测，源端保留原因；工具汇总时合并。零是合法数值，不能拿来兼作缺失。字典不是已验证的研究问卷。

counts 仅接收具有相同口径的获准非敏感汇总，每变量一行。expected 是核对范围总数，observed 是有记录且合格式，missing 为应测缺失，na 为事先定义的不适用，invalid 为有值但待核，四类互斥且应加总为 expected。缺失率 = missing / (expected − na)。不平则暂停，零分母报告无适用记录。unit 严格匹配，不自动换算。单个变量总数不同需人工核实人群和窗口；无联合分布时不能推算完整病例数。单位异常时计数仅反映上游报告。

synthetic 限虚构，按一人一行模型演练，键为 SIM 后接数字，不接受真实参与者信息。模拟键检查不能鉴别数据真伪。不适用筛选不在此模式实现。--order A B 表示 A 不得晚于 B，可重复。无规则不会默认检查日期对。重复涉及行全部保留并按行计数。先核对行粒度再解释结果。

## 反馈
报告与台账均为明文初稿。保留 outputs 原件，在 issues.csv 副本逐项记录处理依据和复核版本。修订字典或汇总后重跑并对照 manifest.json。无审计签名、权限系统、自动反馈回写或去标识保障。严禁上传个人明细、真实病历、原始实验数据、身份映射或敏感小单元。尚未验证 Windows 实机、外部 AI 加载或独立研究员使用。

## RC2 新增 CRF
先看 Skill02-CRF.pdf 及 outputs/FIB-02.2/branches.md。双击 demo.cmd 可重新生成 3 份旧版质控示例和 2 份 CRF 演练。Python 生成 Markdown、JSON 和质控输出，PDF 是本次人工排版的静态预览。修改表单后以新生成的 Markdown 为准。

    python cohort-baseline/scripts/crf.py examples/fiber.csv examples/fiber_form.json
    python cohort-baseline/scripts/crf.py examples/fiber.csv examples/fiber_form.json --synthetic examples/fiber_sim.csv
    python cohort-baseline/scripts/crf.py examples/mock.csv examples/mock_form.json --synthetic examples/mock_sim.csv

配置详见 cohort-baseline/references/crf.md。默认只生成表单、映射和版本摘要。通勤模拟中的 activity 允许 REF 拒答，已修正旧字典。01 版本不变。RC2 待用户确认。
