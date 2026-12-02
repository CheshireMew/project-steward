from __future__ import annotations

import unittest
from pathlib import Path

from test_active_state_projection_governance import section


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
OWNER = "cache-media-and-network-performance.md"
NETWORK = (REFERENCES / OWNER).read_text(encoding="utf-8")


class PeriodicReadsAndFeedbackGovernanceTests(unittest.TestCase):
    def test_network_contracts_have_one_owner_on_reachable_routes(self) -> None:
        texts = {
            path.name: path.read_text(encoding="utf-8")
            for path in REFERENCES.glob("*.md")
        }
        for heading in (
            "### 周期读取必须接受有效结果",
            "### 持续连接分别核对建连、存活与数据新鲜度",
            "### 附属提示与业务完成分开",
        ):
            with self.subTest(heading=heading):
                self.assertEqual(
                    [name for name, text in texts.items() if heading in text.splitlines()],
                    [OWNER],
                )
        performance = section(
            texts["project-performance-governance.md"], "### 数据、缓存、媒体和网络"
        )
        lifecycle = section(texts["project-audit-data-and-lifecycle.md"], "## 6. 审计数据与生命周期")
        for route in (performance, lifecycle):
            self.assertEqual(route.count(OWNER), 1)
        for trigger in ("轮询", "提示等待", "固定读取"):
            self.assertIn(trigger, performance)
        self.assertIn("存在周期读取、附属网络提示", lifecycle)
        self.assertIn("不因没有缓存而跳过", lifecycle)

    def test_periodic_reads_distinguish_query_identity_from_timer_attempts(self) -> None:
        contract = section(NETWORK, "### 周期读取必须接受有效结果")
        for detail in (
            "查询身份、请求尝试和触发周期",
            "同一查询的定时触发不能持续使在途响应失效",
            "当前消费者必须能够接受成功结果",
            "旧查询响应仍须拒绝",
            "复用现有请求所有者",
            "合并同键在途请求、跳过重复触发或在完成后重新计时",
            "手动刷新怎样加入或接续",
            "不能靠无限等待避免响应失效",
            "不能让旧尝试清除新尝试的等待状态",
            "离开页面或关闭时停止后续调度",
            "在途工作仍由原所有者收口",
        ):
            with self.subTest(detail=detail):
                self.assertIn(detail, contract)

    def test_periodic_acceptance_reaches_the_consumer_under_slow_success(self) -> None:
        contract = section(NETWORK, "### 周期读取必须接受有效结果")
        for detail in (
            "从正式入口延迟实际响应",
            "跨过多个轮询触发",
            "至少一次成功响应被当前消费者接受",
            "最大在途数和等待状态",
            "切换查询再释放旧响应",
            "失败或截止后的恢复",
            "离开或关闭后不再发起请求",
            "只数请求成功次数",
            "没有周期读取时不增加调度器",
        ):
            with self.subTest(detail=detail):
                self.assertIn(detail, contract)

    def test_continuous_connections_separate_establishment_liveness_and_data(self) -> None:
        contract = section(NETWORK, "### 持续连接分别核对建连、存活与数据新鲜度")
        for detail in (
            "业务事件稀疏不等于连接断开", "连接存活也不证明数据新鲜",
            "data-consumption-contracts.md", "建连与握手有合同内的有限截止",
            "不能对健康长连接套用普通短请求总时限",
            "卡住的连接中状态不能阻止合法重试",
            "先收口准确旧尝试的连接、计时器和在途登记",
            "迟到的打开、关闭与失败回调不得接管新连接",
            "业务静默但协议存活", "建立或握手停滞", "数据过期但传输仍存活",
            "过期输入由正式业务消费者拒绝", "最终关闭后核对资源",
            "只有短请求或不可变静态读取时不增加心跳、长连接或恢复系统",
        ):
            with self.subTest(detail=detail):
                self.assertIn(detail, contract)

    def test_optional_feedback_releases_business_ownership_without_losing_results(self) -> None:
        contract = section(NETWORK, "### 附属提示与业务完成分开")
        for detail in (
            "按正式结果合同区分必要完成确认与附属提示",
            "durable-operation-governance.md",
            "合同明确允许提示失败而业务仍成立",
            "正式业务结果提交后",
            "不得继续占用收件任务、处理资格或关键业务锁",
            "现有有界任务所有者",
            "容量满时的产品语义、总截止、失败记录和关闭排空",
            "提示失败不得把已提交业务改成失败或重新执行业务生产者",
            "必要完成确认、权威状态和正式结果仍走既有无损路径",
            "正式业务入口完成提交后暂停真实提示请求",
            "同一处理入口的下一项合法操作仍能执行",
            "原业务副作用只发生一次、终态不变且失败可解释",
            "没有附属网络提示时不新增队列或完成状态",
        ):
            with self.subTest(detail=detail):
                self.assertIn(detail, contract)


if __name__ == "__main__":
    unittest.main()
