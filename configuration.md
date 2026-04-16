# ITP - Intelligent Task Planner 配置指南

## 快速开始

1. 确保技能已安装到 `~/.hermes/skills/ITP/`
2. 在 `~/.hermes/config.yaml` 中添加配置项
3. 使用时说：`/itp 帮我写一个故事`

## 配置示例

```yaml
itp:
  enabled: true
  
  # 透明报告配置
  transparency:
    show_before_execution: true    # 执行前显示报告
    require_confirmation: true     # 要求用户确认
    show_cost_estimate: true       # 显示成本预估
  
  # 质量门控配置
  quality_gate:
    enabled: true
    auto_polish: true              # 自动抛光
    max_iterations: 3              # 最大抛光次数
    strict_mode: false             # 严格模式（必须所有维度通过）
    thresholds:
      ai_score: 0.05               # AI痕迹 ≤ 5% (严格)
      completeness: 0.90           # 完整性 ≥ 90% (更高要求)
      logic_consistency: 0.90      # 逻辑一致性 ≥ 90%
      fluency: 0.90                # 流畅度 ≥ 90%
      format_compliance: 0.95      # 格式合规 ≥ 95%
      boundary_coverage: 0.90      # 边界覆盖 ≥ 90% (严格)
  
  # 检查点配置
  checkpoint:
    enabled: true
    auto_save_steps: 5             # 每5步自动保存
    max_checkpoints: 10            # 最大保留检查点数
  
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
    time_per_subtask: 120          # 秒
```

## 命令参考

| 命令 | 描述 |
|------|------|
| `/itp <任务描述>` | 启动 ITP 处理任务 |
| `/resume <task_id>` | 从检查点恢复任务 |
| `/checkpoint` | 手动保存检查点 |
| `/itp config` | 显示当前配置 |

## 任务类型

- **creative_writing**: 小说、故事、文章、诗歌创作
- **code_generation**: 代码、脚本、函数、类生成
- **data_analysis**: 数据分析、可视化、统计
- **translation**: 翻译、转译
- **summarization**: 总结、摘要、概括
- **general**: 通用任务

## 质量门控阈值说明

| 维度 | 阈值 | 说明 |
|------|------|------|
| **AI Score** | ≤ 5% | AI痕迹越低越好 |
| **Completeness** | ≥ 90% | 内容完整性 |
| **Logic Consistency** | ≥ 90% | 逻辑一致性 |
| **Fluency** | ≥ 90% | 流畅度 |
| **Format Compliance** | ≥ 95% | 格式合规 |
| **Boundary Coverage** | ≥ 90% | 边界覆盖 (新) |

## 故障排除

### 检查点未保存
- 检查 `itp.checkpoint.enabled` 是否为 true
- 检查 memory 工具是否可用

### 质量检查未通过
- 调整阈值（尤其是 `ai_score`）
- 开启 `auto_polish: true` 自动抛光
- 检查 `references/ai_keywords.md` 了解检测标准

### Token预估偏差大
- 调整 `base_tokens` 和 `complexity_factor`

---

更多详情参考 `SKILL.md` 文档
