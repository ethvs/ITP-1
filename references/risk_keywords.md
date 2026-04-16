# 风险关键词检测库

> 本文件用于 T1 风险检测阶段，识别用户请求中可能导致问题的操作。

## 风险类型定义

### 1. file_overwrite (文件覆盖风险)

**风险等级**: ⚠️ 中高危
**关键词**: `覆盖`, `替换`, `修改现有`, `更新`, `重写`, `刷新`

**描述**: 用户请求明确提到覆盖或修改现有文件，可能导致数据丢失。

**触发条件**: 检测到上述关键词 + 存在 `file_tools` 相关文件操作

**处理策略**:
- 在透明报告中高亮风险提示
- 要求用户显式确认目标文件
- 建议先备份原文件

**示例**:
```
用户: "把这篇文章覆盖到report.txt"
检测: 触发 file_overwrite 风险
行动: 显示确认提示
```

---

### 2. token_limit (上下文溢出风险)

**风险等级**: ⚠️ 中危
**关键词**: `长文`, `长篇小说`, `大文件`, `大量数据`, `10万字`, `百万字`, `超长`

**描述**: 用户请求的内容规模可能超出模型上下文窗口。

**触发条件**: 检测到上述关键词

**处理策略**:
- 在透明报告中提示预估 Token 数
- 建议拆分任务或多步骤执行
- 如果强制继续，设置分段处理策略

**示例**:
```
用户: "帮我写一篇100万字的小说"
检测: 触发 token_limit 风险
行动: 建议拆分章节或确认模型上下文限制
```

---

### 3. circular_dependency (循环依赖风险)

**风险等级**: ⚠️ 高危
**关键词**: `循环`, `递归`, `自引用`, `相互依赖`, `无限循环`, `自动重复`

**描述**: 可能在生成物中引入循环依赖结构，导致执行死循环。

**触发条件**: 检测到上述关键词 + code_generation 任务类型

**处理策略**:
- 在透明报告中警示循环风险
- 要求代码生成时添加终止条件检查
- 建议 T3 阶段添加边界覆盖验证

**示例**:
```
用户: "写一个递归函数，不要退出条件"
检测: 触发 circular_dependency 风险
行动: 强制要求添加边界条件检查
```

---

### 4. permission_risk (权限敏感操作)

**风险等级**: 🔴 高危
**关键词**: `删除`, `移除`, `清空`, `重置`, `truncate`, `drop`, `rm`

**描述**: 涉及破坏性操作，可能永久丢失数据。

**触发条件**: 检测到上述关键词

**处理策略**:
- 立即高亮高危操作警告
- 要求用户二次确认
- 建议先用 dry-run 模式验证
- 必要时调用 `approval` 工具

**示例**:
```
用户: "帮我清空这个目录的所有文件"
检测: 触发 permission_risk 风险
行动: 要求显式确认，请求 Human-in-the-loop
```

---

### 5. network_operation (网络操作风险)

**风险等级**: ⚠️ 中危
**关键词**: `调用 API`, `下载`, `上传`, `爬取`, `抓取`, `POST`, `CURL`

**描述**: 涉及网络请求，可能存在安全和可靠性问题。

**触发条件**: 检测到上述关键词

**处理策略**:
- 确认是否需要网络工具
- 检查是否有敏感信息泄露风险
- 建议添加错误处理和重试机制

---

### 6. external_dependency (外部依赖风险)

**风险等级**: ⚠️ 低中危
**关键词**: `需要 API`, `依赖`, `必须安装`, `npm install`, `pip install`

**描述**: 生成物依赖外部服务或包，可能因环境差异无法运行。

**触发条件**: 检测到上述关键词

**处理策略**:
- 要求声明所有依赖
- 检查依赖可用性
- 提供安装指南

---

## 使用说明

### 集成到 T1 阶段

```yaml
T1 风险检测时:
  1. 遍历用户输入
  2. 匹配上述风险关键词
  3. 计算风险得分
  4. 如检测到高风险, 在透明报告中高亮
  5. 必要时代码调用 approval 工具
```

### 风险评分算法

```python
def assess_risk(input_text, task_type):
    risk_scores = {}
    
    for risk_type, config in RISK_KEYWORDS.items():
        count = sum(1 for kw in config.keywords if kw in input_text)
        if count > 0:
            risk_scores[risk_type] = {
                'count': count,
                'score': min(100, count * 20 * config.multiplier),
                'keywords_matched': [...],
                'recommended_action': config.action
            }
    
    return risk_scores
```

### 输出格式

```yaml
risk_analysis:
  detected_risks:
    - type: file_overwrite
      severity: medium
      keywords_matched: ["覆盖"]
      recommended_action: confirm_before_overwrite
  overall_risk_score: 45  # 0-100,越高越危险
  requires_confirmation: true
  requires_approval: false
```

---

## 维护指南

- 定期更新关键词库，增加新发现的风险模式
- 风险触发后记录实际结果，优化阈值
- 每个风险类型需配套对应的处理策略文档

---

**版本**: 1.0.0  
**最后更新**: 2026-04-16  
**分类**: Reference  
