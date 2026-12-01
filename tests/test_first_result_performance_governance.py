from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
MAIN = (ROOT / "SKILL.md").read_text(encoding="utf-8")
AUDIT = (REFERENCES / "project-audit.md").read_text(encoding="utf-8")
PERFORMANCE = (REFERENCES / "project-performance-governance.md").read_text(encoding="utf-8")
MEDIA = (REFERENCES / "cache-media-and-network-performance.md").read_text(encoding="utf-8")
FIRST_PICTURE = "### 首次画面与附属准备分开调度"
FIRST_MEASUREMENT = "### 首次可用计时先证明成功条件"


def section(text: str, heading: str) -> str:
    if text.splitlines().count(heading) != 1:
        raise AssertionError(f"Expected one section: {heading}")
    return text.split(heading + "\n", 1)[1].split("\n## ", 1)[0].split("\n### ", 1)[0]


class FirstResultPerformanceGovernanceTests(unittest.TestCase):
    def assert_details(self, text: str, *details: str) -> None:
        for detail in details:
            with self.subTest(detail=detail):
                self.assertIn(detail, text)

    def assert_owner(self, heading: str, filename: str) -> None:
        owners = [path.name for path in REFERENCES.glob("*.md")
                  if heading in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [filename])

    def test_existing_routes_reach_the_specialist_and_measurement_owners(self) -> None:
        prevention = MAIN.split("## 改动前预防", 1)[1].split("## 根因治理", 1)[0]
        remediation = MAIN.split("## 根因治理", 1)[1].split("## 外部工具兼容性", 1)[0]
        audit = section(AUDIT, "## 8. 审计性能、资源与规模")
        for route in (prevention, remediation, audit):
            self.assertIn("project-performance-governance.md", route)
        media_route = section(PERFORMANCE, "### 数据、缓存、媒体和网络")
        self.assert_details(media_route, "固定读取 `cache-media-and-network-performance.md`", "音视频预览与导出")
        # The new section remains under the native-media boundary, not an
        # unconditional requirement on every performance request.
        self.assertIn(FIRST_PICTURE, MEDIA.split("## 4.", 1)[1].split("## 5.", 1)[0])
        measurement = PERFORMANCE.split("## 5. 建立可比较的测量证据", 1)[1].split("## 6.", 1)[0]
        self.assertIn(FIRST_MEASUREMENT, measurement)
        self.assert_owner(FIRST_PICTURE, "cache-media-and-network-performance.md")
        self.assert_owner(FIRST_MEASUREMENT, "project-performance-governance.md")

    def test_initial_loading_does_not_inherit_an_unneeded_edit_debounce(self) -> None:
        first = section(MEDIA, FIRST_PICTURE)
        self.assert_details(first,
            "先确认现有按需读取是否已经成立，并实测首帧关键路径",
            "不能仅因存在加载提示就新增分段缓存",
            "首次打开、切换素材或序列与连续编辑分开判断",
            "防抖服务需要合并的重复编辑",
            "不套用随片段数量增长的等待",
            "不把全部等待统一清零",
            "调度继续绑定当前对象和请求代次")

    def test_deferred_work_preserves_demand_recovery_and_full_results(self) -> None:
        first = section(MEDIA, FIRST_PICTURE)
        self.assert_details(first,
            "只有当前主结果确实需要的工作才阻塞首帧",
            "首帧真正可消费后按既有有界资源合同继续",
            "后续由实际定位、播放或滚动需求触发",
            "不能要求先完成全部前序区间",
            "重新安排当前需求并拒绝旧代迟到结果",
            "失败、取消、离开与关闭分别收口",
            "不能被旧加载标记永久搁置",
            "解除暂停核对附属结果自动恢复",
            "延后准备不降低内容完整性、清晰度或离线导出要求",
            "没有媒体预览时不增加这项检查")

    def test_first_result_uses_the_current_consumption_identity(self) -> None:
        measurement = section(PERFORMANCE, FIRST_MEASUREMENT)
        self.assert_details(measurement,
            "计时起点绑定正式用户动作",
            "当前对象、请求代次及目标内容的实际消费事件",
            "只有证明与该消费事件等价时才可作为代理",
            "不能仅凭它们宣称首帧、可操作或完整结果已经到达",
            "测量订阅或轮询不得反复遍历整个活动视图")

    def test_failed_waits_cannot_be_promoted_to_successful_timings(self) -> None:
        measurement = section(PERFORMANCE, FIRST_MEASUREMENT)
        self.assert_details(measurement,
            "成功、错误、超时、取消和对象缺失",
            "循环返回后必须重新核对目标成功条件",
            "不记录成功里程碑、不把失败耗时混入正常延迟",
            "不让上下文管理器的正常退出自动生成通过",
            "准确失败原因和未到达的边界",
            "使正式执行入口得到相应失败状态")

    def test_waiter_qualification_has_positive_and_adversarial_cases(self) -> None:
        measurement = section(PERFORMANCE, FIRST_MEASUREMENT)
        self.assert_details(measurement,
            "通过同一等待器和结果消费者",
            "真实成功、目标始终未到达、生产者错误及旧代结果迟到",
            "失败路径在预算内退出且不产生成功记录",
            "只检查最终报告文件存在，不能证明判定成立",
            "无异步首次可用主张时，不增加等待器或媒体验证")


if __name__ == "__main__":
    unittest.main()
