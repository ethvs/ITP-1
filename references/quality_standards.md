# 六维质量评估标准

ITP T3 阶段质量门控的详细评分标准。

---

## 维度 1: Completeness (完整性)

**定义**: 内容结构是否完整，关键部分是否缺失。

### 评分标准

| 分数 | 标准 | 说明 |
|------|------|------|
| 95-100 | 完整 | 所有必需部分存在，结构平衡 |
| 85-94 | 较完整 | 主要部分存在，次要部分可能略简 |
| 70-84 | 基本完整 | 主要内容存在，但缺少细节或次要内容 |
| 50-69 | 不完整 | 缺少关键部分，结构有明显缺失 |
| <50 | 严重不完整 | 大量核心内容缺失 |

### 检查清单

**文档类** (小说/文章/报告):
- [ ] 有开头/引言
- [ ] 有主体内容
- [ ] 有结尾/结论
- [ ] 章节完整（如适用）
- [ ] 关键论点都有展开

**代码类**:
- [ ] 有必要的 import/依赖
- [ ] 主逻辑完整
- [ ] 错误处理
- [ ] 注释/文档字符串
- [ ] 测试用例（如要求）

### 阈值
```yaml
completeness:
  required: 0.85  # ≥ 85%
  critical: 0.70  # < 70% 必须重试
```

---

## 维度 2: AI Score (AI痕迹分数)

**定义**: 文本中 AI 生成特征的明显程度。

**注**: 这是"负面分数"，越低越好。

### 评分标准

| 分数 | 含义 | 说明 |
|------|------|------|
| 0-5 | 几乎无痕迹 | 完全自然的人类表达 |
| 6-15 | 轻微痕迹 | 偶尔有AI特征，但不影响阅读 |
| 16-30 | 可见痕迹 | 读者可能感觉"有点怪" |
| 31-50 | 明显痕迹 | 明显像 AI 生成 |
| >50 | 严重痕迹 | 几乎完全是 AI 套话 |

### 计算方法

```
ai_score = (AI特征句子数 / 总句子数) × 100

AI特征句子: 包含 ≥ 1 个 AI关键词 的句子
```

### 聚集度加权

```
if 连续3+句子都有AI特征:
    ai_score × 1.2  # 聚集惩罚

if 段落首尾句都有AI特征:
    ai_score × 1.1  # 模板化惩罚
```

 ### 阈值
```yaml
ai_score:
 threshold: 0.05 # ≤ 5% 严格
 good: 0.02 # ≤ 2% 优秀
 requires_polish: 0.05 # > 5% 必须抛光
```

### AI Score 评级

## 维度 3: Logic Consistency (逻辑一致性)

**定义**: 内容逻辑是否自洽，无矛盾。

### 评分标准

| 分数 | 情况 |
|------|------|
| 95-100 | 逻辑严密，无断点 |
| 85-94 | 逻辑清晰，偶尔跳跃可接受 |
| 70-84 | 基本合理，有轻微逻辑跳跃 |
| 50-69 | 存在逻辑问题或矛盾 |
| <50 | 严重逻辑混乱 |

### 检查点

**论证逻辑**:
- 前提 → 推理 → 结论 是否连贯
- 是否有循环论证
- 是否有因果倒置

**叙事逻辑** (小说/故事):
- 时间线是否一致
- 人物设定是否前后一致
- 情节发展是否合理

**代码逻辑**:
- 变量使用是否一致
- 条件分支是否完整
- 是否有死代码/不可达代码

### 阈值
```yaml
logic_consistency:
  required: 0.90
```

---

## 维度 4: Fluency (流畅度)

**定义**: 语言表达的自然流畅程度。

### 评分标准

| 分数 | 特征 |
|------|------|
| 95-100 | 句式多样，节奏自然，阅读顺畅 |
| 85-94 | 整体流畅，偶尔有重复句型 |
| 70-84 | 基本可读，句型较单一 |
| 50-69 | 读起来生硬，有明显重复模式 |
| <50 | 机器感明显，难以阅读 |

### 量化指标

