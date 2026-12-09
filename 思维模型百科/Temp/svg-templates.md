# SVG 图解绘制规范 v1（供图解生产使用）

## 一、通用规则（硬约束，违反即返工）

1. **根元素**：`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 W H" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">`；W 取 940-960，H 按内容 380-680。
2. **第一子元素**：`<rect width="W" height="H" fill="#ffffff"/>`（白底，保证亮色环境可读）。
3. **字号**：主标题 18-19px bold；分区标题 14-16px bold；节点/卡片文字 11.5-13px；注释与示例 10-11px。中文一律 ≥ 10px。
4. **字宽硬规则**：中文字符宽 ≈ 字号数值（12px 字 → 每字约 12px 宽）。**写每个 text 前先心算：字数 × 字号 + 16px 内边距 ≤ 所在盒子宽度**，放不下就拆两行（两个 text）或缩短文案。数字与英文按 0.55 倍宽估算。
5. **配色**：主色用该领域色（见下表）；辅助灰 `#64748b`/`#94a3b8`，边框 `#e2e8f0`，浅底 `#f8fafc`，警示红 `#dc2626`，成功绿 `#16a34a`。一张图主色不超过 2 种 + 灰阶。
6. **箭头 marker**：统一定义一次，`stroke` 与 marker 颜色一致。
7. **转义**：文字中 `&`→`&amp;`、`<`→`&lt;`、`>`→`&gt;`。
8. **自包含**：不引外部图片/字体/CSS；不用 `<style>` 与 class；元素不得溢出 viewBox；圆角矩形 `rx` 8-14。
9. **结构完整性**：每个闭合标签成对；写完后必须自检 XML（ mentally 或用工具）。

## 二、领域色表

| 领域 | 主色 | 浅底 | 边框 |
|---|---|---|---|
| 01 思考 | #6366f1 | #eef2ff | #c7d2fe |
| 02 沟通 | #0284c7 | #e0f2fe | #bae6fd |
| 03 决策 | #7c3aed | #ede9fe | #ddd6fe |
| 04 学习 | #059669 | #d1fae5 | #a7f3d0 |
| 05 效率 | #d97706 | #fef3c7 | #fde68a |
| 06 管理 | #e11d48 | #ffe4e6 | #fecdd3 |
| 07 创新 | #c026d3 | #fae8ff | #f5d0fe |
| 08 心理 | #0d9488 | #ccfbf1 | #99f6e4 |
| 09 说服 | #dc2626 | #fee2e2 | #fecaca |
| 10 甄别 | #475569 | #f1f5f9 | #e2e8f0 |
| 11 情绪 | #db2777 | #fce7f3 | #fbcfe8 |
| 12 系统 | #2563eb | #dbeafe | #bfdbfe |
| 13 育儿 | #ea580c | #ffedd5 | #fed7aa |
| 14 提问 | #0891b2 | #cffafe | #a5f3fc |
| 15 销售 | #65a30d | #ecfccb | #d9f99d |

## 三、十类骨架（照抄后替换内容；坐标可平移，结构不变）

