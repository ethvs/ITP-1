---
name: ITP
description: |
  ITP — 带脑子的调度器 + 带质检的生产线 + 带记忆的管家。
  让 Hermes Agent 实现高质量、可控、可靠、自进化的复杂任务自动化，
  接近"说一句就搞定"的闭环体验。
version: 1.0.0
author: Hermes Skills Hub
category: productivity
tags:
  - task-planning
  - quality-gate
  - autonomous
  - stage-tracking
  - checkpoint
  - self-evolving

# Hermes 原生元数据
metadata:
  hermes:
    category: automation
    requires_toolsets: [todo, delegate_task, execute_code, file]
    fallback_for_toolsets: [creative, code]
    related_skills: [novel-generator, story-cog, chart-generator]

dependencies:
  toolsets:
    - todo
    - delegate_task
    - execute_code
    - file
  skills:
    - optional: novel-generator
    - optional: story-cog
    - optional: character-profile-cn

triggers:
  patterns:
    - "帮我规划.*任务"
    - ".*创作.*高质量.*"
    - "写.*（小说|文章|代码|脚本）"
    - "生成.*（报告|分析|总结）"
    - "/itp.*"
    - "复杂任务"
    - "多步骤.*任务"
    - "自动.*完成"
    - "批量.*处理"

config:
  itp:
    enabled: true
    # 透明报告配置
    transparency:
      show_before_execution: true
      require_confirmation: true
      show_cost_estimate: true
    # 质量门控配置
    quality_gate:
      enabled: true
      auto_polish: true
      max_iterations: 3
      thresholds:
        ai_score: 0.05          # AI痕迹分数阈值（越低越好）- 严格：≤5%
        completeness: 0.90     # 完整性阈值 - 要求高：≥90%
        logic_consistency: 0.90 # 逻辑一致性
        fluency: 0.90          # 流畅度
        format_compliance: 0.95 # 格式合规
        boundary_coverage: 0.90 # 边界覆盖 - 严格：≥90%
    # 检查点配置
    checkpoint:
      enabled: true
      auto_save_steps: 5
      max_checkpoints: 10
    # Token/时长预估配置
    estimation:
      base_tokens:
        creative_writing: 5000
        code_generation: 3000
        data_analysis: 2000
        translation: 1000
        summarization: 1500
        general: 2000
      complexity_factor:
        high: 1.5
        medium: 1.2
        low: 1.0
      time_per_subtask: 120 # 秒
    # 任务分类配置
    task_types:
      creative_writing:
        keywords: ["小说", "故事", "文章", "写作", "创作", "写", "生成"]
        subtypes: ["novel", "story", "article", "poetry", "script"]
        recommended_model: "claude-opus"
      code_generation:
        keywords: ["代码", "程序", "脚本", "函数", "类", "开发", "实现"]
        subtypes: ["function", "class", "script", "module", "project"]
        recommended_model: "claude-sonnet"
      data_analysis:
        keywords: ["分析", "数据", "统计", "图表", "可视化", "报告"]
        subtypes: ["exploratory", "statistical", "visualization", "report"]
        recommended_model: "claude-sonnet"
      translation:
        keywords: ["翻译", "转成", "转译", "翻译为", "译成"]
        subtypes: ["text", "document", "code"]
        recommended_model: "claude-haiku"
      summarization:
        keywords: ["总结", "摘要", "概括", "提炼"]
        subtypes: ["brief", "detailed", "bullet"]
        recommended_model: "claude-haiku"
      general:
        keywords: []
        subtypes: ["general"]
        recommended_model: "claude-haiku"

