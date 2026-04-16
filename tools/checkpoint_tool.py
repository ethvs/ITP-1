"""
ITP Checkpoint Tool - 检查点管理工具
提供任务状态保存、恢复和查询功能
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List

from hermes_tools import memory, read_file, write_file, search_files


# 检查点默认保存位置 (使用 memory 工具，也可配置为文件系统)
CHECKPOINT_SCOPE = "itp_checkpoints"


def save_checkpoint(
    task_id: str,
    current_stage: str,
    todo_state: Dict[str, Any],
    intermediate_results: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None,
    add_to_todo: bool = True,
    task_id_prefix: str = "itp_",
) -> str:
    """
    保存任务检查点
    
    Args:
        task_id: 任务ID
        current_stage: 当前阶段 (T1/T2/T3/T4)
        todo_state: todo 工具当前状态
        intermediate_results: 中间结果
        metadata: 额外元数据
        add_to_todo: 是否在 todo list 中添加检查点记录
        task_id_prefix: 任务ID前缀
    
    Returns:
        checkpoint_id: 检查点ID
    """
    timestamp = datetime.now().isoformat()
    checkpoint_id = f"{task_id_prefix}{task_id}_{timestamp.replace(':', '-')[:19]}"
    
    checkpoint = {
        "checkpoint_id": checkpoint_id,
        "task_id": task_id,
        "created_at": timestamp,
        "current_stage": current_stage,
        "step": get_current_step(todo_state),
        "todo_state": todo_state,
        "intermediate_results": intermediate_results,
        "metadata": {
            "version": "1.0.0",
            **(metadata or {})
        }
    }
    
    # 保存到 memory
    result = memory(
        action="add",
        target="memory",
        content=json.dumps(checkpoint, ensure_ascii=False)
    )
    
    # 可选：添加到 todo list
    if add_to_todo:
        from hermes_tools import todo
        todo(
            todos=[{
                "id": f"checkpoint_{checkpoint_id}",
                "content": f"[ITP] 检查点已保存: {current_stage} ({timestamp})",
                "status": "completed",
                "metadata": {
                    "stage": "checkpoint",
                    "checkpoint_id": checkpoint_id
                }
            }],
            merge=True
        )
    
    return checkpoint_id


def get_current_step(todo_state: Dict[str, Any]) -> int:
    """从 todo state 中提取当前步骤编号"""
    if isinstance(todo_state, dict):
        # 如果 todo_state 已经是 todos 列表
        if "todos" in todo_state:
            todos = todo_state["todos"]
        else:
            todos = todo_state
        
        completed = sum(1 for t in todos if t.get("status") == "completed")
        return completed
    return 0


def load_checkpoint(checkpoint_id: Optional[str] = None, task_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    加载检查点
    
    Args:
        checkpoint_id: 具体检查点ID
        task_id: 任务ID (如果未提供 checkpoint_id，则加载该任务的最新检查点)
    
    Returns:
        checkpoint 数据，或 None
    """
    # 从 memory 中搜索
    result = memory(
        action="search",
        target="memory",
        query=checkpoint_id or task_id or "itp_checkpoint"
    )
    
    if not result.get("content"):
        return None
    
    try:
        # 尝试解析 JSON
        entries = json.loads(result[0].content) if isinstance(result, list) else json.loads(result)
        
        if checkpoint_id:
            # 查找特定ID
            for entry in entries:
                if entry.get("checkpoint_id") == checkpoint_id:
                    return entry
        elif task_id:
            # 查找该任务的最新检查点
            task_checkpoints = [
                e for e in entries
                if e.get("task_id") == task_id
            ]
            if task_checkpoints:
                return max(task_checkpoints, key=lambda x: x.get("created_at", ""))
        
        # 默认返回最新
        return max(entries, key=lambda x: x.get("created_at", ""))
        
    except Exception as e:
        print(f"加载检查点失败: {e}")
        return None