### 骨架 A：2×2 象限图（乔哈里/SWOT/教养四类型/依恋四型……）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 620" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <defs>
    <marker id="axe" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#94a3b8"/>
    </marker>
  </defs>
  <rect width="940" height="620" fill="#ffffff"/>
  <text x="470" y="38" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <line x1="510" y1="575" x2="510" y2="65" stroke="#cbd5e1" stroke-width="1.6" marker-end="url(#axe)"/>
  <line x1="175" y1="320" x2="855" y2="320" stroke="#cbd5e1" stroke-width="1.6" marker-end="url(#axe)"/>
  <text x="510" y="54" text-anchor="middle" font-size="13" font-weight="700" fill="#334155">【上轴标签】</text>
  <text x="510" y="600" text-anchor="middle" font-size="11.5" fill="#64748b">【下轴标签】</text>
  <text x="864" y="325" font-size="13" font-weight="700" fill="#334155">【右轴标签】</text>
  <text x="168" y="325" text-anchor="end" font-size="11.5" fill="#64748b">【左轴标签】</text>
  <!-- 四格卡片：rect x=180/525 y=85/332 w=315 h=223 rx=14 -->
  <rect x="180" y="85" width="315" height="223" rx="14" fill="#eef2ff" stroke="#c7d2fe" stroke-width="1.5"/>
  <text x="200" y="114" font-size="11.5" fill="#312e81">【格1 概念】</text>
  <text x="200" y="143" font-size="19" font-weight="700" fill="#312e81">【格1 策略】</text>
  <!-- 格内条目卡：rect x=200 y=160/192/224 w=275 h=26 rx=13 fill #ffffff stroke #c7d2fe + text x=212 y=177 -->
  <text x="470" y="600" text-anchor="middle" font-size="12.5" fill="#475569">【底部一句话心法】</text>
</svg>
```

### 骨架 B：层级金字塔 / 台阶图（马斯洛/证据金字塔/PDCA 爬坡……）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 560" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <rect width="940" height="560" fill="#ffffff"/>
  <text x="470" y="40" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- 每层一个梯形 polygon，宽度逐层放大；顶层最深色，向下变浅 -->
  <polygon points="380,70 560,70 585,140 355,140" fill="#6366f1"/>
  <text x="470" y="100" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff">【层1】</text>
  <text x="470" y="118" text-anchor="middle" font-size="10.5" fill="#e0e7ff">【层1 副标】</text>
  <polygon points="345,150 595,150 640,230 300,230" fill="#eef2ff" stroke="#c7d2fe" stroke-width="1.5"/>
  <text x="470" y="180" text-anchor="middle" font-size="13" font-weight="700" fill="#312e81">【层2】</text>
  <text x="470" y="200" text-anchor="middle" font-size="11" fill="#475569">【层2 副标】</text>
  <!-- 层内可放 2-3 个白底小卡 rect rx=8 -->
  <!-- 左右侧注：文字 + 竖排小箭头 -->
  <text x="470" y="530" text-anchor="middle" font-size="12.5" fill="#475569">【底部注解】</text>
</svg>
```

### 骨架 C：循环圈（库伯学习圈/PDCA/六顶帽环形……）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 560" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <defs>
    <marker id="arc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#6366f1"/>
    </marker>
  </defs>
  <rect width="940" height="560" fill="#ffffff"/>
  <text x="470" y="40" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- 四阶段：N/E/S/W 四个节点卡 + 顺时针弧箭头 -->
  <rect x="370" y="120" width="200" height="52" rx="10" fill="#ffffff" stroke="#6366f1" stroke-width="1.6"/>
  <text x="470" y="142" text-anchor="middle" font-size="13" font-weight="700" fill="#312e81">① 【阶段一】</text>
  <text x="470" y="160" text-anchor="middle" font-size="10.5" fill="#64748b">【一句说明】</text>
  <rect x="620" y="255" width="200" height="52" rx="10" fill="#ffffff" stroke="#6366f1" stroke-width="1.6"/>
  <text x="720" y="277" text-anchor="middle" font-size="13" font-weight="700" fill="#312e81">② 【阶段二】</text>
  <text x="720" y="295" text-anchor="middle" font-size="10.5" fill="#64748b">【一句说明】</text>
  <!-- S/W 节点同理：S x=370 y=390；W x=120 y=255 -->
  <!-- 弧箭头：用二次贝塞尔，如 N→E： -->
  <path d="M580,146 C640,146 660,180 665,250" fill="none" stroke="#6366f1" stroke-width="2.5" marker-end="url(#arc)"/>
  <text x="470" y="285" text-anchor="middle" font-size="12.5" fill="#64748b">【环心主旨】</text>
  <text x="470" y="530" text-anchor="middle" font-size="12.5" fill="#475569">【底部注解】</text>
