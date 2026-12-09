# -*- coding: utf-8 -*-
"""并行撰写《思维模型百科》15 个领域的详细版 MD（共 75 个模型，每模型 2200+ 字）"""

META = {
    "name": "encyclopedia-v2",
    "description": "并行撰写 15 个领域的详细版思维模型 MD（75 个模型）",
    "max_concurrency": 4,
    "agents": {
        "writer": {
            "system_prompt": "你是《思维模型百科》的资深内容撰写专家，精通思维模型与管理方法论，写作特点：结构严谨、深度与实用并重、善于用工作与生活场景讲透抽象模型、步骤话术清单具体可落地。任务中的 Markdown 格式要求是硬约束（下游程序自动解析，格式错误导致生成失败），必须逐条遵守；详细度要求同样必须达到，宁多勿少。"
        },
    },
}

BASE = "D:/Qagent/Project/思维模型百科/md"

ALL_DOMAINS = "01 思考与思维、02 沟通表达、03 决策判断、04 学习成长、05 时间与效率、06 目标与管理、07 创新方法、08 心理认知、09 影响力与说服、10 信息甄别与批判性思维、11 情绪与压力管理、12 系统思考、13 育儿理念、14 学会提问、15 销售沟通"

DOMAINS = [
    dict(no="01", name="思考与思维", file="01-思考与思维.md", old=True,
         pos="思考模型是「思考的脚手架」：面对复杂、模糊、无先例可循的问题时提供结构化的思考路径，防止被直觉带偏或陷入信息海洋。与「决策判断」（选哪个方案）的边界：本领域管「如何把问题想透」。",
         models=[("第一性原理", "First Principles Thinking"), ("六顶思考帽", "Six Thinking Hats"),
                 ("金字塔原理", "Pyramid Principle"), ("5W2H 分析法", "5W2H Framework"),
                 ("第二序思维", "Second-Order Thinking")]),
    dict(no="02", name="沟通表达", file="02-沟通表达.md", old=True,
         pos="沟通模型解决「信息如何无损传递」：怎么说对方才听得进、怎么听才听得到真话。与「影响力与说服」（改变对方态度）和「销售沟通」（成交流程）的边界：本领域管单次交互的信息质量。",
         models=[("SCQA 叙事框架", "SCQA Framework"), ("乔哈里视窗", "Johari Window"),
                 ("非暴力沟通", "Nonviolent Communication"), ("3F 倾听法", "3F Listening"),
                 ("PREP 结构化表达", "PREP Method")]),
    dict(no="03", name="决策判断", file="03-决策判断.md", old=True,
         pos="决策模型对抗两个天敌：选择困难（信息过载不敢拍板）与直觉偏差（拍得太快）。与「思考与思维」的边界：本领域管「在多个选项中选定并承担后果」。",
         models=[("加权决策矩阵", "Weighted Decision Matrix"), ("10/10/10 法则", "10/10/10 Rule"),
                 ("事前验尸法", "Premortem"), ("双向门决策", "One-Way vs Two-Way Door Decisions"),
                 ("决策树与期望值", "Decision Tree & Expected Value")]),
    dict(no="04", name="学习成长", file="04-学习成长.md", old=True,
         pos="学习模型回答「如何让知识真正进入大脑并被调用」：对抗学了就忘、一看就会一做就废。覆盖认知获取、技能精进、记忆巩固与经验转化全过程。",
         models=[("费曼技巧", "Feynman Technique"), ("刻意练习", "Deliberate Practice"),
                 ("间隔重复", "Spaced Repetition"), ("学习金字塔", "Learning Pyramid"),
                 ("库伯经验学习圈", "Kolb's Experiential Learning Cycle")]),
    dict(no="05", name="时间与效率", file="05-时间与效率.md", old=True,
         pos="时间模型解决「忙而无果」：不是更努力地填满时间，而是让单位时间产出更高——决定做什么（四象限）、怎么启动（番茄）、怎么安排（时间块）、怎么提浓度（深度工作）、怎么闭环（GTD）。",
         models=[("艾森豪威尔矩阵", "Eisenhower Matrix"), ("番茄工作法", "Pomodoro Technique"),
                 ("时间块工作法", "Time Blocking"), ("深度工作", "Deep Work"),
                 ("GTD 工作法", "Getting Things Done")]),
    dict(no="06", name="目标与管理", file="06-目标与管理.md", old=True,
         pos="管理模型回答「目标如何设定、如何对齐、如何持续改进、人怎么带」。前四个管事（目标设定、目标对齐、过程改进、环境分析），最后一个管人（情境领导）。",
         models=[("SMART 原则", "SMART Criteria"), ("OKR 目标与关键结果法", "Objectives and Key Results"),
                 ("PDCA 循环", "Plan-Do-Check-Act"), ("SWOT 分析", "SWOT Analysis"),
                 ("情境领导模型", "Situational Leadership")]),
    dict(no="07", name="创新方法", file="07-创新方法.md", old=True,
         pos="创新不是等灵感，而是有结构的思考程序：按流程创新（设计思维）、按清单创新（SCAMPER）、按群体创新（头脑风暴）、按反向创新（逆向思维）、按矛盾消解创新（TRIZ）。",
         models=[("设计思维", "Design Thinking"), ("SCAMPER 奔驰法", "SCAMPER Technique"),
                 ("头脑风暴法", "Brainstorming"), ("逆向思维", "Inversion Thinking"),
                 ("TRIZ 发明问题解决理论", "TRIZ")]),
    dict(no="08", name="心理认知", file="08-心理认知.md", old=True,
         pos="心理模型帮你理解「人为什么会这样」——包括你自己。认识动机、偏差、体验与状态，是其他一切模型生效的底层操作系统。",
         models=[("马斯洛需求层次", "Maslow's Hierarchy of Needs"), ("核心认知偏差", "Core Cognitive Biases"),
                 ("成长型思维", "Growth Mindset"), ("心流理论", "Flow Theory"),
                 ("峰终定律", "Peak-End Rule")]),
    dict(no="09", name="影响力与说服", file="09-影响力与说服.md", old=False,
         pos="说服模型研究「如何改变他人的态度与行为」。与「沟通表达」（信息无损传递）的边界：说服解决的是心理阻力，用的是心理杠杆——互惠、承诺、社会认同、框架与故事。",
         models=[("西奥迪尼影响力六原则", "Cialdini's Six Principles of Influence"),
                 ("登门槛效应", "Foot-in-the-Door Effect"), ("留面子效应", "Door-in-the-Face Effect"),
                 ("框架效应", "Framing Effect"), ("故事化说服", "Storytelling Persuasion")]),
    dict(no="10", name="信息甄别与批判性思维", file="10-信息甄别与批判性思维.md", old=False,
         pos="信息模型回答「这条信息该不该信」：论证如何拆解、谬误长什么样、证据如何分级、信源如何核查。在 AI 生成内容泛滥的时代，这是知识工作者的护城河。",
         models=[("图尔敏论证模型", "Toulmin Model of Argument"), ("常见逻辑谬误", "Common Logical Fallacies"),
                 ("证据金字塔", "Hierarchy of Evidence"), ("横向阅读法", "Lateral Reading"),
                 ("CRAAP 信息检验法", "CRAAP Test")]),
    dict(no="11", name="情绪与压力管理", file="11-情绪与压力管理.md", old=False,
         pos="情绪模型解决「如何与自己的情绪共处」：理解情绪的产生机制（ABC）、改写解读方式（认知重评）、选择应对路径（问题/情绪聚焦）、锻造韧性（4C）、善待自己（自我关怀）。",
         models=[("情绪 ABC 理论", "ABC Model of REBT"), ("认知重评", "Cognitive Reappraisal"),
                 ("应对双路径模型", "Problem-Focused vs Emotion-Focused Coping"),
                 ("心理韧性 4C 模型", "4C Model of Mental Toughness"), ("自我关怀", "Self-Compassion")]),
    dict(no="12", name="系统思考", file="12-系统思考.md", old=False,
         pos="系统思考帮你看见「结构如何决定行为」：个体层面的道德劝说无法改变的顽疾，往往是系统结构的产物。回路、存量、滞延、基模与杠杆点是分析复杂因果的五件工具。",
         models=[("增强回路与调节回路", "Reinforcing & Balancing Loops"), ("存量与流量", "Stocks and Flows"),
                 ("时间滞延", "Delays"), ("系统基模", "Systems Archetypes"),
                 ("杠杆点", "Leverage Points")]),
    dict(no="13", name="育儿理念", file="13-育儿理念.md", old=False,
         pos="育儿模型回答「如何做有依据的父母」：依恋关系是地基（依恋理论）、教养风格是战略（四类型）、日常互动是战术（正面管教、PET），而底层燃料是心理营养（自我决定理论）。",
         models=[("依恋理论", "Attachment Theory"), ("教养方式四类型", "Baumrind's Parenting Styles"),
                 ("正面管教", "Positive Discipline"), ("PET 父母效能训练", "Parent Effectiveness Training"),
                 ("自我决定理论", "Self-Determination Theory")]),
    dict(no="14", name="学会提问", file="14-学会提问.md", old=False,
         pos="提问模型解决「如何用问题打开思考」：好问题比好答案更稀缺。从提问的类型学（开放/封闭）、结构学（漏斗）、批判性（苏格拉底、批判性清单）到赋能性（GROW 教练）。",
         models=[("苏格拉底提问法", "Socratic Questioning"), ("批判性提问清单", "Critical Questioning Checklist"),
                 ("开放式与封闭式提问", "Open vs Closed Questions"), ("GROW 教练提问模型", "GROW Coaching Model"),
                 ("提问漏斗", "Funnel Questioning")]),
    dict(no="15", name="销售沟通", file="15-销售沟通.md", old=False,
         pos="销售模型回答「如何以客户为中心完成价值交换」：用提问挖需求（SPIN）、按结构呈现价值（FABE）、牵引注意力旅程（AIDA）、经营长期信任（信任方程式）、化解异议（LAER）。",
         models=[("SPIN 销售法", "SPIN Selling"), ("FABE 话术", "FABE Technique"),
                 ("AIDA 模型", "AIDA Model"), ("信任方程式", "The Trust Equation"),
                 ("LAER 异议处理", "LAER Model")]),
]