exports:
  - name: "intent_analyze"
    description: "分析任务意图，生成分类、复杂度、预估"
    usage: "用户说'帮我写个故事'时自动激活"
  - name: "quality_check"
    description: "六维质量门控检查"
    usage: "内容生成后自动执行质量检查"
  - name: "checkpoint_save"
    description: "保存执行检查点"
    usage: "长任务中定期保存状态"
  - name: "checkpoint_resume"
    description: "从检查点恢复"
    usage: "使用 /resume <task_id> 恢复任务"
  - name: "show_transparency_report"
    description: "显示透明报告"
    usage: "T1完成后自动展示任务分析"
  - name: "polish_content"
    description: "去AI感抛光"
    usage: "质量门控未通过时自动调用"

# 资源引用
references:
  - name: "ai_feature_keywords"
    description: "AI痕迹关键词库"
    path: "references/ai_keywords.md"
  - name: "quality_standards"
    description: "六维质量评估标准"
    path: "references/quality_standards.md"
  - name: "risk_keywords"
    description: "风险关键词检测库"
    path: "references/risk_keywords.md"
---

# ITP - Intelligent Task Planner

## 核心理念

> "说一句就搞定"的高质量控制任务自动化流水线

ITP 将复杂任务分解为 **T1→T2→T3→T4** 四层标准化生产线：
- **T1 🔍 需求分析** - 深度意图识别与透明预报告
- **T2 ⚙️ 核心创建** - 利用 delegate_task/execute_code 执行主体任务
- **T3 ✨ 质量抛光** - 六维质量门控 + 去AI感处理
- **T4 📦 最终交付** - 格式化输出与检查点归档

## 执行层级

```
┌─────────────────────────────────────────────────────────┐
│  Pre-Execution Layer (执行准备层)                      │
│  ├── 意图分析 → 透明报告 → 用户确认                     │
│  └── 检查点初始化                                       │
├─────────────────────────────────────────────────────────┤
│  Execution Layer (执行层)                              │
│  ├── T1 🔍 需求分析 (此技能核心)                        │
│  └── 启动 T2 (通过 delegate_task)                     │
├─────────────────────────────────────────────────────────┤
│  Post-Execution Layer (质量保障层)                     │
│  ├── T3 ✨ 质量门控 (由子Agent执行)                     │
│  └── T4 📦 交付                                         │
├─────────────────────────────────────────────────────────┤
│  Resilience Layer (韧性层)                              │
│  └── 检查点定时保存 / 异常恢复                          │
└─────────────────────────────────────────────────────────┘
```

## T1 🔍 需求分析阶段

### 步骤 1.1: 任务分类识别

分析用户输入，判断任务类型：

```yaml
类型检测逻辑:
  1. 遍历 config.itp.task_types 中的每个类型
  2. 计算用户输入与 keywords 的匹配度
  3. 选择匹配度最高的类型
  4. 如多个类型匹配，选择第一个或复杂度更高的
```

**参考任务分类矩阵：**

| 主类型 | 关键词 | 子类型 | 复杂度 | 推荐模型 |
|--------|--------|--------|--------|----------|
| creative_writing | 小说、故事、文章、创作 | novel/story/article | high | claude-opus |
| code_generation | 代码、程序、脚本、函数 | function/class/module | high | claude-sonnet |
| data_analysis | 分析、数据、统计、图表 | exploration/visualization | medium | claude-sonnet |
| translation | 翻译、转译、译成 | text/document | low | claude-haiku |
| summarization | 总结、摘要、概括 | brief/detailed | low | claude-haiku |
| general | - | general | low | claude-haiku |

### 步骤 1.2: 复杂度评估

基于以下指标评估复杂度：
- **关键词密度**：高复杂度关键词（"复杂、多步骤、完整"）
- **内容长度**："长篇小说"→高，"简短"→低
- **任务类型**：creative_writing/code_generation 默认高

**复杂度输出：**
```
复杂度: high (score: 0.85)
预估子任务数: 6
```

### 步骤 1.3: Token/时长预估

**估算公式：**
```
预计总Token = base_tokens[task_type] × complexity_factor[complexity]
预计时长 = time_per_subtask × 子任务数
```

### 步骤 1.4: 风险检测（Safety Check）

**风险关键词库：**