</svg>
```

### 骨架 D：流程箭头卡（SCQA/NVC 四要素/FABE/LAER/PREP……）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 420" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <defs>
    <marker id="arw" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#0284c7"/>
    </marker>
  </defs>
  <rect width="960" height="420" fill="#ffffff"/>
  <text x="480" y="34" text-anchor="middle" font-size="18" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- N 张卡：卡宽 = (960-80-间隔*(N-1))/N；四张卡时 w=205 x=40/275/510/745 -->
  <rect x="40" y="56" width="205" height="170" rx="12" fill="#ffffff" stroke="#bae6fd" stroke-width="1.8"/>
  <text x="142" y="86" text-anchor="middle" font-size="15.5" font-weight="700" fill="#0369a1">① 【要素】</text>
  <text x="142" y="106" text-anchor="middle" font-size="10.5" fill="#64748b">【判别标准】</text>
  <rect x="54" y="118" width="177" height="46" rx="8" fill="#f0f9ff" stroke="#bae6fd"/>
  <text x="142" y="137" text-anchor="middle" font-size="11" fill="#0c4a6e">【示例句 1】</text>
  <text x="142" y="154" text-anchor="middle" font-size="11" fill="#0c4a6e">【示例句 2】</text>
  <text x="142" y="188" text-anchor="middle" font-size="10.5" fill="#dc2626">✗【常见错误】</text>
  <line x1="251" y1="146" x2="269" y2="146" stroke="#0284c7" stroke-width="2.5" marker-end="url(#arw)"/>
  <!-- 底部：完整示例条 rect x=40 y=256 w=880 h=66 rx=12 浅底 + 两行文字 -->
  <text x="480" y="400" text-anchor="middle" font-size="12" fill="#475569">【底部提示】</text>
</svg>
```

### 骨架 E：曲线图（峰终定律/时间滞延/心流通道/目标侵蚀……）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 520" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <defs>
    <marker id="axe" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#94a3b8"/>
    </marker>
  </defs>
  <rect width="940" height="520" fill="#ffffff"/>
  <text x="470" y="34" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- 坐标系：左上原点 (90,60)-(880,440) -->
  <line x1="90" y1="440" x2="90" y2="60" stroke="#cbd5e1" stroke-width="1.6" marker-end="url(#axe)"/>
  <line x1="90" y1="440" x2="880" y2="440" stroke="#cbd5e1" stroke-width="1.6" marker-end="url(#axe)"/>
  <text x="80" y="64" text-anchor="end" font-size="11" fill="#94a3b8">【Y 最大值】</text>
  <text x="485" y="480" text-anchor="middle" font-size="12.5" fill="#64748b">【X 轴名】</text>
  <!-- 主曲线：贝塞尔 C，陡升缓降按需；标注点：空心圆 -->
  <path d="M130,420 C220,150 350,120 520,140 C680,158 780,200 860,210" fill="none" stroke="#6366f1" stroke-width="3" stroke-linecap="round"/>
  <circle cx="520" cy="140" r="5.5" fill="#ffffff" stroke="#6366f1" stroke-width="2.5"/>
  <text x="520" y="120" text-anchor="middle" font-size="11.5" font-weight="600" fill="#6366f1">【关键拐点】</text>
  <!-- 注释框 -->
  <rect x="150" y="78" width="300" height="62" rx="10" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="166" y="100" font-size="11.5" fill="#475569">• 【要点一】</text>
  <text x="166" y="118" font-size="11.5" fill="#475569">• 【要点二】</text>
  <text x="470" y="505" text-anchor="middle" font-size="12" fill="#475569">【底部注解】</text>