SPEC = """【文件结构】（程序自动解析生成 HTML，格式错误会导致生成失败，务必逐字遵守）
第 1 行：# 领域编号 领域名（例如「09 影响力与说服」）
空一行，然后一行领域导语（引用格式）：> 两到三句，说明本领域解决什么问题、与相近领域的边界
之后依次是 5 个模型区块，每个区块结构如下（以第 1 个模型为例，编号、名称按清单替换）：

## 9.1 西奥迪尼影响力六原则 Cialdini's Six Principles of Influence

> **一句话**：30-50 字的本质定义。

| 速览 | |
|---|---|
| 提出者 | 人名或机构 + 年代 |
| 上手难度 | ★☆☆☆☆ 至 ★★★★★ 中选一 |
| 最佳用途 | 3-4 个场景，顿号分隔 |

### 核心原理
正文……

### 使用方法
正文……

### 适用与不适用
正文……

### 实例
正文……

### 延伸与组合
正文……

### 常见误区
正文……

注意：每个 ### 小节标题独占一行、前后各空一行；模型区块之间用单独一行 --- 分隔；最后一个模型区块之后不要再有 ---；全文不使用任何 HTML 标签、不使用嵌套加粗之外的特殊语法。

【详细度要求】（极其重要——第一版因每模型约 1100 字被用户判定"太过粗略"退回重做，本次每模型必须达到 2200-2800 字，全文件 12000-14000 字）
- 核心原理（700-900 字）：提出背景与提出者身份、机制详解（分点论述）、支撑研究或经典实验（注明年代与人物）、概念边界辨析（它是什么、不是什么、与相近概念的区别）
- 使用方法（400-600 字）：分步骤操作指南（编号列表），嵌入具体话术模板（用引号写出示例句）、检查清单、工具建议；步骤要细到"照着就能做"
- 适用与不适用（150-250 字）：无序列表两条：✅ 适合（列举场景）；❌ 不适合（列举场景并给出替代方向）
- 实例（450-650 字）：至少 2 个完整实例——1 个工作场景（优先：安全方案编写、投标、售前交流、团队管理、客户服务）、1 个生活场景；每个实例有背景、过程、结果，可含简单数字
- 延伸与组合（250-400 字）：模型的变体或演进脉络、与百科其他模型的组合用法（百科共 15 个领域：""" + ALL_DOMAINS + """）、推荐延伸阅读（书名+作者）
- 常见误区（300-450 字）：无序列表 4-5 条，每条格式为「**误区名**：错误表现——正确做法」

【写作风格】
- 中文为主，专业术语首次出现标注英文；语气克制专业，不喊口号、不鸡汤
- 实用导向：给步骤、给话术、给清单，读者能直接照做
- 涉及研究注明提出者与年代；不确定的说法用"一般认为""研究趋势表明"，严禁编造具体实验数据或虚构统计数字
- 领域导语不要出现"本领域收录 N 个模型"这类元描述

【写入策略】全文 12000-14000 字。为避免单次写入被截断：第一次用 WriteFile（overwrite）写入文件头与前 2 个模型；再用 WriteFile（append 模式）分 2 次各追加 1-2 个模型。完成后用 ReadFile 抽查文件开头 50 行与结尾 30 行，自查：## 模型标题恰好 5 个、每模型恰好 6 个 ### 小节、速览表格完好、模型间以 --- 分隔。

【返回】完成后仅返回一行："领域 {编号} {名称} 完成：5 模型 / 约 N 字"（N 为全文件字数估计）。"""


