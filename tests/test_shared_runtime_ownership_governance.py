from __future__ import annotations

import unittest
from pathlib import Path

from test_project_audit_checklist import method_references, section


SKILL_ROOT = Path(__file__).resolve().parents[1]
SKILL_TEXT = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
DURABLE_METHOD_TEXT = (SKILL_ROOT / "references" / "durable-operation-governance.md").read_text(encoding="utf-8")
DURABLE_VERIFICATION_TEXT = (SKILL_ROOT / "references" / "durable-operation-verification.md").read_text(encoding="utf-8")
DURABLE_TEXT = DURABLE_METHOD_TEXT + DURABLE_VERIFICATION_TEXT


class DurableOperationAndVerificationGovernanceTests(unittest.TestCase):
    def test_discoverable_sessions_use_shared_admission_leases(self) -> None:
        for route_fragment in (
            "常驻有状态服务中可发现会话与共享资源",
            "会话准入与释放竞争",
        ):
            with self.subTest(route_fragment=route_fragment):
                self.assertIn(route_fragment, SKILL_TEXT)

        ordered = (
            "同一原子边界内验证对象仍可发现",
            "增加活动使用者并返回共享准入租约",
            "移出可发现集合并标记为 `closing`",
            "等待已经发放的共享准入租约归零",
            "取得对象的独占写入或关闭权",
        )
        positions = [DURABLE_TEXT.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "查表后返回裸对象，再由调用者晚些时候加锁",
            "派生工作必须在原命令释放前取得自己的租约",
            "不能用一把覆盖会话整个生命期的排他锁",
            "关闭计划按实际资源域分类",
            "读取项目状态的工作在项目释放前排空或结束",
            "状态保持 `closing` 且所有权未知",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DURABLE_TEXT)

    def test_shared_service_idle_covers_real_execution_after_client_detach(self) -> None:
        method = DURABLE_METHOD_TEXT.split("### 可发现会话与共享资源先取得准入租约", 1)[1].split("### 唯一运行权", 1)[0]
        verification = DURABLE_VERIFICATION_TEXT.split("23. ", 1)[1].split("25. ", 1)[0]
        for detail in (
            "客户端退出只释放自己拥有的工作与租约",
            "不自动取得共享服务的全局停止权", "持久任务数为零不等于空闲",
            "连接断开、等待取消或调用超时不证明底层执行结束",
            "真实执行所有者保持到最后一次资源使用完成",
            "空闲判定与停止准入仍在同一原子边界", "纯即时命令不为此新增持久任务账本",
        ):
            self.assertIn(detail, method)
        for detail in (
            "新命令准入与空闲关闭", "持久任务数为零时保持真实 CLI／RPC 执行",
            "正常关闭界面", "断开传输、取消等待和触发超时",
            "直到实际完成才释放租约", "其它服务和客户端不受影响",
        ):
            self.assertIn(detail, verification)

    def test_execution_topology_changes_reprove_shared_state_ownership(
        self,
    ) -> None:
        ordered = (
            "旧的“天然串行”结论立即失效",
            "重新建立执行拓扑与共享状态矩阵",
            "覆盖整个在途使用区间",
            "用受控屏障让它们在共享边界前形成重叠",
        )
        positions = [DURABLE_TEXT.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "不能证明仲裁器自身的可变状态",
            "操作身份、generation 和终态隔离继续负责关联结果，不能冒充执行互斥",
            "共享服务或原生资源的最大在途进入数符合合同",
            "把测试改成串行，不能证明执行拓扑已经安全",
            "内部已经创建的框架资源和子对象",
            "计时器、读取器、套接字、订阅、回调和句柄",
            "会随所有者正式迁移",
            "在原上下文停止并在目标上下文重建",
            "跨上下文启动、停止或销毁警告属于失败",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DURABLE_TEXT)


class SharedStorageOwnershipTests(unittest.TestCase):
    database = SKILL_ROOT / "references" / "database-transaction-governance.md"

    def test_shared_resource_is_checked_across_distinct_objects(self) -> None:
        body = section(self.database, "### 多对象共享的写入约束")
        for fact in ("实际扣减、预留与释放", "本次净变化", "保留合法预留",
                     "单独可行、合计超额", "独立读取", "流水与失败方状态",
                     "额度充足", "独立额度", "无关请求不被误拒"):
            self.assertIn(fact, body)

    def test_sync_and_history_protect_only_live_dependencies(self) -> None:
        parent = section(self.database, "## 1. 冻结实际事务与写入入口")
        sync = "### 同步缺席与删除证据"
        history = "### 历史裁剪与恢复依赖"
        for heading in (sync, history):
            self.assertIn(heading, parent.splitlines())
        deletion = section(self.database, sync)
        for fact in ("共同基线", "本地已接收该版本", "当前枚举完整", "冲突副本尚未落地",
                     "不能推断删除", "复核目标版本", "不能仅推进同步位置"):
            self.assertIn(fact, deletion)
        self.assertEqual(method_references(deletion), ["durable-operation-governance.md"])
        retention = section(self.database, history)
        for fact in ("未提交草稿", "基线和中间增量", "原子切换引用",
                     "重开后还原正文", "核对冲突判断", "解除最后一处引用"):
            self.assertIn(fact, retention)


if __name__ == "__main__":
    unittest.main()