| 风险类型 | 检测关键词 |
|----------|------------|
| file_overwrite | "覆盖"、"替换"、"修改现有文件" |
| token_limit | "长文"、"长篇小说"、"10万字"、"大量数据" |
| circular_dependency | "循环"、"递归"、"自引用" |
| permission_risk | "删除"、"清空"、"重置"、"移除" |

**检测到风险时的处理：**
- 在透明报告中高亮风险提示
- 如涉及文件操作，要求用户显式确认
- 必要时调用 approval 工具

### 步骤 1.5: 生成透明报告

**必须显示的报告格式：**

```markdown
┌═══════════════════════════════════════════════════════════════════╗
║ 📋 ITP 透明任务报告                                               ║
╠═══════════════════════════════════════════════════════════════════╣
║ 任务分析                                                          ║
║ 类型: {task_type} ({subtype})                                     ║
║ 复杂度: {complexity} (score: {score})                              ║
║ 预估Token: ~{token_estimate}                                      ║
║ 预估时长: ~{duration}分钟                                          ║
║ 推荐模型: {model}                                                 ║
╠═══════════════════════════════════════════════════════════════════╣
║ ⚠️ 风险提示 (如检测到)                                              ║
║ {risk_items}                                                      ║
╠═══════════════════════════════════════════════════════════════════╣
║ 📊 四阶段流水线规划                                               ║
║ T1 🔍 需求分析: {t1_steps}步                                        ║
║ T2 ⚙️ 核心创建: {t2_steps}步 (主要工作量)                           ║
║ T3 ✨ 质量抛光: {t3_steps}步 (六维检查)                             ║
║ T4 📦 最终交付: {t4_steps}步                                        ║
╠═══════════════════════════════════════════════════════════════════╣
║ 💰 资源预估                                                       ║
║ 预计Token消耗: ~{total_tokens}                                     ║
║ 预计API调用次数: {api_calls}                                      ║
║ 预计总耗时: {total_duration}                                       ║
╚═══════════════════════════════════════════════════════════════════╝

[确认执行? 回复 Y 继续 / N 取消 / 修改需求]
```

**必须等待用户确认后再继续T2！**

---

## T2 ⚙️ 核心创建阶段（通过 delegate_task）

### 启动子Agent任务

T1 完成后，使用 `delegate_task` 启动子Agent执行 T2：

```yaml
delegate_task:
  goal: "执行任务创建"
  context: |
    ITP阶段: T2 - 核心创建
    任务类型: {task_type}
    子任务列表: {subtasks}
    
    执行要求:
    1. 使用合适的工具完成子任务
    2. 定期更新todo列表状态
    3. 完成后将结果保存到 intermediate_results
```

### 子任务追踪

**使用 todo 工具跟踪子任务：**
- 每个子任务作为独立的 todo item
- status 字段表示: pending / in_progress / completed / failed
- stage 字段表示当前属于哪个阶段 (T1/T2/T3/T4)

---

## T3 ✨ 质量抛光阶段

### 六维质量门控

**评估维度与检查方法：**

| 维度 | 检查内容 | 参考标准 |
|------|----------|----------|
| **Completeness** | 结构是否完整、关键部分是否缺失 | 大纲匹配度 ≥ 90% |
| **AI Score** | AI痕迹检测（参考关键词库） | ≤ 5% |
| **Logic Consistency** | 逻辑自洽、无矛盾 | 无逻辑断点 |
| **Fluency** | 句式变化、自然流畅 | 句子长度变化度 ≥ 70% |
| **Format Compliance** | 格式是否符合要求 | 格式匹配度 ≥ 95% |
| **Boundary Coverage** | 边界情况是否考虑 | 边界测试 ≥ 90% |

### AI 特征关键词库

**检测以下 AI 痕迹关键词：**

