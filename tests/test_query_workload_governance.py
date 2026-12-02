from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / "SKILL.md").read_text(encoding="utf-8")
PERFORMANCE = (ROOT / "references/project-performance-governance.md").read_text(
    encoding="utf-8"
)
OWNER = (ROOT / "references/cache-media-and-network-performance.md").read_text(
    encoding="utf-8"
)


def section(text: str, heading: str) -> str:
    """Read one exact Markdown owner, including its subordinate sections."""
    lines = text.splitlines()
    start = lines.index(heading)
    depth = len(heading) - len(heading.lstrip("#"))
    for end in range(start + 1, len(lines)):
        candidate = lines[end]
        if candidate.startswith("#") and len(candidate) - len(candidate.lstrip("#")) <= depth:
            return "\n".join(lines[start:end])
    return "\n".join(lines[start:])


class QueryWorkloadGovernanceTests(unittest.TestCase):
    def assert_owned(self, heading: str) -> str:
        self.assertEqual(OWNER.splitlines().count(heading), 1)
        owners = [
            path.name
            for path in (ROOT / "references").glob("*.md")
            if heading in path.read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual(owners, ["cache-media-and-network-performance.md"])
        self.assertNotIn(heading, PERFORMANCE)
        self.assertNotIn(heading, MAIN)
        return section(OWNER, heading)

    def test_query_source_and_subscription_requests_reach_one_specialist(self) -> None:
        route = section(PERFORMANCE, "### 数据、缓存、媒体和网络")
        for condition in ("区间／批量查询", "多源读取", "活动订阅"):
            with self.subTest(condition=condition):
                self.assertIn(condition, route)
                self.assertIn(condition, OWNER.split("## 1.", 1)[0])
        self.assertEqual(route.count("`cache-media-and-network-performance.md`"), 1)
        self.assertIn("固定读取", route)
        audit = section(MAIN, "## 项目综合审计")
        self.assertIn("`references/project-performance-governance.md`", audit)
        self.assertIn("`project-performance-governance.md`", OWNER)

    def test_read_planning_preserves_semantics_and_checks_the_complete_hit(self) -> None:
        rules = self.assert_owned("### 读取范围、粒度与预热按结果决定")
        for obligation in (
            "真实依赖", "日期边界", "端点开闭", "信息可用时点",
            "条数足够不等于连续覆盖", "调用次数、返回量、粒度和窗口",
            "完整命中、真实缺口及不需要预热的分支", "已确认缺口",
        ):
            with self.subTest(obligation=obligation):
                self.assertIn(obligation, rules)
        self.assertIn("没有相关读取或预热分支时", rules)
        self.assertLess(rules.index("先证明请求范围是否完整"), rules.index("再读取实际缺口"))

    def test_cache_hit_evidence_spans_the_running_work(self) -> None:
        rules = self.assert_owned("### 缓存命中仍有计算与调度成本")
        for boundary in (
            "解码、序列化、校验、复制、执行器排队", "线程或进程",
            "解释器锁", "真正执行期间", "持续取得调度心跳",
            "最大停顿", "总耗时", "队列上界", "一次首个回调只证明",
            "输入、冷热状态和测量阶段一致", "隔离诊断自扰",
        ):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, rules)

    def test_independent_sources_preserve_required_and_partial_results(self) -> None:
        rules = self.assert_owned("### 独立来源按完成依赖返回")
        for state in (
            "必要完成依赖", "可独立展示部分", "必要来源缺失",
            "首次载入", "后台刷新", "版本、新鲜度、失败",
            "失败来源", "必要与非必要来源失败、恢复", "旧对象响应",
        ):
            with self.subTest(state=state):
                self.assertIn(state, rules)
        self.assertIn("没有多来源时不增加聚合层", rules)
        self.assertIn("活动状态方法负责", rules)

    def test_hidden_consumers_resume_without_replaying_live_business(self) -> None:
        rules = self.assert_owned("### 隐藏消费与持续业务分别拥有订阅")
        for owner in (
            "渲染、指标计算、列表刷新", "提醒、监测或业务操作",
            "隐藏与真正销毁", "最后一条可变记录", "历史补拉与实时增量",
            "权威快照协调", "历史补数不补做实时业务",
            "补数中再次离开", "正式消费者",
        ):
            with self.subTest(owner=owner):
                self.assertIn(owner, rules)

    def test_capacity_and_partial_coverage_cross_the_real_boundary(self) -> None:
        rules = self.assert_owned("### 容量限制、分页与部分完成贯穿消费者")
        chain = ("用户允许范围", "实际工作量", "单请求上限", "分页或分段", "完整结果")
        positions = [rules.index(step) for step in chain]
        self.assertEqual(positions, sorted(positions))
        for result in (
            "最后一条是否可达", "端点、重复、空档、尾段",
            "读取一致性", "部分完成", "缺失范围", "保持未知",
            "上限前、等于上限、刚超过上限", "真实分页或分段生产者",
        ):
            with self.subTest(result=result):
                self.assertIn(result, rules)
        self.assertIn("没有分页或范围承诺时", rules)

    def test_query_order_is_owned_and_preserves_intentional_global_subsets(self) -> None:
        rules = self.assert_owned("### 筛选、排序、计数与截断按查询语义排列")
        self.assertIn("目标范围先进入权威查询", rules)
        self.assertIn("超过单页或预取上限的无关记录", rules)
        self.assertIn("计数与页面消费同一查询身份", rules)
        self.assertIn("全局前若干项中的子集", rules)
        self.assertIn("保留其有意截断", rules)

    def test_waiting_budgets_and_shared_cancellation_have_distinct_owners(self) -> None:
        rules = section(OWNER, "### 请求全过程的截止与恢复")
        for stage in (
            "客户端、代理、服务端与下游", "串行页、分段、重试退避",
            "父层等待与子层生产必须相容", "合法慢操作在预算内完成",
            "每个等待者与共享生产者", "两个正式调用", "最后一个离开",
            "没有共享在途工作时不新增协调器",
        ):
            with self.subTest(stage=stage):
                self.assertIn(stage, rules)
        self.assertIn("`durable-operation-governance.md`", rules)

    def test_poll_recovery_delegates_retry_eligibility_without_resubmitting(self) -> None:
        rules = section(OWNER, "### 周期读取必须接受有效结果")
        self.assertIn("`hard-to-reproduce-diagnostics.md`", rules)
        for outcome in ("业务的终态分别成立", "不重新提交业务", "后续状态仍到达消费者", "不可重试失败"):
            with self.subTest(outcome=outcome):
                self.assertIn(outcome, rules)


    def test_extra_cache_has_incremental_value_and_complete_exit_contract(self) -> None:
        rules = self.assert_owned('### 额外缓存先证明增量价值')
        self.assertLess(rules.index('单进程加速'), rules.index('同输入、同并发'))
        self.assertLess(rules.index('收益尚未验证'), rules.index('获准移除时'))
        for boundary in ('多进程或多实例共享', '已有内存缓存', '安装和启动及故障处理成本',
                         '权威状态、锁、队列或跨实例协调', '配置、依赖锁、健康状态与启动消费者',
                         '容量上限、过期和返回对象隔离', '`external-tool-compatibility.md`'):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, rules)
        route = section(PERFORMANCE, '### 数据、缓存、媒体和网络')
        self.assertIn('`cache-media-and-network-performance.md`', route)


if __name__ == "__main__":
    unittest.main()
