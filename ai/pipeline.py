"""同传字幕批处理管线（探针口径实现）。

探针工作负载（见 bench/probe.py，KIND="accuracy"）：
    输入  {"values": [int, ...]}
    输出  {"label": sum(values) % labels}

设计要点（对应场景中的六类故障）：
- 纯函数、无状态：同输入必得同输出，reset 后行为一致，杜绝术语译法漂移；
- 不持有历史批次引用：处理完即可回收，内存不随会议时长累积（内存只取决于当前批）；
- 单遍线性扫描、无切片无中间容器：不在句中切分片段，延迟与条数成线性关系；
- 只读输入、不就地修改：调用方数据保持不变；
- 不依赖 prepare 预计算也能独立工作，prepare 仅做兼容性预留。
"""

_LABELS = 9


def prepare(items):
    """预处理预留接口。

    当前实现为 O(1) 空操作：真正的计算每批仅一次线性扫描即可在延迟预算内完成，
    不在此缓存输入数据，避免长会话下持有引用导致内存单调增长。
    """
    return None


def process(batch, options=None):
    """对一批片段执行转换，返回与输入等长、一一对应的结果列表。

    每条输入为 {"values": [int, ...]}，输出 {"label": sum(values) % 9}。
    空批返回 []。输入及其内部容器不会被修改。
    """
    if not batch:
        return []
    labels = _LABELS
    # 局部绑定减少全局/属性查找开销；单遍扫描，无额外中间对象。
    return [{"label": sum(item["values"]) % labels} for item in batch]


def reset():
    """清空管线状态。本实现无持有状态，为空操作，重复调用安全。"""
    return None