```
# 模板化表达
"值得注意的是", "首先需要", "其次需要", "最后需要"
"总的来说", "总而言之", "综上所述"
"不仅可以", "还可以"
"一方面", "另一方面"

# 过度正式
"非常", "极其", "相当", "特别"
"这是一个", "这体现了"

# 空洞过渡
"从这个角度来看", "换句话说", "简单来说"
"需要指出的是"

# 列表化表达
"第一", "第二", "第三", "第四", "第五"
"一是", "二是", "三是"
```

**质量检查指令：**

```markdown
请对以下内容进行六维质量评估：

1. 完整性检查: 是否有缺少的章节/部分？
2. AI痕迹检查: 逐句检测，标出使用AI套话的句子
3. 逻辑检查: 是否存在逻辑矛盾或跳跃？
4. 流畅度检查: 句子 length variety 分析
5. 格式检查: 是否符合要求格式
6. 边界检查: 是否考虑边界情况

输出格式：
- 各维度评分 (0-100)
- 整体是否通过 (所有维度 ≥ 阈值?)
- 如未通过，明确指出失败维度和修改建议
```

### 自动抛光机制

**质量未通过时：**

```yaml
if not quality_gate_passed and config.itp.quality_gate.auto_polish:
  if iteration < max_iterations:
    # 调用抛光子Agent
    delegate_task:
      goal: "去AI感抛光"
      context: |
        失败维度: {failed_dimensions}
        具体问题: {issues}
        修改要求:
        1. 去除AI套话，使用自然人类表达
        2. 增强句式变化
        3. 修正 {specific_issues}
    # 重新质量检查
    goto T3
  else:
    # 达到最大迭代次数，交付但警告
    warn("质量抛光达到最大迭代次数")
```

---

## T4 📦 交付阶段

### 步骤 4.1: 格式化

```yaml
final_formatting:
  - 整理输出结构
  - 添加章节标识
  - 确保格式一致性
  - 生成目录（如适用）
```

### 步骤 4.2: Meta 信息附加

```yaml
meta_info:
  created_by: "ITP v{version}"
  task_type: "{task_type}"
  complexity: "{complexity}"
  stages_completed:
    - T1: "需求分析完成"
    - T2: "核心创建完成"
    - T3: "质量抛光完成"
    - T4: "最终交付"
  quality_scores:
    completeness: {score}
    ai_score: {score}
    logic_consistency: {score}
    fluency: {score}
    format_compliance: {score}
    boundary_coverage: {score}
  iterations: {count}
  total_duration: {duration}
```

### 步骤 4.3: 检查点归档

**保存最终检查点：**

```yaml
checkpoint_final:
  task_id: "{task_id}"
  status: "completed"
  result_location: "{save_path}"
  quality_report: "{quality_scores}"
  todo_state: "全部完成"
```

---

## Resilience 检查点机制

### 检查点数据结构

```yaml
checkpoint:
  checkpoint_id: "itp_{timestamp}_{task_id}"
  created_at: "ISO8601"
  step: {current_step}
  current_stage: "{T1/T2/T3/T4}"
  intermediate_results:
    t1_analysis: {}
    t2_content: {}
    t3_quality_report: {}
  todo_state:
    items: []
    current_stage: ""
  metadata:
    version: "1.0.0"
    config_snapshot: {}
```

### 自动保存策略

**触发条件：**
- 每完成 config.itp.checkpoint.auto_save_steps 个步骤
- 阶段切换时 (T1→T2→T3→T4)
- 检测到异常/中断风险时
- 用户发送 /checkpoint 命令

### 恢复机制

**用户恢复命令：** `/resume <task_id>`

```yaml
checkpoint_resume:
  1. 通过 memory_tool 查找检查点
  2. 加载 checkpoint.todo_state
  3. 恢复 intermediate_results
  4. 从 current_stage 继续执行
  5. 报告恢复状态
```

---

## 错误处理

### 阶段级错误捕获

**错误分类与处理：**