</svg>
```

### 骨架 F：因果回路图（增强/调节回路、系统基模）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 530" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#dc2626"/>
    </marker>
    <marker id="arb" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#2563eb"/>
    </marker>
  </defs>
  <rect width="960" height="530" fill="#ffffff"/>
  <text x="480" y="36" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- 左右两个面板 rect 30/500 w=430 h=410 rx=16 浅底 -->
  <rect x="30" y="60" width="430" height="410" rx="16" fill="#fff8f8" stroke="#fecaca" stroke-width="1.5"/>
  <text x="245" y="92" text-anchor="middle" font-size="16" font-weight="700" fill="#b91c1c">【面板一标题】</text>
  <!-- N/E/S/W 四个节点卡 w=96 h=40，弧形贝塞尔箭头首尾相接 -->
  <rect x="197" y="158" width="96" height="40" rx="8" fill="#ffffff" stroke="#dc2626" stroke-width="1.6"/>
  <text x="245" y="183" text-anchor="middle" font-size="11.5" font-weight="600" fill="#7f1d1d">【节点一】</text>
  <path d="M293,182 C323,182 345,206 345,254" fill="none" stroke="#dc2626" stroke-width="2.5" marker-end="url(#arr)"/>
  <!-- 中心徽章 -->
  <circle cx="245" cy="278" r="26" fill="#fee2e2" stroke="#dc2626" stroke-width="2"/>
  <text x="245" y="286" text-anchor="middle" font-size="20" font-weight="800" fill="#dc2626">R</text>
  <text x="480" y="510" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1e293b">【底部判型口诀】</text>
</svg>
```

### 骨架 G：树状分叉图（决策树/第二序思维后果链/第一性原理拆解树）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 560" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <defs>
    <marker id="tre" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#7c3aed"/>
    </marker>
  </defs>
  <rect width="940" height="560" fill="#ffffff"/>
  <text x="470" y="38" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- 根节点居上居中，子节点向右下分叉（或从左到右） -->
  <rect x="370" y="60" width="200" height="46" rx="10" fill="#7c3aed"/>
  <text x="470" y="89" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">【根：决策/目标】</text>
  <path d="M470,106 C470,150 330,150 330,180" fill="none" stroke="#ddd6fe" stroke-width="2" marker-end="url(#tre)"/>
  <rect x="240" y="184" width="180" height="42" rx="9" fill="#ede9fe" stroke="#ddd6fe"/>
  <text x="330" y="211" text-anchor="middle" font-size="12" font-weight="600" fill="#4c1d95">【分支一】</text>
  <!-- 逐层向右铺开；概率/成本等标注写在连线中点 -->
  <text x="470" y="535" text-anchor="middle" font-size="12.5" fill="#475569">【底部注解】</text>
</svg>
```

### 骨架 H：漏斗图（提问漏斗/SPIN/FABE 翻译漏斗）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 520" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <rect width="940" height="520" fill="#ffffff"/>
  <text x="470" y="38" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- 三层梯形逐层收窄，中心对齐 470 -->
  <polygon points="200,70 740,70 660,190 280,190" fill="#e0f2fe" stroke="#bae6fd" stroke-width="1.5"/>
  <text x="470" y="118" text-anchor="middle" font-size="14.5" font-weight="700" fill="#075985">第一层 · 【名称】</text>
  <text x="470" y="142" text-anchor="middle" font-size="11.5" fill="#475569">【这一层做什么 / 过滤掉什么】</text>
  <polygon points="290,205 650,205 570,325 370,325" fill="#bae6fd" stroke="#7dd3fc" stroke-width="1.5"/>
  <text x="470" y="253" text-anchor="middle" font-size="14.5" font-weight="700" fill="#075985">第二层 · 【名称】</text>
  <polygon points="380,340 560,340 510,440 430,440" fill="#7dd3fc" stroke="#38bdf8" stroke-width="1.5"/>
  <text x="470" y="386" text-anchor="middle" font-size="14" font-weight="700" fill="#0c4a6e">第三层 · 【名称】</text>
  <text x="470" y="410" text-anchor="middle" font-size="11" fill="#0c4a6e">【产出】</text>
  <!-- 右侧可加注释列 -->
  <text x="470" y="495" text-anchor="middle" font-size="12.5" fill="#475569">【底部注解】</text>
</svg>
```

