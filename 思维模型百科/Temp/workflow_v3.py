# -*- coding: utf-8 -*-
"""v3：并行撰写 11 个失败领域的 55 个模型（每任务单模型，产出片段文件 Temp/parts/NN-K.md）"""

META = {
    "name": "encyclopedia-v3-parts",
    "description": "并行撰写 55 个模型的详解片段（11 个领域 × 5 模型）",
    "max_concurrency": 8,
    "agents": {
        "writer": {
            "system_prompt": "你是《思维模型百科》的资深内容撰写专家，精通思维模型与管理方法论，写作特点：结构严谨、深度与实用并重、善于用工作与生活场景讲透抽象模型、步骤话术清单具体可落地。任务中的 Markdown 格式要求是硬约束（下游程序自动解析，格式错误导致生成失败），必须逐条遵守；详细度要求必须达到，宁多勿少。"
        },
    },
}

PARTS_DIR = "D:/Qagent/Project/思维模型百科/Temp/parts"
MD_DIR = "D:/Qagent/Project/思维模型百科/md"

ALL_DOMAINS = "01 思考与思维、02 沟通表达、03 决策判断、04 学习成长、05 时间与效率、06 目标与管理、07 创新方法、08 心理认知、09 影响力与说服、10 信息甄别与批判性思维、11 情绪与压力管理、12 系统思考、13 育儿理念、14 学会提问、15 销售沟通"

