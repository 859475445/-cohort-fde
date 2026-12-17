# Cohort FDE · 04 Biobank RC2

个人离线设计与汇总核查工具。先看 Skill04-Review.md。第一阶段三个 RC2 原包未改动，releases.lock 记录其 SHA-256。04 还未合入旧主菜单。Python 3.10+，无第三方依赖。

1. 解压后在目录下运行 python demo.py，Windows 可双击 demo.cmd。每次输出五个场景和一个团队示例的独立 UTC 时间目录。预生成版本位于 outputs 的同名案例目录。
2. 使用 AI 时加载 cohort-biobank 目录和本文，只描述研究目的与获准的非敏感汇总。不要提供真实身份、逐人逐管记录、位置映射、审批原件或敏感小组。AI 负责整理问题及草案；脚本不联网、不自动判断自然语言。不要直接用于临床样本库。
3. 复制最相近的 JSON 修改，复核后运行下列命令。--scope 为可选的 01 输入路径。02、03 上游仅人工或 AI 阅读，程序不会联动外部系统。工作单 review.md 与 audit.json 记录结果及输入摘要，保留原始输入以便复核。若运行反馈脚本，替换为所选版本目录。选择 A 或 B 只另存本人的讨论记录，回车不表态，未决项不清除。

       python cohort-biobank/scripts/bank.py examples/fiber.json --scope examples/scope.json
       python cohort-biobank/scripts/bank.py examples/inventory.json
       python cohort-biobank/scripts/feedback.py outputs/inventory
       python -m unittest -v

## 预设路径与输入
mode 为 unknown 待定、none 不接触实物、existing 已有、new 拟新增、both 两者并存。前两项只接受空的 uses、checks、stock；新增不填库存。更换分支必须另存输入并更新 rationale。project、version、用途及组别代号用大写字母开头的 2–36 位大写字母、数字、短横线或下划线。question 与 01 summary 完整一致。asof 是审阅基准日，务必核实日期，不会按今天自动刷新。transfer 仅表示拟对外提供实物的状态 yes/no/unknown。

checks 见 inventory 示例。purpose 目的、consent 同意、withdrawal 撤回、oversight 审查、access 权限、retention 保留、jurisdiction 适用规则。sharing 涉及对外提供，origin 对应已有，collection 对应新增。ref 用项目级索引，version 指该依据覆盖的研究方案版本，until 指内部复核日或有效截止日中需优先核实的日期。日期为 YYYY-MM-DD。status 可为 recorded、unknown、restricted、withdrawn、conflict。缺项显示待核，登记不能替代查验。一个汇总组只能声明同质用途，范围不同应分开复核。

stock 每行代表同一期间、同一单位、同一汇总组。group 不重复，unit 为计数单位，opening 期初、received 新入、returned 退回、issued 领出、disposed 已处置、counted 实盘、held 实盘内受限制计数均为非负整数。covered 是该组登记的用途代号，uses 为本单拟议用途，按精确代号对照。表中 asof 与项目日期不符时抑制差额。总账公式见报告。不得将件数、人次、人数和体积相加。冻结状态、单份质量或授权真实性不能由汇总表判断。

## 限制
明文单机原型，非 LIMS、审批平台或去标识工具。只做有限的字段检查和代号比较。不验证真伪，不自动识别文件内容或所有个人信息，不做法域判断。无权限、签名、实时预警、自动销毁或外部系统集成。Windows、独立用户及外部 AI 宿主尚未实测。

## RC2 团队管理

先打开 outputs/team/Team-Review.md。QC-04 正在交接，QC-05 已接收。对照 examples/events.json 查看两种记录。Skill04-Forms.pdf 可打印或用支持表单的 PDF 阅读器填写英文代号、数字和日期。另存副本，交接依据按页首行登记。表单不会自动同步到程序。

复算演示可在本目录运行

    python cohort-biobank/scripts/team.py outputs/inventory/audit.json examples/team.json examples/events.json --asof 2026-12-17

自建时复制 team.json 并按本项目约定修改经办、替补、复核、期限、盘点周期和提前天数。首次运行将上述命令的三个文件依次换成新工作单、修改后的分工文件和未使用的日志路径，追加 --init。随后按示例在新日志 events 列表中按时间追加记录，保留摘要，去掉 --init 重跑。省略 --asof 使用本机日期。保留原件及各版日志，工作单或分工文件有变化时先逐项核对未结事项，再建新日志，旧编号不会自动迁移。摘要只用于比对版本，无法认证身份或防止人为改写。

演示采用 30 天周期和提前 7 天提示，仅供试跑。盘点以最近一次正式登记为起点。逾期项保留在工作单中。仅当存在当天或未来的盘点时输出 next.ics，可按需自行导入日历。提示取决于客户端，更新时核对并替换旧安排。程序不在后台运行，不向团队发送消息。
