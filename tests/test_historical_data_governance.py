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
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 时间筛选从输入核对到命中记录"),
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 历史的形成方式与有效起点"),
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 字段完整性逐记录传递"),
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 历史时间范围与分页端点"),
            (DATA, "## 2. 时间在进入权威边界前保留语义", "### 有效条数与连续进度"),
            (DATA, "## 3. 历史恢复与实时动作使用不同消费资格", "### 缓存键稳定时仍按结果判定复用资格"),
            (DATA, "## 4. 展示快照不能替代业务就绪", "### 多条件筛选的缺失值"),
            (DATA, "## 4. 展示快照不能替代业务就绪", "### 单字段解析失败的影响范围"),
            (DATA, "## 4. 展示快照不能替代业务就绪", "### 跨入口追踪权威来源"),
            (DATA, "## 5. 时间窗口不能用记录数量代替", "### 辅助历史按实际用途保留"),
            (DATA, "## 5. 时间窗口不能用记录数量代替", "### 独立进度与共同截止"),
            (DATA, "## 5. 时间窗口不能用记录数量代替", "### 各来源进度与汇总状态"),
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

    def test_architecture_review_reaches_time_field_and_retention_boundaries(self) -> None:
        matrix = section(REFERENCES / "project-audit.md", "### 运行时边界按实际表面加载")
        rows = [line for line in matrix.splitlines() if DATA.name in method_references(line)]
        self.assertEqual(len(rows), 1)
        self.assertEqual(method_references(rows[0]), [DATA.name])
        surface = rows[0].split("|")[1]
        cases = (
            ("时间筛选", "时间筛选从输入核对到命中记录",
             ("固定业务时区", "用户本地时间", "带偏移的绝对时刻", "按约定时区解释"),
             ("两个不同时区", "相同查询区间", "各自时区独立计算预期",
              "实际请求", "服务端绑定的上下界", "最终返回的记录身份", "端点开闭")),
            ("字段解析", "单字段解析失败的影响范围",
             ("整条记录的准入条件", "独立判断继续执行", "未知或拒绝", "存储故障"),
             ("只改变一个字段", "真实解析失败", "实际写入", "依赖分支没有误执行",
              "修正字段", "按原约定拒绝")),
            ("辅助历史", "辅助历史按实际用途保留",
             ("关闭主归档", "合并各项依赖", "首次出现顺序", "不自行设期限或删除数据"),
             ("存量和持续新增", "裁剪前后", "保留规模", "原始位置与更新时间",
              "升级迁移和日常维护")),
        )
        for trigger, heading, decisions, evidence in cases:
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, surface)
                body = section(DATA, "### " + heading).partition("\n")[2].strip()
                contract, _, verification = body.partition("\n\n")
                for clause in decisions:
                    self.assertIn(clause, contract)
                for clause in evidence:
                    self.assertIn(clause, verification)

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

    def test_eligible_limit_and_continuous_progress_have_distinct_controls(self) -> None:
        body = section(DATA, "### 有效条数与连续进度")
        for fact in ("去重后计数", "沿正式游标向前补取", "保留原始截断顺序",
                     "区间外的附带记录", "已读位置和已完成位置", "允许稀疏采样",
                     "未完成尾项", "补齐并重启后", "副作用次数"):
            self.assertIn(fact, body)

    def test_cache_reuse_depends_on_business_outcome(self) -> None:
        body = section(DATA, "### 缓存键稳定时仍按结果判定复用资格")
        for fact in ("可重试失败", "成功响应中的处理中状态", "部分结果",
                     "有效空结果仍可复用", "同一键", "取得最终结果", "跨重启复查"):
            self.assertIn(fact, body)

    def test_missing_fields_block_only_undecided_candidates(self) -> None:
        body = section(DATA, "### 多条件筛选的缺失值")
        for fact in ("候选全集", "明确限定榜内", "满足、不满足与未知", "榜外可命中",
                     "必要字段缺失后恢复", "实际写入", "合取失败或析取成功", "有效空集"):
            self.assertIn(fact, body)

    def test_source_progress_and_aggregate_state_reach_distinct_consumers(self) -> None:
        body = section(DATA, "### 各来源进度与汇总状态")
        for fact in (
            "按来源还是按整个对象生效", "最近有效事件、最近处理完成和各方共同覆盖的位置",
            "汇总值不能充当每个来源的处理游标", "按提交顺序生效",
            "相同初始状态", "事件时间正序和逆序提交", "正式存储和实际消费者逐步读回",
            "所属来源仍可推进，最近有效事件不倒退", "重复提交或处理失败",
            "另一来源的资格与副作用次数", "唯一生效者", "不要求不同提交顺序选中同一来源",
        ):
            with self.subTest(fact=fact):
                self.assertIn(fact, body)
        self.assertIn("各来源进度与汇总依据", section(DATA, "## 7. 输出与停止"))

    def test_background_source_and_joint_cutoff_reach_actual_values(self) -> None:
        source = section(DATA, "### 跨入口追踪权威来源")
        for fact in ("前台请求、后台调度与恢复入口", "权威值与本地旧副本",
                     "关闭页面后从冷启动", "中断并恢复来源", "仍从本地取得"):
            self.assertIn(fact, source)
        joint = section(DATA, "### 独立进度与共同截止")
        for fact in ("不能把失败端的进度一起推进", "覆盖且口径兼容", "该点的各自状态",
                     "无法重建", "主判定完成与后续观察到期", "已有独立观察约定"):
            self.assertIn(fact, joint)
        self.assertEqual(method_references(joint), ["durable-operation-governance.md"])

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