DOMAINS = [
    dict(no="01", name="思考与思维", md="01-思考与思维.md", has_old=True,
         pos="本领域提供「思考的脚手架」：面对复杂、模糊、无先例可循的问题时提供结构化的思考路径，防止被直觉带偏或陷入信息海洋。",
         models=[("第一性原理", "First Principles Thinking"), ("六顶思考帽", "Six Thinking Hats"),
                 ("金字塔原理", "Pyramid Principle"), ("5W2H 分析法", "5W2H Framework"),
                 ("第二序思维", "Second-Order Thinking")]),
    dict(no="02", name="沟通表达", md="02-沟通表达.md", has_old=True,
         pos="本领域解决「信息如何无损传递」：怎么说对方才听得进、怎么听才听得到真话，聚焦单次交互的信息质量。",
         models=[("SCQA 叙事框架", "SCQA Framework"), ("乔哈里视窗", "Johari Window"),
                 ("非暴力沟通", "Nonviolent Communication"), ("3F 倾听法", "3F Listening"),
                 ("PREP 结构化表达", "PREP Method")]),
    dict(no="03", name="决策判断", md="03-决策判断.md", has_old=True,
         pos="本领域对抗决策的两大天敌：选择困难（信息过载不敢拍板）与直觉偏差（拍得太快），覆盖比较、权衡、预演与不可逆性分类的完整决策工具箱。",
         models=[("加权决策矩阵", "Weighted Decision Matrix"), ("10/10/10 法则", "10/10/10 Rule"),
                 ("事前验尸法", "Premortem"), ("双向门决策", "One-Way vs Two-Way Door Decisions"),
                 ("决策树与期望值", "Decision Tree & Expected Value")]),
    dict(no="07", name="创新方法", md="07-创新方法.md", has_old=True,
         pos="创新不是等灵感，而是有结构的思考程序：按流程创新、按清单创新、按群体创新、按反向创新、按矛盾消解创新。",
         models=[("设计思维", "Design Thinking"), ("SCAMPER 奔驰法", "SCAMPER Technique"),
                 ("头脑风暴法", "Brainstorming"), ("逆向思维", "Inversion Thinking"),
                 ("TRIZ 发明问题解决理论", "TRIZ")]),
    dict(no="08", name="心理认知", md="08-心理认知.md", has_old=True,
         pos="本领域帮你理解「人为什么会这样」——包括你自己。认识动机、偏差、信念、体验状态与记忆规律，是其他一切模型生效的底层操作系统。",
         models=[("马斯洛需求层次", "Maslow's Hierarchy of Needs"), ("核心认知偏差", "Core Cognitive Biases"),
                 ("成长型思维", "Growth Mindset"), ("心流理论", "Flow Theory"),
                 ("峰终定律", "Peak-End Rule")]),
    dict(no="09", name="影响力与说服", md="09-影响力与说服.md", has_old=False,
         pos="本领域研究「如何改变他人的态度与行为」：说服解决的是心理阻力，用的是互惠、承诺、社会认同、框架与故事等心理杠杆。",
         models=[("西奥迪尼影响力六原则", "Cialdini's Six Principles of Influence"),
                 ("登门槛效应", "Foot-in-the-Door Effect"), ("留面子效应", "Door-in-the-Face Effect"),
                 ("框架效应", "Framing Effect"), ("故事化说服", "Storytelling Persuasion")]),
    dict(no="10", name="信息甄别与批判性思维", md="10-信息甄别与批判性思维.md", has_old=False,
         pos="本领域回答「这条信息该不该信」：论证如何拆解、谬误长什么样、证据如何分级、信源如何核查——AI 生成内容泛滥时代知识工作者的护城河。",
         models=[("图尔敏论证模型", "Toulmin Model of Argument"), ("常见逻辑谬误", "Common Logical Fallacies"),
                 ("证据金字塔", "Hierarchy of Evidence"), ("横向阅读法", "Lateral Reading"),
                 ("CRAAP 信息检验法", "CRAAP Test")]),
    dict(no="11", name="情绪与压力管理", md="11-情绪与压力管理.md", has_old=False,
         pos="本领域解决「如何与自己的情绪共处」：理解情绪的产生机制、改写解读方式、选择应对路径、锻造韧性、善待自己。",
         models=[("情绪 ABC 理论", "ABC Model of REBT"), ("认知重评", "Cognitive Reappraisal"),
                 ("应对双路径模型", "Problem-Focused vs Emotion-Focused Coping"),
                 ("心理韧性 4C 模型", "4C Model of Mental Toughness"), ("自我关怀", "Self-Compassion")]),
    dict(no="12", name="系统思考", md="12-系统思考.md", has_old=False,
         pos="系统思考帮你看见「结构如何决定行为」：个体层面道德劝说无法改变的顽疾，往往是系统结构的产物。回路、存量、滞延、基模与杠杆点是分析复杂因果的五件工具。",
         models=[("增强回路与调节回路", "Reinforcing & Balancing Loops"), ("存量与流量", "Stocks and Flows"),
                 ("时间滞延", "Delays"), ("系统基模", "Systems Archetypes"),
                 ("杠杆点", "Leverage Points")]),
    dict(no="13", name="育儿理念", md="13-育儿理念.md", has_old=False,
         pos="本领域回答「如何做有依据的父母」：依恋关系是地基，教养风格是战略，日常互动是战术，心理营养（自主、胜任、归属）是底层燃料。",
         models=[("依恋理论", "Attachment Theory"), ("教养方式四类型", "Baumrind's Parenting Styles"),
                 ("正面管教", "Positive Discipline"), ("PET 父母效能训练", "Parent Effectiveness Training"),
                 ("自我决定理论", "Self-Determination Theory")]),
    dict(no="15", name="销售沟通", md="15-销售沟通.md", has_old=False,
         pos="本领域回答「如何以客户为中心完成价值交换」：用提问挖需求、按结构呈现价值、牵引注意力旅程、经营长期信任、化解异议。",
         models=[("SPIN 销售法", "SPIN Selling"), ("FABE 话术", "FABE Technique"),
                 ("AIDA 模型", "AIDA Model"), ("信任方程式", "The Trust Equation"),
                 ("LAER 异议处理", "LAER Model")]),
]

