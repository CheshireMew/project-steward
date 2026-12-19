from __future__ import annotations

import unittest
from pathlib import Path

from test_project_audit_checklist import method_references, section


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
DATA = REFERENCES / "data-consumption-contracts.md"
AUDIT = REFERENCES / "project-audit-data-and-lifecycle.md"
CACHE = REFERENCES / "cache-media-and-network-performance.md"


class HistoricalDataGovernanceTests(unittest.TestCase):
    def test_history_topics_have_one_owner_and_reachable_parents(self) -> None:
        cases = (
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 历史的形成方式与有效起点"),
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 字段完整性逐记录传递"),
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 历史时间范围与分页端点"),
            (DATA, "## 5. 时间窗口不能用记录数量代替", "### 派生序列与实际显示位置"),
            (CACHE, "## 2. 后台切换与请求缓存", "### 来源回看窗口与持久历史分别读取"),
        )
        sources = {p: p.read_text(encoding="utf-8").splitlines()
                   for p in REFERENCES.glob("*.md")}
        for owner, parent, topic in cases:
            with self.subTest(topic=topic):
                self.assertEqual([p for p, lines in sources.items() if topic in lines], [owner])
                self.assertIn(topic, section(owner, parent).splitlines())
                self.assertTrue(section(owner, topic).partition("\n")[2].strip())
        for heading in ("## 改动前预防", "## 根因治理"):
            self.assertEqual(method_references(section(ROOT / "SKILL.md", heading)).count(
                "references/data-consumption-contracts.md"), 1)

    def test_audit_rows_bind_boundaries_to_evidence_and_existing_owners(self) -> None:
        checklist = section(AUDIT, "### 外部数据的能力与结果覆盖")
        cases = (
            ("历史形成方式与资格起点", "历史的形成方式与有效起点", "旧存储", DATA),
            ("逐记录字段与聚合质量", "字段完整性逐记录传递", "稳定身份", DATA),
            ("历史日期与分页端点", "历史时间范围与分页端点", "相邻真实页面", DATA),
            ("派生序列按位置显示", "派生序列与实际显示位置", "位置、对应记录和实际读数", DATA),
            ("来源窗口与持久历史", "来源回看窗口与持久历史分别读取", "重建消费者", CACHE),
        )
        rows = [line.split("|")[1:-1] for line in checklist.splitlines()
                if line.startswith("| ")]
        for surface, topic, evidence, owner in cases:
            with self.subTest(surface=surface):
                matches = [row for row in rows if row[0].strip() == surface]
                self.assertEqual(len(matches), 1)
                self.assertIn(topic, matches[0][1])
                self.assertIn(evidence, matches[0][2])
                self.assertTrue(section(owner, "### " + topic))
        self.assertEqual(method_references(checklist), [DATA.name, "change-prevention.md"])
        lifecycle = section(AUDIT, "## 6. 审计数据与生命周期")
        route = next(line for line in lifecycle.splitlines()
                     if "历史分页与来源回看窗口" in line)
        self.assertEqual(method_references(route), ["active-state-projection-governance.md", CACHE.name])
        self.assertIn("冷热历史读取", route)

    def test_displayed_series_routes_preserve_each_consumer_and_observation(self) -> None:
        route = section(AUDIT, "## 6. 审计数据与生命周期")
        self.assertIn("本地计算的序列也适用", route)
        body = section(DATA, "### 派生序列与实际显示位置")
        self.assertIn(CACHE.name, method_references(body))
        for observation in (
            "分别列出计算和显示路径", "稳定记录身份", "独立期望值",
            "新序列与位置映射", "起点相同但前置记录数变化",
            "原窗口、另一窗口、返回原窗口", "旧请求迟到", "原时间不变",
            "预热区内的修订", "实际命中的记录", "未验证", "无位置对应关系",
        ):
            with self.subTest(observation=observation):
                self.assertIn(observation, body)

    def test_history_eligibility_distinguishes_allowed_recalculation_and_old_storage(self) -> None:
        body = section(DATA, "### 历史的形成方式与有效起点")
        for fact in ("正式发布日、统计基准日和方法生效日", "当前用户结果和正式合同",
                     "明确允许研究回算时", "由旧正式写入口保存的历史",
                     "实际存储、缓存命中及受影响消费者", "读取过滤不授权物理删除",
                     "没有这类历史差异的项目不增加日期门槛"):
            self.assertIn(fact, body)

    def test_partial_fields_propagate_without_fabrication_or_blocking_real_revisions(self) -> None:
        body = section(DATA, "### 字段完整性逐记录传递")
        for fact in ("数值恰好相等也不能单独证明字段缺失", "每个输出字段",
                     "不能把数值不同直接判为坏数据", "合法历史更正继续使用下文修订合同",
                     "字段更多也不自动取得更高权威", "真实写入、补数与周期聚合",
                     "范围内外变化", "消费端手写质量标记不能证明成立"):
            self.assertIn(fact, body)

    def test_supported_dates_cross_public_api_and_replay_keeps_its_own_cutoff(self) -> None:
        body = section(DATA, "### 历史时间范围与分页端点")
        for fact in ("API 参数校验", "负时间戳", "只在内存中成功转换不能证明 HTTP 入口可用",
                     "依赖支持范围", "分别冻结浏览、统计与回放", "实际接受记录和正式游标",
                     "两页相邻真实记录", "另经回放入口", "没有历史或回放承诺的项目不增加"):
            self.assertIn(fact, body)

    def test_source_window_expiry_requires_real_offline_persistent_consumption(self) -> None:
        body = section(CACHE, "### 来源回看窗口与持久历史分别读取")
        for fact in ("来源可回看范围、内存缓存有效期和持久历史保留", "持久表与已有冷归档",
                     "应用离线期间或从未取得的记录", "跨越中间空档", "未知覆盖",
                     "正式来源取得并保存", "结束旧消费者并重建", "隔离网络后经相同查询入口",
                     "预填内存命中", "没有持久化承诺的项目"):
            self.assertIn(fact, body)


if __name__ == "__main__":
    unittest.main()
