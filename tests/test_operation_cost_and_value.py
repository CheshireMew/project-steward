from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
PERFORMANCE_TEXT = (REFERENCES / "project-performance-governance.md").read_text(encoding="utf-8")
COST_NAME = "operation-cost-and-value.md"
COST_TEXT = (REFERENCES / COST_NAME).read_text(encoding="utf-8")


class OperationCostAndValueGovernanceTests(unittest.TestCase):
    def test_amplification_and_all_queue_layers_are_audited(self) -> None:
        for fragment in (
            "代表性单次成本 × 实际次数",
            "每条进度写数据库",
            "每个事件重新读取完整任务",
            "操作系统或原生事件队列",
            "线程池或执行器内部等待队列",
            "按键合并映射",
            "不可丢终态",
            "最终权威状态能通过快照或协调扫描恢复",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, COST_TEXT)

    def test_stream_shape_and_observability_sinks_are_first_class_work(self) -> None:
        amplification = COST_TEXT.split("## 2. 沿完整用户链计算工作放大", 1)[1]
        ordered = (
            "总字节量",
            "分片数量与分布",
            "未消费尾部",
            "累计复制和扫描字节",
            "代表性重复分片",
            "一个会跨越协议或 token 边界的对抗切分",
        )
        positions = [amplification.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "一个短前缀加一个剩余大块",
            "日志、追踪、审计、持久重放、缓存和调试导出",
            "正式下游消费者",
            "权威无损记录和有界诊断投影分别核算",
            "二级消费者仍无必要地完整物化并持久化同一大对象",
            "不能为了更快静默降低可诊断性",
            "一次性处理已有权威小上限的内存值",
            "不触发流式工作形状与观测副本闭包",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, amplification)

        closure = PERFORMANCE_TEXT.split("## 6. 修复交接与二次性能复审", 1)[1]
        self.assertIn("真实重复分片下产生累计复制或扫描放大", closure)
        self.assertIn("无必要地完整物化同一大对象", closure)

    def test_cost_owner_is_reached_from_performance_without_duplicate_method(self) -> None:
        route = PERFORMANCE_TEXT.split("## 3. 沿完整用户链计算工作放大", 1)[1].split(
            "## 4. 按真实表面检查性能所有权", 1
        )[0]
        self.assertEqual(route.count(f"`{COST_NAME}`"), 1)
        self.assertIn("完整读取", route)
        self.assertNotIn("为核心结果建立端到端放大账本", route)
        for heading in ("## 1. 逐步判断必要性与等待", "## 2. 沿完整用户链计算工作放大"):
            owners = [p.name for p in REFERENCES.glob("*.md") if heading in p.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(owners, [COST_NAME])
        audit = (REFERENCES / "project-audit.md").read_text(encoding="utf-8")
        performance = audit.split("## 8. 审计性能、资源与规模", 1)[1].split("## 9.", 1)[0]
        self.assertIn("固定读取 `project-performance-governance.md`", performance)
        self.assertIn("每步必要性、处理判断、最早可用与完整完成时点、等待范围", PERFORMANCE_TEXT)

    def test_necessity_review_preserves_dependencies_and_instant_operation_scope(self) -> None:
        value = COST_TEXT.split("## 1. 逐步判断必要性与等待", 1)[1].split("## 2.", 1)[0]
        ordered = (
            "交付的结果或防止的准确失败", "执行时点、次数、耗时与证据来源",
            "用户最早取得可消费主结果所需的依赖", "本步骤是否属于该依赖",
            "处理判断：保留同步 / 提前准备或复用 / 后台继续 / 按条件启用 / 合并或移除 / 替换实现",
            "判断理由、替代成本、仍须保持的正确性与失败恢复条件",
        )
        positions = [value.index(item) for item in ordered]
        self.assertEqual(positions, sorted(positions))
        for item in (
            "不能把已经实现、名称带校验、运行在后台或理论上更可靠当成保留理由",
            "来源、信任边界、可变事实或提交时点不同", "低成本但没有收益",
            "操作被接受、主结果可消费、完整操作终态和界面恢复可操作",
            "先证明它自身的全部必要依赖已经成功", "失败不能倒写已经成立的主结果",
            "不能把请求已接受说成完成", "durable-operation-governance.md",
            "active-state-projection-governance.md", "原重复处理仍是开放项",
            "普通即时操作不为这份检查新增持久任务、队列、确认页或进度设施",
        ):
            with self.subTest(item=item):
                self.assertIn(item, value)


if __name__ == "__main__":
    unittest.main()