**句子长度变化度:**
```python
sentences = 按句号分句
lengths = [len(s) for s in sentences]
variety = std(lengths) / mean(lengths)  # 变异系数

if variety > 0.7:  # 高分
if variety < 0.3:  # 低分
```

**过渡词比例:**
```
transition_ratio = 过渡词数 / 总词数

if transition_ratio > 0.3:  # 过度使用，扣分
if transition_ratio < 0.05:  # 几乎没有，扣分

最佳: 0.1 - 0.2
```

### 阈值
```yaml
fluency:
  required: 0.90
```

---

## 维度 5: Format Compliance (格式合规性)

**定义**: 是否符合用户指定的格式要求。

### 评分标准

| 分数 | 情况 |
|------|------|
| 100 | 完全符合要求 |
| 95-99 | 微小偏差（如多余空行） |
| 85-94 | 格式基本正确，有少量问题 |
| 70-84 | 格式有明显问题 |
| <70 | 严重偏离格式要求 |

### 常见格式要求

- Markdown 结构 (`#`, `##`, `-`, `1.`)
- 代码块格式化
- 表格格式
- 特定章节顺序
- 字数/段落数要求
- 特定开头/结尾

### 阈值
```yaml
format_compliance:
  required: 0.95
```

---

## 维度 6: Boundary Coverage (边界覆盖)

**定义**: 是否考虑并处理了边界情况。

### 评分标准

| 分数 | 覆盖度 |
|------|--------|
| 95-100 | 全面覆盖，包括所有极端情况 |
| 85-94 | 覆盖主要边界情况 |
| 70-84 | 覆盖部分边界 |
| 50-69 | 很少考虑边界 |
| <50 | 完全未考虑 |

### 边界类型

**代码类**:
- 空输入/ None
- 极端大值
- 特殊字符
- 异常处理
- 并发/竞态

**数据类**:
- 空数据集
- 单一数据点
- 重复数据
- 异常值

**文档类**:
- 最短/最长允许长度
- 非预期输入
- 多语言混排

### 阈值
```yaml
 boundary_coverage:
 required: 0.90
```

---

## 综合判定

### 通过标准

```yaml
quality_gate_pass:
  必须全部满足:
    - completeness >= 0.85
    - ai_score <= 0.15
    - logic_consistency >= 0.90
    - fluency >= 0.90
    - format_compliance >= 0.95
    - boundary_coverage >= 0.80
  
  或 (宽松模式):
    - 平均得分 >= 0.88
    - 最低单项 >= 0.75
    - ai_score <= 0.20
```

### 失败处理

**失败维度识别:**
```
failed = []
for dimension in dimensions:
    if score[dimension] < threshold[dimension]:
        failed.append({
            dimension: dimension,
            score: score[dimension],
            required: threshold[dimension],
            gap: threshold[dimension] - score[dimension]
        })
```

**处理策略:**
1. 按 gap 大小排序（差距最大的优先修复）
2. 生成具体修改建议
3. 若有 auto_polish 且 iteration < max，自动迭代

---

## 报告格式

```markdown
## 质量评估报告

| 维度 | 得分 | 阈值 | 状态 |
|------|------|------|------|
| Completeness | 92% | 85% | ✅ PASS |
| AI Score | 12% | 15% | ✅ PASS |
| Logic Consistency | 95% | 90% | ✅ PASS |
| Fluency | 88% | 90% | ⚠️ BORDERLINE |
| Format Compliance | 97% | 95% | ✅ PASS |
| Boundary Coverage | 85% | 80% | ✅ PASS |

**综合判定:** ⚠️ BORDERLINE (平均 91.5%, 最低 88%)

**改进建议:**
- Fluency: 第3-5段句式过于相似，建议增加长短句交替

**详细问题:**
1. [第3段] "值得注意的是" - AI套路表达
2. [第5段] 连续3句以"我们需要"开头
```

---

## 配置

```yaml
itp:
  quality_gate:
    enabled: true
    strict_mode: false  # true = 必须全部通过
    auto_polish: true
    max_iterations: 3
 thresholds:
 completeness: 0.90
 ai_score: 0.05
 logic_consistency: 0.90
 fluency: 0.90
 format_compliance: 0.95
 boundary_coverage: 0.90
```

---

**质量是产品的生命线。**