def list_checkpoints(task_id: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
    """
    列出检查点
    
    Args:
        task_id: 过滤特定任务的检查点
        limit: 返回数量限制
    
    Returns:
        检查点列表
    """
    result = memory(
        action="search",
        target="memory",
        query="itp_checkpoint"
    )
    
    if not result or not result.get("content"):
        return []
    
    try:
        entries = json.loads(result) if isinstance(result, str) else result
        if task_id:
            entries = [e for e in entries if e.get("task_id") == task_id]
        
        # 按时间排序
        entries = sorted(entries, key=lambda x: x.get("created_at", ""), reverse=True)
        return entries[:limit]
        
    except Exception as e:
        print(f"列出检查点失败: {e}")
        return []


def format_checkpoint_info(checkpoint: Dict[str, Any]) -> str:
    """格式化检查点信息用于显示"""
    return f"""
┌────────────────────────────────────────────────────────┐
│ 检查点信息                                              │
├────────────────────────────────────────────────────────┤
│ ID: {checkpoint.get('checkpoint_id', 'N/A')[:40]}       │
│ 任务: {checkpoint.get('task_id', 'N/A')}                 │
│ 阶段: {checkpoint.get('current_stage', 'N/A')}           │
│ 步骤: {checkpoint.get('step', 0)}                       │
│ 时间: {checkpoint.get('created_at', 'N/A')}                │
│ 版本: {checkpoint.get('metadata', {}).get('version', 'N/A')} │
└────────────────────────────────────────────────────────┘
"""


def resume_from_checkpoint(
    checkpoint_id: Optional[str] = None,
    task_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    从检查点恢复任务
    
    Args:
        checkpoint_id: 检查点ID
        task_id: 任务ID (加载最新检查点)
    
    Returns:
        {
            "success": bool,
            "checkpoint": checkpoint 或 None,
            "message": str
        }
    """
    checkpoint = load_checkpoint(checkpoint_id, task_id)
    
    if not checkpoint:
        return {
            "success": False,
            "checkpoint": None,
            "message": f"未找到检查点 (checkpoint_id={checkpoint_id}, task_id={task_id})"
        }
    
    # 恢复 todo 状态
    todo_state = checkpoint.get("todo_state", {})
    if todo_state:
        from hermes_tools import todo
        todo(todos=todo_state.get("todos", []), merge=False)
    
    return {
        "success": True,
        "checkpoint": checkpoint,
        "message": f"已从 {checkpoint.get('current_stage')} 阶段恢复",
        "next_stage": get_next_stage(checkpoint.get("current_stage", "T1")),
        "intermediate_results": checkpoint.get("intermediate_results", {})
    }


def get_next_stage(current_stage: str) -> str:
    """获取下一阶段"""
    stages = ["T1", "T2", "T3", "T4"]
    try:
        idx = stages.index(current_stage)
        if idx < len(stages) - 1:
            return stages[idx + 1]
        return "completed"
    except ValueError:
        return "T1"


def auto_save_if_needed(
    current_step: int,
    auto_save_interval: int = 5,
    **kwargs
) -> Optional[str]:
    """
    根据配置自动保存检查点
    
    Args:
        current_step: 当前步骤编号
        auto_save_interval: 自动保存间隔（步数）
        **kwargs: 传递给 save_checkpoint 的其他参数
    
    Returns:
        checkpoint_id 或 None
    """
    if current_step > 0 and current_step % auto_save_interval == 0:
        return save_checkpoint(**kwargs)
    return None


# 注册到 Hermes 工具注册表 (如果可用)
try:
    from tools.registry import registry
    
    registry.register(
        name="itp_save_checkpoint",
        toolset="itp",
        schema={
            "name": "itp_save_checkpoint",
            "description": "保存 ITP 任务检查点",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "string", "description": "任务ID"},
                    "current_stage": {"type": "string", "enum": ["T1", "T2", "T3", "T4"]},
                    "todo_state": {"type": "object"},
                    "intermediate_results": {"type": "object"},
                    "metadata": {"type": "object"}
                },
                "required": ["task_id", "current_stage", "todo_state", "intermediate_results"]
            }
        },
        handler=lambda args, **kw: json.dumps(save_checkpoint(**args)),
        check_fn=lambda: True
    )
    
    registry.register(
        name="itp_load_checkpoint",
        toolset="itp",
        schema={
            "name": "itp_load_checkpoint",
            "description": "加载 ITP 任务检查点",
            "parameters": {
                "type": "object",
                "properties": {
                    "checkpoint_id": {"type": "string"},
                    "task_id": {"type": "string"}
                }
            }
        },
        handler=lambda args, **kw: json.dumps(load_checkpoint(**args) or {}),
        check_fn=lambda: True
    )
    
    registry.register(
        name="itp_resume_checkpoint",
        toolset="itp",
        schema={
            "name": "itp_resume_checkpoint",
            "description": "从检查点恢复 ITP 任务",
            "parameters": {
                "type": "object",
                "properties": {
                    "checkpoint_id": {"type": "string"},
                    "task_id": {"type": "string"}
                }
            }
        },
        handler=lambda args, **kw: json.dumps(resume_from_checkpoint(**args)),
        check_fn=lambda: True
    )
    
    registry.register(
        name="itp_list_checkpoints",
        toolset="itp",
        schema={
            "name": "itp_list_checkpoints",
            "description": "列出 ITP 检查点",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "string"},
                    "limit": {"type": "integer", "default": 10}
                }
            }
        },
        handler=lambda args, **kw: json.dumps(list_checkpoints(**args)),
        check_fn=lambda: True
    )
    
    print("[ITP] 检查点工具已注册")
    
except ImportError:
    # 不在 Hermes 环境中，仅作为模块使用
    pass
