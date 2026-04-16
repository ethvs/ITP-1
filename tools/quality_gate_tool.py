"""
ITP Quality Gate Tool - 六维质量门控工具
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple

from hermes_tools import read_file

# AI 特征关键词（参考 ai_keywords.md）
AI_SIGNATURES = [
    # 模板化表达
    "值得注意的是", "首先需要", "其次需要", "最后需要",
    "总的来说", "总而言之", "综上所述",
    "不仅可以", "还可以", "一方面", "另一方面",
    "这是一个", "这体现了", "这表明",
    "希望大家能够", "我们应该",
    # 过度正式
    "非常重要", "极其关键", "相当复杂", "特别明显",
    "非常", "极其", "相当", "特别",
    # 列表化
    "第一", "第二", "第三", "第四", "第五",
    "首先", "其次", "然后", "最后",
    "一是", "二是", "三是",
    # 空洞过渡
    "从这个角度来看", "换句话说", "简单来说",
    "需要指出的是",
    # 安全套话
    "可能", "也许", "大概", "或许",
    "在某种程度上",
]


def evaluate_quality(
    content: str,
    task_type: str = "general",
    thresholds: Optional[Dict[str, float]] = None,
    format_requirements: str = ""
) -> Dict[str, Any]:
    """
    执行六维质量评估
    
    Args:
        content: 待评估内容
        task_type: 任务类型
        thresholds: 自定义阈值
        format_requirements: 格式要求描述
    
    Returns:
        质量评估报告
 """
    # 更新后的阈值（更严格）
    default_thresholds = {
        "ai_score": 0.05,      # AI痕迹 ≤ 5% (严格)
        "completeness": 0.90,  # 完整性 ≥ 90% (更高要求)
        "logic_consistency": 0.90,
        "fluency": 0.90,
        "format_compliance": 0.95,
        "boundary_coverage": 0.90  # 边界覆盖 ≥ 90% (严格)
    }
    
    if thresholds:
        default_thresholds.update(thresholds)
    
    # 执行六维评估
    scores = {
        "completeness": assess_completeness(content, task_type),
        "ai_score": assess_ai_score(content),
        "logic_consistency": assess_logic(content, task_type),
        "fluency": assess_fluency(content),
        "format_compliance": assess_format(content, format_requirements),
        "boundary_coverage": assess_boundaries(content, task_type)
    }
    
    # 判断通过
    passed = check_pass_all(scores, default_thresholds)
    failed_dims = get_failed_dimensions(scores, default_thresholds)
    
    # 生成建议
    recommendations = generate_recommendations(failed_dims, content)
    
    # 检测具体问题
    specific_issues = detect_specific_issues(content, failed_dims)
    
    return {
        "passed": passed,
        "scores": scores,
        "thresholds": default_thresholds,
        "failed_dimensions": failed_dims,
        "specific_issues": specific_issues,
        "recommendations": recommendations,
        "summary": generate_summary(scores, default_thresholds)
    }


def assess_completeness(content: str, task_type: str = "general") -> float:
    """1. 完整性检查"""
    score = 100.0
    
    length = len(content)
    if length < 100:
        score -= 30
    elif length < 500:
        score -= 10
    
    # 结构完整性（Markdown 章节数）
    sections = len(re.findall(r'^#{1,3}\s', content, re.MULTILINE))
    
    # 根据任务类型调整
    if task_type == "creative_writing":
        if sections < 2:
            score -= 15
        # 检查是否有故事结构
        if not any(word in content for word in ["开端", "发展", "高潮", "结局", "开始", "结束", "最终"]):
            score -= 10
    elif task_type == "code_generation":
        # 检查代码结构
        code_blocks = len(re.findall(r'```[\w]*\n', content))
        if code_blocks == 0 and '```' not in content:
            # 没有代码块
            if 'import' not in content and 'def ' not in content and 'class ' not in content:
                score -= 20
    
    # 检查开头结尾
    lacks_intro = not bool(re.search(r'^(#|##|介绍|前言|引言|以下|首先)', content))
    lacks_conclusion = not bool(re.search(r'(总结|结论|end|conclusion|最后|总之)$', content, re.IGNORECASE))
    
    if lacks_intro:
        score -= 10
    if lacks_conclusion:
        score -= 10
    
    return max(0.0, score / 100)


def assess_ai_score(content: str) -> float:
    """2. AI痕迹分数 (越低越好)"""
    sentences = re.split(r'[。！？.!?]', content)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        return 0.5
    
    ai_sentence_count = 0
    ai_sentences = []
    
    for sent in sentences:
        for sig in AI_SIGNATURES:
            if sig in sent:
                ai_sentence_count += 1
                ai_sentences.append(sent[:50])
                break
    
    # 聚集度检测
    density = ai_sentence_count / len(sentences)
    
    # 聚集惩罚
    # 检查连续AI句子
    consecutive_count = 0
    max_consecutive = 0
    for sent in sentences:
        is_ai = any(sig in sent for sig in AI_SIGNATURES)
        if is_ai:
            consecutive_count += 1
            max_consecutive = max(max_consecutive, consecutive_count)
        else:
            consecutive_count = 0
    
    if max_consecutive >= 3:
        density *= 1.2
    
    return min(1.0, density)


def assess_logic(content: str, task_type: str = "general") -> float:
    """3. 逻辑一致性"""
    score = 100.0
    
    # 简单的逻辑检查
    # 检查明显的矛盾表达
    contradictions = [
        (r'(总是|永远).*但是', 5),  # "总是...但是"
        (r'(所有|全部).*有些', 5),  # "所有...有些"
        (r'(肯定|一定).*也许', 8),  # 确定性矛盾
    ]
    
    for pattern, penalty in contradictions:
        matches = len(re.findall(pattern, content))
        score -= matches * penalty
    
    # 叙事逻辑检查 (小说)
    if task_type == "creative_writing":
        # 检查时间线
        time_refs = re.findall(r'(昨天|今天|明天|之前|之后|然后|接着)', content)
        if len(time_refs) > 0:
            score = min(score, 95)  # 有明确时间线加分
    
    # 代码逻辑检查
    if task_type == "code_generation":
        # 检查是否有错误处理
        if 'except' in content or 'try' in content or 'error' in content.lower():
            score = min(score, 95)
    
    return max(0.0, score / 100)


def assess_fluency(content: str) -> float:
    """4. 流畅度"""
    sentences = re.split(r'[。！？.!?]', content)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 5]
    
    if len(sentences) < 3:
        return 0.5
    
    sentence_lengths = [len(s) for s in sentences]
    avg_length = sum(sentence_lengths) / len(sentence_lengths)
    
    # 计算标准差
    variance = sum((x - avg_length) ** 2 for x in sentence_lengths) / len(sentence_lengths)
    std_dev = variance ** 0.5
    
    # 变异系数 (越多样越流畅)
    if avg_length > 0:
        cv = std_dev / avg_length
        if cv < 0.3:
            return 0.6
        elif cv < 0.5:
            return 0.75
        elif cv < 0.7:
            return 0.85
        else:
            return 0.95
    
    return 0.8


def assess_format(content: str, requirements: str = "") -> float:
    """5. 格式合规"""
    score = 100.0
    
    # 基本 Markdown 检查
    if '#' in content:
        # 有标题结构
        score = min(100, score + 5)
    
    # 代码块
    if '```' in content:
        score = min(100, score + 5)
    
    # 列表
    if re.search(r'^\s*[-*+]\s|^\d+[.)]\s', content, re.MULTILINE):
        score = min(100, score + 5)
    
    return score / 100


def assess_boundaries(content: str, task_type: str = "general") -> float:
    """6. 边界覆盖"""
    score = 100.0
    
    if task_type == "code_generation":
        # 检查错误处理
        if not any(word in content for word in ["try:", "except", "if __name__", "error", "校验", "验证"]):
            score -= 30
        
        # 检查空值处理
        if not any(word in content for word in ["None", "null", "空", "NoneType"]):
            score -= 20
    
    elif task_type == "creative_writing":
        # 检查是否有开端和结局
        has_beginning = bool(re.search(r'(开篇|开始|从前|很久很久以前|从前)', content))
        has_ending = bool(re.search(r'(结局|最后|结束|完|the end)', content))
        
        if not has_beginning:
            score -= 20
        if not has_ending:
            score -= 20
    
    elif task_type == "data_analysis":
        # 检查数据来源说明
        if not any(word in content for word in ["数据", "来源", "假设", "局限"]):
            score -= 25
    
    return max(0.0, score / 100)


def check_pass_all(scores: Dict[str, float], thresholds: Dict[str, float]) -> bool:
    """检查是否全部通过"""
    for dim, threshold in thresholds.items():
        score = scores.get(dim, 0)
        # AI Score 越低越好
        if dim == "ai_score":
            if score > threshold:
                return False
        else:
            if score < threshold:
                return False
    return True


def get_failed_dimensions(scores: Dict[str, float], thresholds: Dict[str, float]) -> List[Dict[str, Any]]:
    """获取未通过的维度"""
    failed = []
    for dim, threshold in thresholds.items():
        score = scores.get(dim, 0)
        passed = (dim == "ai_score" and score <= threshold) or (dim != "ai_score" and score >= threshold)
        if not passed:
            failed.append({
                "dimension": dim,
                "score": round(score, 3),
                "threshold": threshold,
                "gap": round(threshold - score if dim == "ai_score" else score - threshold, 3)
            })
    return sorted(failed, key=lambda x: x["gap"])


def detect_specific_issues(content: str, failed_dims: List[Dict]) -> List[str]:
    """检测具体问题"""
    issues = []
    
    ai_dim = [d for d in failed_dims if d["dimension"] == "ai_score"]
    if ai_dim:
        # 找出具体的AI句子
        sentences = re.split(r'[。！？.!?]', content)
        for sig in AI_SIGNATURES:
            for idx, sent in enumerate(sentences):
                if sig in sent:
                    issues.append(f"AI痕迹: 第{idx+1}句包含'{sig}'：{sent[:30]}...")
                    if len(issues) >= 5:
                        break
    
    fluency_dim = [d for d in failed_dims if d["dimension"] == "fluency"]
    if fluency_dim:
        # 检测重复句式
        sentences = [s.strip() for s in re.split(r'[。！？.!?]', content) if s.strip()]
        for i in range(len(sentences) - 2):
            if sentences[i][:5] == sentences[i+1][:5] == sentences[i+2][:5]:
                issues.append(f"句式重复: 第{i+1}-{i+3}句开头相似")
                break
    
    return issues[:10]


def generate_recommendations(failed_dims: List[Dict], content: str) -> List[str]:
    """生成改进建议"""
    recommendations = []
    
    dim_map = {
        "completeness": "增加内容深度，确保结构完整，添加必要的开头和结尾",
        "ai_score": "去除AI套话，使用更自然的表达，参考 AI关键词库 替换模板化表达",
        "logic_consistency": "检查逻辑连贯性，确保论证过程合理，无自相矛盾",
        "fluency": "增加句式变化，避免过度使用过渡词，长短句交替",
        "format_compliance": "检查格式是否符合要求，调整Markdown结构",
        "boundary_coverage": "补充边界情况处理，增加极端情况考虑"
    }
    
    for dim in failed_dims:
        name = dim["dimension"]
        if name in dim_map:
            recommendations.append(f"【{name}】: {dim_map[name]}")
    
    return recommendations


def generate_summary(scores: Dict[str, float], thresholds: Dict[str, float]) -> Dict[str, Any]:
    """生成摘要"""
    total_score = sum(scores.values()) / len(scores)
    passed_count = sum(1 for k, v in scores.items() if (k == "ai_score" and v <= thresholds[k]) or (k != "ai_score" and v >= thresholds[k]))
    
    if passed_count >= 5:
        level = "excellent"
    elif passed_count >= 4:
        level = "good"
    elif passed_count >= 3:
        level = "acceptable"
    else:
        level = "poor"
    
    return {
        "average_score": round(total_score, 3),
        "passed_count": passed_count,
        "total_count": len(scores),
        "level": level,
        "passed": passed_count == len(scores)
    }


def format_quality_report(result: Dict[str, Any]) -> str:
    """格式化质量报告"""
    scores = result["scores"]
    thresholds = result["thresholds"]
    failed = result["failed_dimensions"]
    
    report = []
    report.append("\n" + "=" * 60)
    report.append("📊 六维质量评估报告")
    report.append("=" * 60)
    
    # 分数表
    report.append("\n| 维度 | 得分 | 阈值 | 状态 |")
    report.append("|------|------|------|------|")
    
    for dim, score in scores.items():
        threshold = thresholds.get(dim, 0)
        if dim == "ai_score":
            status = "✅" if score <= threshold else "❌"
            score_str = f"{score:.1%}"
            thresh_str = f"≤ {threshold:.1%}"
        else:
            status = "✅" if score >= threshold else "❌"
            score_str = f"{score:.1%}"
            thresh_str = f"≥ {threshold:.1%}"
        
        dim_names = {
            "completeness": "完整性",
            "ai_score": "AI痕迹",
            "logic_consistency": "逻辑一致性",
            "fluency": "流畅度",
            "format_compliance": "格式合规",
            "boundary_coverage": "边界覆盖"
        }
        
        report.append(f"| {dim_names.get(dim, dim)} | {score_str} | {thresh_str} | {status} |")
    
    # 结果
    report.append(f"\n**综合判定:** {'✅ PASS' if result['passed'] else '❌ FAIL'}")
    report.append(f"平均得分: {result['summary']['average_score']:.1%}")
    report.append(f"通过维度: {result['summary']['passed_count']}/{result['summary']['total_count']}")
    
    # 失败维度
    if failed:
        report.append("\n**需要改进的维度:**")
        for f in failed:
            report.append(f"  • {f['dimension']}: {f['score']:.1%} (需 {f['threshold']:.1%})")
    
    # 建议
    if result.get("recommendations"):
        report.append("\n**改进建议:**")
        for rec in result["recommendations"][:3]:
            report.append(f"  • {rec}")
    
    # 具体问题
    if result.get("specific_issues"):
        report.append("\n**具体问题:**")
        for issue in result["specific_issues"][:5]:
            report.append(f"  • {issue}")
    
    report.append("=" * 60)
    
    return "\n".join(report)


# 注册到 Hermes (如果可用)
try:
    from tools.registry import registry
    
    registry.register(
        name="itp_quality_evaluate",
        toolset="itp",
        schema={
            "name": "itp_quality_evaluate",
            "description": "执行 ITP 六维质量评估",
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "待评估内容"},
                    "task_type": {"type": "string", "default": "general"},
                    "thresholds": {"type": "object"},
                    "format_requirements": {"type": "string"}
                },
                "required": ["content"]
            }
        },
        handler=lambda args, **kw: json.dumps(evaluate_quality(**args)),
        check_fn=lambda: True
    )
    
    registry.register(
        name="itp_quality_report",
        toolset="itp",
        schema={
            "name": "itp_quality_report",
            "description": "格式化显示 ITP 质量报告",
            "parameters": {
                "type": "object",
                "properties": {
                    "result": {"type": "object", "description": "质量评估结果"}
                }
            }
        },
        handler=lambda args, **kw: format_quality_report(args.get("result", {})),
        check_fn=lambda: True
    )
    
    print("[ITP] 质量门控工具已注册")
    
except ImportError:
    pass


if __name__ == "__main__":
    # 测试
    test_content = """
    # 测试文章
    
    值得注意的是，这是一个测试。总的来说，我们可以得出以下结论。
    
    首先，我们需要考虑这个问题。其次，我们还需要分析其他因素。
    最后，我们总结一下。
    
    这不仅是一个测试，还可以用于其他目的。
    
    从这个角度来看，这是一个非常好的例子。
    
    结束。
    """
    
    result = evaluate_quality(test_content, task_type="creative_writing")
    print(format_quality_report(result))