### 骨架 I：公式 / 天平图（信任方程式/加权矩阵解剖……）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 480" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <rect width="940" height="480" fill="#ffffff"/>
  <text x="470" y="40" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <!-- 大分数式：分子三卡横排 + 分隔线 + 分母一卡 -->
  <rect x="200" y="80" width="160" height="74" rx="10" fill="#ecfccb" stroke="#d9f99d" stroke-width="1.5"/>
  <text x="280" y="110" text-anchor="middle" font-size="14" font-weight="700" fill="#3f6212">【分子一】</text>
  <text x="280" y="132" text-anchor="middle" font-size="10.5" fill="#4d7c0f">【说明】</text>
  <text x="470" y="180" text-anchor="middle" font-size="30" font-weight="800" fill="#475569">＋</text>
  <line x1="190" y1="200" x2="750" y2="200" stroke="#475569" stroke-width="3"/>
  <rect x="330" y="216" width="280" height="70" rx="10" fill="#fee2e2" stroke="#fecaca" stroke-width="1.8"/>
  <text x="470" y="246" text-anchor="middle" font-size="14.5" font-weight="700" fill="#991b1b">【分母（警示色）】</text>
  <text x="470" y="268" text-anchor="middle" font-size="10.5" fill="#b91c1c">【分母越大，结果越小】</text>
  <text x="470" y="450" text-anchor="middle" font-size="12.5" fill="#475569">【底部注解】</text>
</svg>
```

### 骨架 J：左右对照双栏（成长 vs 固定 / 横向 vs 垂直阅读 / 类比 vs 第一性……）

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 540" font-family="system-ui,'Segoe UI','Microsoft YaHei',sans-serif">
  <rect width="940" height="540" fill="#ffffff"/>
  <text x="470" y="38" text-anchor="middle" font-size="19" font-weight="700" fill="#1e293b">【主标题】</text>
  <rect x="40" y="64" width="425" height="420" rx="14" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <rect x="475" y="64" width="425" height="420" rx="14" fill="#eef2ff" stroke="#c7d2fe" stroke-width="1.5"/>
  <text x="252" y="100" text-anchor="middle" font-size="16" font-weight="800" fill="#64748b">左：【名称】</text>
  <text x="687" y="100" text-anchor="middle" font-size="16" font-weight="800" fill="#4338ca">右：【名称】</text>
  <!-- 每栏 4-6 行条目卡：rect w=377 h=44 rx=9 白底 + 两行文字 -->
  <rect x="64" y="120" width="377" height="44" rx="9" fill="#ffffff" stroke="#e2e8f0"/>
  <text x="84" y="139" font-size="12.5" font-weight="600" fill="#334155">【条目标题】</text>
  <text x="84" y="156" font-size="10.5" fill="#64748b">【一句话说明】</text>
  <!-- 中间分隔箭头 -->
  <text x="470" y="290" text-anchor="middle" font-size="22" font-weight="800" fill="#6366f1">→</text>
  <text x="470" y="515" text-anchor="middle" font-size="12.5" fill="#475569">【底部注解：一句话区分】</text>
</svg>
```

## 四、自检清单（写完必查）

- [ ] XML 成对闭合，`&` 已转义，文件 UTF-8
- [ ] 每个 text 都心算过宽度，未超出所在盒子（含内边距）
- [ ] viewBox 覆盖所有元素，无溢出
- [ ] 主色 ≤ 2 种 + 灰阶；与该领域色一致
- [ ] 有主标题；有底部一句话注解；关键处有标注点
- [ ] 箭头 marker 与线同色
- [ ] 打印友好：白底、无渐变、无透明图片