| 错误阶段 | 处理策略 |
|----------|----------|
| T1_FAILED | 显示分析错误，建议修改需求 |
| T2_FAILED | 自动保存检查点，返回 T1 重新规划 |
| T3_FAILED | 超过最大迭代次数后强制交付 |
| T4_FAILED | 保存检查点，报告部分完成 |

### 用户友好错误建议

```yaml
error_handling:
  on_error:
    - 自动保存检查点
    - 生成具体错误分析
    - 提供可操作建议
    - 如需，等待用户介入
```

---

## 使用示例

### 示例 1: 小说创作

```
用户: 帮我写一个科幻小说，关于AI觉醒的故事

ITP执行:
  T1: 
    - 分类: creative_writing / novel
    - 复杂度: high
    - 预估: ~7500 tokens, 12分钟
    - 显示透明报告 → 等待确认
  T2: 
    - delegate_task 生成小说大纲
    - delegate_task 撰写章节
  T3:
    - 质量检查 (AI痕迹 ≤ 5%)
    - 自动抛光 (最多3次迭代)
  T4:
    - 格式化输出
    - 归档检查点
```

### 示例 2: 代码生成

```
用户: 帮我写一个Python脚本分析CSV文件

ITP执行:
  T1:
    - 分类: code_generation / script
    - 复杂度: medium
    - 风险检测: "文件操作" → 提示
  T2:
    - delegate_task 编写脚本
  T3:
    - 代码质量检查
    - 边界测试覆盖 (≥ 90%)
  T4:
    - 代码格式化
    - 添加注释头
```

### 示例 3: 中断恢复

```
用户: /resume itp_202504151200_task_abc

ITP执行:
  - 从 memory/checkpoint 加载状态
  - 恢复 todo list
  - 继续 T3 质量抛光
```

---

## 配置文件

**路径**: `~/.hermes/config.yaml`

```yaml
itp:
  enabled: true
  transparency:
    show_before_execution: true
    require_confirmation: true
  quality_gate:
    enabled: true
    auto_polish: true
    thresholds:
      ai_score: 0.05
      completeness: 0.90
      boundary_coverage: 0.90
  checkpoint:
    enabled: true
    auto_save_steps: 5
```

---

## 与其他工具的关系

- **delegate_task**: T2/T3 阶段的核心执行引擎
- **todo**: 子任务和阶段追踪
- **memory**: 检查点持久化
- **execute_code**: T2 内容生成工具之一
- **file_tools**: T4 文件写入

---

## 配置管理最佳实践

### 阈值更新流程

当需要更新质量门控阈值时（如将 `boundary_coverage: 0.80 → 0.90`），必须**同步更新以下4个位置**：

| 文件 | 位置 | 更新内容 |
|------|------|----------|
| `SKILL.md` | config → quality_gate → thresholds | YAML 配置示例 |
| `configuration.md` | 配置示例部分 | 用户配置参考 |
| `references/quality_standards.md` | thresholds 配置块 | 评分标准文档 |
| `tools/quality_gate_tool.py` | default_thresholds 字典 | 代码实现 |

### 更新验证清单

更新后必须验证：
- [ ] 所有4个文件的阈值一致
- [ ] 文件大小未异常变化（对比更新前）
- [ ] 如无把握，使用 `execute_code` + Python `open()` 写入而非 `write_file`

### 配置变更示例

```python
# 更新 config → quality_gate → thresholds
thresholds:
  ai_score: 0.05      # AI痕迹 ≤ 5% (严格)
  completeness: 0.90  # 完整性 ≥ 90%
  boundary_coverage: 0.90  # ⚠️ 必须同步更新4处
```

---

## 限制与注意事项

1. **同步执行**: 遵循 Hermes 同步架构，无后台任务
2. **Token 预估**: 仅为估算，实际可能偏差
3. **质量门控**: LLM自评估，非精确计算
4. **检查点**: 依赖 memory 工具，需确保配置正确
5. **配置更新**: 阈值变更需同步更新4处文件，避免不一致

---

**让每一次复杂任务，都成为一次高质量交付。**