SPEC_TAIL = """
【详细度要求】（极重要——第一版因每模型约 1100 字被用户判定"太过粗略"，本次该模型必须达到 2200-2800 字）
- 核心原理（700-900 字）：提出背景与提出者身份、机制详解（分点论述）、支撑研究或经典实验（注明年代与人物）、概念边界辨析（它是什么、不是什么、与相近概念的区别）
- 使用方法（400-600 字）：分步骤操作指南（编号列表），嵌入具体话术模板（用引号写出示例句）、检查清单、工具建议
- 适用与不适用（150-250 字）：无序列表两条：✅ 适合（列举场景）；❌ 不适合（列举场景并给出替代方向）
- 实例（450-650 字）：至少 2 个完整实例——1 个工作场景（优先：安全方案编写、投标、售前交流、团队管理、客户服务）、1 个生活场景；每个实例有背景、过程、结果，可含简单数字
- 延伸与组合（250-400 字）：模型的变体或演进脉络、与百科其他模型的组合用法（百科共 15 个领域：""" + ALL_DOMAINS + """）、推荐延伸阅读（书名+作者）
- 常见误区（300-450 字）：无序列表 4-5 条，每条格式为「**误区名**：错误表现——正确做法」

【写作风格】
- 中文为主，专业术语首次出现标注英文；语气克制专业，不喊口号、不鸡汤
- 实用导向：给步骤、给话术、给清单，读者能直接照做
- 涉及研究注明提出者与年代；不确定的说法用"一般认为""研究趋势表明"，严禁编造具体实验数据或虚构统计数字

【自查】写入后用 ReadFile 读取全文，确认：文件以 ## 标题行开头（前面无任何内容）、恰好 6 个 ### 小节、速览表 4 行（| 速览 | | 开头）、无 HTML 标签、结尾没有 --- 分隔线、无多余结束语。

【返回】仅返回一行："模型 {编号} {中文名} 完成：约 N 字"。"""


def build_task(d, k, zh, en):
    t = []
    a = t.append
    a("任务：撰写《思维模型百科》领域「%s %s」中的模型「%s.%d %s（%s）」详解（升级版）。"
      % (d["no"], d["name"], d["no"], k, zh, en))
    a("")
    a("【输出文件】%s/%s-%d.md（用 WriteFile 一次写入，UTF-8）" % (PARTS_DIR, d["no"], k))
    a("")
    a("【背景】《思维模型百科》是个人学习速查手册（15 领域 75 模型），读者为网络安全行业从业者（安全方案编写/投标/售前）。%s" % d["pos"])
    if d["has_old"]:
        a("【参考】可读取 D:/Qagent/Project/思维模型百科/md/%s 中该模型的旧版（约 1100 字，深度不足被退回），保留其优质观点与实例并大幅扩写；也可以完全重写。" % d["md"])
    a("")
    a("【文件内容格式】（程序自动解析生成 HTML，格式错误会导致生成失败，务必逐字遵守）")
    a("文件必须以下面这一行开头（前面不得有空行或其他任何内容）：")
    a("## %s.%d %s %s" % (d["no"], k, zh, en))
    a("空一行后依次为：")
    a("> **一句话**：30-50 字的本质定义。")
    a("空行，然后速览表格（4 行）：")
    a("| 速览 | |")
    a("|---|---|")
    a("| 提出者 | 人名或机构 + 年代 |")
    a("| 上手难度 | ★☆☆☆☆ 至 ★★★★★ 中选一 |")
    a("| 最佳用途 | 3-4 个场景，顿号分隔 |")
    a("空行，然后恰好 6 个小节（每个 ### 标题独占一行、前后各空一行）：")
    a("### 核心原理")
    a("### 使用方法")
    a("### 适用与不适用")
    a("### 实例")
    a("### 延伸与组合")
    a("### 常见误区")
    a("文件到「常见误区」小节正文结束即止：结尾不要加 --- 分隔线，不要加任何总结或结束语。")
    a("")
    return "\n".join(t) + "\n" + SPEC_TAIL


phase("并行撰写 55 个模型片段")
tasks = []
for d in DOMAINS:
    for k, (zh, en) in enumerate(d["models"], 1):
        tasks.append(("%s.%d %s" % (d["no"], k, zh), build_task(d, k, zh, en)))

results = await parallel([
    (lambda lbl=lbl, p=p: agent(p, {"agent": "writer", "label": lbl, "phase": "撰写模型片段"}))
    for lbl, p in tasks
])

done = sum(1 for r in results if r)
log("完成 %d/55 个模型片段" % done)
reports = [(r.strip().split("\n")[-1][:80] if r else "FAILED") for r in results]
return {"completed": done, "total": 55, "reports": reports}
