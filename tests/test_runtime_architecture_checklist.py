from __future__ import annotations

import unittest
from pathlib import Path

from test_project_audit_checklist import method_references, section


ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "SKILL.md"
AUDIT = ROOT / "references/project-audit.md"
DATABASE = ROOT / "references/database-transaction-governance.md"
DURABLE = ROOT / "references/durable-operation-governance.md"
VERIFY = ROOT / "references/durable-operation-verification.md"
ACTIVE = ROOT / "references/active-state-projection-governance.md"
DELIVERY = ROOT / "references/change-prevention-delivery-boundaries.md"
DATA = ROOT / "references/data-consumption-contracts.md"


class RuntimeArchitectureChecklistTests(unittest.TestCase):
    def require(self, path: Path, heading: str, *fragments: str) -> str:
        body = section(path, heading)
        for fragment in fragments:
            with self.subTest(owner=path.name, heading=heading, fragment=fragment):
                self.assertIn(fragment, body)
        return body

    def test_architecture_review_and_explanation_keep_distinct_routes(self) -> None:
        routes = section(MAIN, "## 角色与路由").splitlines()
        review = next(line for line in routes if line.startswith("3. "))
        explanation = next(line for line in routes if line.startswith("5. "))
        self.assertIn("架构正确性、前后端边界", review)
        self.assertIn("根因治理", review)
        self.assertIn("项目研究与讲解", explanation)
        self.require(
            MAIN, "## 根因治理",
            "限定架构范围，不扩成综合审计",
            "只要求讲解架构仍走项目研究与讲解",
        )
        self.assertNotIn(
            "references/database-transaction-governance.md",
            method_references(section(MAIN, "## 项目研究与讲解")),
        )

    def test_applicable_write_routes_reach_database_owner(self) -> None:
        target = "references/database-transaction-governance.md"
        for heading in ("## 改动前预防", "## 根因治理"):
            with self.subTest(route=heading):
                self.assertEqual(method_references(section(MAIN, heading)).count(target), 1)
        self.assertTrue((ROOT / target).is_file())
        self.require(
            DATABASE, "# 数据库事务边界",
            "普通短事务也适用，不要求为它建立持久任务账本",
            "不增加写入、迁移或真实数据运行权限",
        )

    def test_audit_surface_matrix_reaches_each_unique_owner(self) -> None:
        body = self.require(
            AUDIT, "## 5. 审计架构链",
            "讲解不启动本节", "不从已有发现或测试名称反推对象范围",
            "不为清单补造数据库、队列或协议",
        )
        expected = {
            "database-transaction-governance.md",
            "durable-operation-governance.md",
            "change-prevention-delivery-boundaries.md",
            "active-state-projection-governance.md",
            "project-performance-governance.md",
            "data-consumption-contracts.md",
            "agent-facing-cli-governance.md",
            "cache-media-and-network-performance.md",
        }
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        self.assertEqual(set(method_references(matrix)), expected)
        for name in expected:
            with self.subTest(owner=name):
                self.assertEqual(method_references(matrix).count(name), 1)
                self.assertTrue((AUDIT.parent / name).is_file())
        self.assertIn("原发现继续进入既有修复交接账本", body)

    def test_new_topics_have_exactly_one_method_owner(self) -> None:
        topics = {
            "# 数据库事务边界": DATABASE,
            "### 运行时边界按实际表面加载": AUDIT,
            "### 排队顺序按实际冲突定义": DURABLE,
            "### 外部游标先核对比较域": DURABLE,
            "### 正式发布与同意图重试": DURABLE,
            "### 任务领取跨越提交与交接": DURABLE,
            "### 异步请求的全部副作用共享当前身份": ACTIVE,
            "### 公开操作的响应合同必须完整可消费": DELIVERY,
        }
        sources = {
            path: path.read_text(encoding="utf-8").splitlines()
            for path in (ROOT / "references").glob("*.md")
        }
        for heading, owner in topics.items():
            with self.subTest(topic=heading):
                owners = [path for path, lines in sources.items() if heading in lines]
                self.assertEqual(owners, [owner])
                self.assertTrue(section(owner, heading).partition("\n")[2].strip())
        self.assertIn(
            "durable-operation-verification.md",
            method_references(section(DURABLE, "## 6. 验收入口")),
        )

    def test_query_projections_and_partial_commands_keep_one_write_owner(self) -> None:
        body = self.require(
            DATABASE, "### 查询投影与局部写入命令",
            "脱离存储会话的数据", "依赖懒加载或携带持久写入能力的 ORM 实体",
            "领域内部的 ORM 使用", "普通只读查询不因此变成长任务",
            "明确变更字段、冲突基线", "未修改、显式清空与恢复继承",
            "不得把读取投影转换为整行后重新保存", "在同一事务内读取当前记录",
            "未修改字段及其配置来源保持", "先识别既有结果，再判断新提交资格",
            "整体替换的命令按自身完整输入合同", "两个正式入口",
            "后来的修改不被覆盖", "存储会话结束后仍可被正式消费者使用",
        )
        self.assertEqual(method_references(body), [DURABLE.name])

    def test_unconfirmed_submission_reuses_original_intent_and_formal_receipt(self) -> None:
        body = self.require(
            DURABLE, "### 客户端未确认提交与服务端接受分开",
            "承诺断线或刷新恢复", "在传输前按账号、工作区保存",
            "原请求身份、目标、参数及版本基线",
            "客户端待确认、服务端接受、执行批次和结果回执分别关联",
            "重发原请求只确认同一意图，不授权重跑生产者",
            "在途调用合并", "新草稿不能改写原提交",
            "适配器验证的确定回执", "未知结果保留原意图，新决定另取身份",
            "只接受当前归属的意图", "拒绝或明确降为内存恢复",
            "协议与回执校验、合法失败差异归适配器", "业务去重由服务端保证",
        )
        self.assertEqual(set(method_references(body)), {ACTIVE.name, VERIFY.name})
        self.require(
            VERIFY, "## 6. 客户端未确认提交",
            "正式客户端动作", "暂停传输并读取真实待确认存储",
            "服务端真实提交后丢失响应", "改变当前草稿，再刷新",
            "发送的仍是原提交，服务端业务只执行一次",
            "同一意图加入同一在途请求", "同键不同参数",
            "各适配器分别验证", "成功、失败和清理路径",
            "恢复入口不能在新账号下重发旧意图", "正式存储边界写入失败",
            "普通瞬时操作保持原流程", "内存记录代替",
        )

    def test_dynamic_eligibility_is_checked_at_protected_write(self) -> None:
        self.require(
            DATABASE, "## 2. 会变化的资格在受保护写入点复核",
            "实际受保护的写入边界重新取得",
            "冻结的用户意图与持续有效的执行资格分开",
            "另一真实事务提交资格撤销或对象变化",
            "合法并发请求仍能完成",
        )

    def test_data_contract_is_reached_only_by_applicable_governance_routes(self) -> None:
        target = "references/data-consumption-contracts.md"
        for heading in ("## 改动前预防", "## 根因治理"):
            self.assertEqual(method_references(section(MAIN, heading)).count(target), 1)
        self.assertNotIn(target, method_references(section(MAIN, "## 项目研究与讲解")))
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        self.assertEqual(method_references(matrix).count(DATA.name), 1)
        for heading in (
            "## 1. 目录范围与资源身份分别核对",
            "## 2. 时间在进入权威边界前保留语义",
            "## 3. 历史恢复与实时动作使用不同消费资格",
            "## 4. 展示快照不能替代业务就绪",
            "## 5. 时间窗口不能用记录数量代替",
            "## 6. 计算入口的传递副作用",
        ):
            owners = [path for path in (ROOT / "references").glob("*.md")
                      if heading in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(owners, [DATA])
            self.assertTrue(section(DATA, heading).partition("\n")[2].strip())

    def test_data_method_delegates_existing_decisions_and_preserves_scope(self) -> None:
        body = DATA.read_text(encoding="utf-8")
        for owner in method_references(body):
            self.assertTrue((DATA.parent / owner).is_file(), owner)
        self.assertIn("普通静态内容不增加实时系统", body)
        self.assertIn("没有期间承诺的纯样本统计保持原义", body)
        self.assertIn("不能为了一个业务入口把所有展示接口改成等待全部来源", body)
        self.assertIn("周期计算先明确业务日历", body)

    def test_browser_and_server_constraints_keep_one_transaction_owner(self) -> None:
        self.require(
            DATABASE, "### 同一领域的多种存储实现",
            "服务端数据库、浏览器本地存储", "更新造成重复",
            "创建、更新、恢复和导入", "明确合法平台差异",
        )
        self.require(
            DATABASE, "### 跨存储业务操作先确定提交边界",
            "真实存储实例", "单个 request 成功不等于 transaction 已提交",
            "存储关系与事务终态", "独立读取或关闭重开",
        )

    def test_caught_business_errors_and_outer_commit_have_distinct_scopes(self) -> None:
        self.require(
            DATABASE, "## 3. 异常捕获不等于业务回滚",
            "异常发生前的修改不会因此自动撤销",
            "预期业务冲突只回滚该项的修改",
            "连接、存储、提交或检查点持久化失败仍中止",
            "已有真实外层事务", "独立连接回读",
            "失败记录和检查点共同回滚",
        )

    def test_prepared_results_require_fresh_complete_dependencies(self) -> None:
        self.require(
            DATABASE, "## 4. 锁外准备后只接受新鲜输入",
            "尚未宣告业务完成且能够恢复",
            "ORM 身份缓存、已有对象引用和本地快照不等于新鲜数据库读取",
            "被修改、被删除以及查询成员变化",
            "不得丢失依赖闭包", "逐行重读或全库刷新",
            "未变化的输入仍能提交",
        )

    def test_config_baseline_keeps_provenance_even_when_values_match(self) -> None:
        self.require(
            DATABASE, "## 5. 配置冲突同时比较值与语义来源",
            "保存版本、字段来源、显式覆盖状态及相关父配置版本",
            "各保存和确认入口携带同一基线",
            "只改变来源或覆盖关系而保持有效值相同",
            "允许合并互不冲突字段",
        )

    def test_claim_cleanup_and_orphan_recovery_preserve_current_owner(self) -> None:
        self.require(
            DURABLE, "### 任务领取跨越提交与交接",
            "不可复用的领取代次", "同键的新领取",
            "提交成功但调用者未取得任务",
            "活动所有者、共享上游工作流或结果不确定",
        )
        self.require(
            VERIFY, "## 3. 领取、排序与外部游标",
            "领取提交失败、提交成功后的交接失败和取消",
            "旧领取释放、同键新领取和旧失败清理",
            "直接调用 release helper",
        )

    def test_queue_ordering_preserves_real_conflicts_without_false_blocking(self) -> None:
        self.require(
            DURABLE, "### 排队顺序按实际冲突定义",
            "从副作用和业务顺序定义冲突域",
            "身份相同不自动表示必须等待同一队列",
            "确实要求先后的业务仍保留前方空洞",
        )
        self.require(
            VERIFY, "## 3. 领取、排序与外部游标",
            "同一对象的一项延期后台工作",
            "无冲突即时命令和确有顺序依赖的命令",
            "不能只证明两个不同对象互不阻塞",
        )

    def test_external_checkpoint_comparison_keeps_source_generation(self) -> None:
        self.require(
            DURABLE, "### 外部游标先核对比较域",
            "来源合同保证的命名空间和代次内比较",
            "与检查点一起持久化", "不能跨代直接取最大编号",
            "不能仅凭本地时间流逝猜测来源已经重置",
        )
        self.require(
            VERIFY, "## 3. 领取、排序与外部游标",
            "同代重复、乱序", "编号可低于旧值",
            "提交、重启再读取检查点", "普通同代输入仍正确推进",
        )

    def test_published_result_and_replay_precede_perishable_input_validation(self) -> None:
        self.require(
            DURABLE, "### 正式发布与同意图重试",
            "已有有效目标不得覆盖", "必要访问资格",
            "先按稳定操作身份和规范意图查询既有回执",
            "再做易失输入重校验", "同键不同意图拒绝",
            "先持久化替代关系再启动生产",
            "归属或物理状态未知时维持冲突",
            "只恢复结果交付",
        )
        self.require(
            VERIFY, "## 4. 正式发布与同意图恢复",
            "未知归属的占位目标保持冲突且不被改写",
            "原易失输入不可用", "生产者执行次数不增加",
            "当前访问资格仍校验", "结果交付能恢复且业务不重复",
        )

    def test_async_identity_covers_failure_cleanup_and_session_side_effects(self) -> None:
        self.require(
            ACTIVE, "### 异步请求的全部副作用共享当前身份",
            "成功、错误、`finally` 中的 busy、缓存、提示、草稿清理和鉴权处理",
            "不能注销已经建立的新会话",
            "当前会话的真实鉴权失败仍执行正式过期处理",
            "后台查询成功不能顺手清除另一项保存错误",
            "关闭或卸载后释放在途结果",
        )

    def test_http_contract_covers_registered_responses_and_actual_transport(self) -> None:
        self.require(
            DELIVERY, "### 公开操作的响应合同必须完整可消费",
            "实际注册入口取得操作全集",
            "状态码与媒体类型", "不能只比较总数",
            "合法空回执、无正文状态、动态字段及流式响应分别声明",
            "同一权威合同生成或受一致性核对",
            "正式 handler 和序列化器产生真实返回",
            "实际 HTTP 或对应传输边界",
            "mock 掉后端响应", "structured-data-boundary.md",
        )


if __name__ == "__main__":
    unittest.main()