def build_task(d):
    t = []
    a = t.append
    a("任务：撰写《思维模型百科》领域「%s %s」详解文件（升级版）。" % (d["no"], d["name"]))
    a("")
    a("【目标文件】%s/%s" % (BASE, d["file"]))
    a("")
    if d["old"]:
        if d["no"] == "06":
            a("【任务类型：升级重写】先用 ReadFile 读取目标文件（第一版，已有 5 个模型、每模型约 1100 字——因内容粗略被退回）。保留其中正确的观点与优质实例，将 5 个模型全部大幅扩写至 2200 字以上，无需新增模型，全文件重写覆盖写入。")
        else:
            a("【任务类型：升级重写】先用 ReadFile 读取目标文件（第一版，4 个模型、每模型约 1100 字——因内容粗略被退回）。保留其中正确的观点与优质实例，将原 4 个模型大幅扩写，并新增清单中最后一项作为第 5 个模型，共 5 个模型，全文件重写覆盖写入。")
    else:
        a("【任务类型：全新撰写】该领域为本次新增，直接按下述规范撰写 5 个模型。")
    a("")
    a("【必须收录的 5 个模型】（顺序与编号固定，不得增删改名）")
    for i, m in enumerate(d["models"], 1):
        a("- %s.%d %s（%s）" % (d["no"], i, m[0], m[1]))
    a("")
    a("【领域定位】%s" % d["pos"])
    a("")
    return "\n".join(t) + "\n" + SPEC


phase("并行撰写 15 个领域 MD")
tasks = [(d, build_task(d)) for d in DOMAINS]
results = await parallel([
    (lambda d=d, p=p: agent(p, {"agent": "writer", "label": "%s %s" % (d["no"], d["name"]), "phase": "撰写领域MD"}))
    for d, p in tasks
])

done = sum(1 for r in results if r)
log("完成 %d/15 个领域" % done)
reports = [(r.strip().split("\n")[-1] if r else "FAILED") for r in results]
return {"completed": done, "total": 15, "reports": reports}
