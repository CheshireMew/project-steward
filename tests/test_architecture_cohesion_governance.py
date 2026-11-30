from __future__ import annotations

import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES_ROOT = SKILL_ROOT / "references"
SKILL_TEXT = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
ARCHITECTURE_TEXT = (REFERENCES_ROOT / "architecture-cohesion-governance.md").read_text(
    encoding="utf-8"
)
VERIFICATION_TEXT = (REFERENCES_ROOT / "architecture-cohesion-verification.md").read_text(
    encoding="utf-8"
)


class ArchitectureCohesionGovernanceTests(unittest.TestCase):

    def test_operation_entries_preserve_eligibility_identity_and_order(self) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 多入口操作共享一份绑定与请求收口", 1
        )[1].split("### 让异步工作流按业务阶段闭环", 1)[0]
        for fragment in (
            "结构合法与动作资格",
            "动作资格由领域提交边界统一判断",
            "API、CLI、调度、导入和旧入口按实际存在情况逐项核对",
            "类型或场景允许的合法空值保留明确例外",
            "编码与解码次数",
            "比较器、大小写或区域规则、空值和同值次序",
            "URL 路径段按合同编码一次",
            "接口确有不同语义时明确声明差异",
            "验收绕过界面",
            "含百分号或路径分隔符的身份经过真实路由往返",
            "相同对象集合分别经过数据库与内存消费者",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)
        self.assertNotIn("结构合法与动作资格", VERIFICATION_TEXT)

    def test_read_only_verbs_are_a_hard_project_write_boundary(self) -> None:
        self.assertIn("按照主路由已经选定的模式执行", ARCHITECTURE_TEXT)
        self.assertIn("本方法不重新解释用户措辞", ARCHITECTURE_TEXT)
        self.assertNotIn("用户只说检查、审计、诊断", ARCHITECTURE_TEXT)

    def test_architecture_screening_aggregates_logical_owners(self) -> None:
        for fragment in (
            "逻辑所有者",
            "`partial class`",
            "头文件与实现文件",
            "聚合后的逻辑所有者",
            "声明与定义",
            "自动化文本扫描只生成候选",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)
        self.assertIn("按逻辑所有者重新聚合指标", VERIFICATION_TEXT)

    def test_architecture_methods_and_verification_have_reachable_owners(self) -> None:
        for heading in (
            "## 1. 先明确被检查的用户结果",
            "## 2. 建立职责与依赖图",
            "## 3. 判断上帝模块",
            "## 4. 识别真正的重复",
            "## 5. 设计最终边界",
        ):
            with self.subTest(heading=heading):
                self.assertIn(heading, ARCHITECTURE_TEXT)
                self.assertNotIn(heading, VERIFICATION_TEXT)
        for heading in ("## 6. 实施与退出", "## 7. 真实验证", "## 8. 输出"):
            with self.subTest(heading=heading):
                self.assertIn(heading, VERIFICATION_TEXT)
                self.assertNotIn(heading, ARCHITECTURE_TEXT)
        self.assertIn(
            "实施退出、验证和报告继续读取 "
            "`references/architecture-cohesion-verification.md`",
            ARCHITECTURE_TEXT,
        )
        introduction = VERIFICATION_TEXT.split("## 6. 实施与退出", 1)[0]
        self.assertIn("references/architecture-cohesion-governance.md", introduction)
        self.assertIn("不单独取得写入权限", introduction)

    def test_dependency_graph_inputs_reconcile_inventory_and_resolution(self) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 依赖图先核对输入与解析覆盖", 1
        )[1].split("### 文件图与聚合图分别验收", 1)[0]
        for fragment in (
            "在本次范围内",
            "实际源码清单、构建与注册入口、包导出和源码复制生产者",
            "常规源码目录之外的入口、元数据和适配文件",
            "未解析的内部导入、遗漏节点和精确排除理由",
            "不能因内部目标没有找到就静默跳过",
            "受影响投影保持未知",
            "仅类型或声明、静态执行、延迟动态和注册绑定",
            "类型环不能冒充执行初始化环",
            "无法解析的动态或字符串绑定保留覆盖缺口",
            "内部目标未解析的违规样本",
            "合法外部依赖或仅类型依赖的近似样本",
            "实际输入选择与解析路径",
            "不能只单测已手写好的图",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_similar_implementations_compare_measurement_and_limit_semantics(
        self,
    ) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 相近实现先比较计量与边界合同", 1
        )[1].split("### 过度设计候选必须用等价合同证明", 1)[0]
        ordered = (
            "输入表示与编码",
            "字符、代码单元、编码字节、条目、页数或时间",
            "阈值与边界是否包含等号",
            "读取或分配前、流式累计时，还是完整物化后",
            "结果与失败作用域",
            "失败或取消后的流、锁及其它资源释放",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in (
            "同族实现包含容量、数量或时间限制时",
            "ASCII 样例结果一致，不能证明合同等价",
            "字符数与 UTF-8 字节数尤其不能互换",
            "多字节输入、恰好达到阈值和刚超过阈值的最小样本",
            "从各正式入口",
            "共同政策漂移还是有证据的合法变体",
            "不能为了合并抹平真实差异",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_transform_merges_preserve_input_semantics(self) -> None:
        section = ARCHITECTURE_TEXT.split("## 4. 识别真正的重复", 1)[1]
        section = section.split("### 转换合并先明确输入语义", 1)[1].split("\n### ", 1)[0]
        for fragment in (
            "输入来源、语义模式、表示阶段、输出语法位置和最终消费者",
            "模式由输入所有者明确给出",
            "不重复同一边界的编码",
            "实际渲染、解析或存储消费者",
            "不同模式的合法差异仍被保留",
            "不能证明其它位置的等价性",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_public_modules_close_resolution_and_activation(self) -> None:
        section = ARCHITECTURE_TEXT.split("## 5. 设计最终边界", 1)[1]
        section = section.split("### 公开模块入口贯通解析与加载", 1)[1].split("\n### ", 1)[0]
        for fragment in (
            "权威导出清单 → 类型检查、构建、测试与运行时的实际解析目标",
            "同一导出清单派生",
            "对应导出条件",
            "不要求是同一物理文件",
            "不得因重导出意外激活",
            "不能代替运行时加载证据",
            "ci-execution-governance.md",
            "未获构建或运行授权时只报告对应证据缺口",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_copied_source_consumers_route_to_existing_delivery_verification(
        self,
    ) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 共享源码迁移覆盖交付消费者", 1
        )[1]
        for fragment in (
            "复制、导出或安装为模板、扩展、可编辑工程等源码形态时",
            "正式复制或安装生产者、目标根、目标入口及相对依赖",
            "纳入迁移消费者清单",
            "references/change-prevention-verification.md",
            "实际运行入口与产物",
            "从目标目录验证解析",
            "不能依赖开发仓库中恰好存在的文件",
            "不存在这类源码交付消费者时不增加该检查",
            "生成、打包或安装尚未授权时，只核对获准层级",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)
        delivery = (REFERENCES_ROOT / "change-prevention-verification.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("| 实际运行入口与产物 |", delivery)
        self.assertIn("源码、普通构建和用户实际运行的产物是不同证据层", delivery)

    def test_file_and_aggregate_dependency_graphs_close_independently(self) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 文件图与聚合图分别验收", 1
        )[1].split("## 3. 判断上帝模块", 1)[0]
        ordered = (
            "文件图和聚合图两种投影",
            "目录层、包、组件或逻辑所有者",
            "允许的单向依赖",
            "分别检查非法边、环和强连通分量",
            "文件图无环不能替目录或包无环",
            "从正式运行入口核对活动源码可达性",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

    def test_hardcode_candidates_require_shared_fact_evidence(self) -> None:
        section = ARCHITECTURE_TEXT.split("硬编码扫描只生成候选", 1)[1]
        for fragment in (
            "共享业务事实",
            "一个可执行真源",
            "局部呈现、测量结果、动画曲线或媒体调优",
            "相同字面量",
            "不能单独证明应合并",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_architecture_guard_claims_require_violation_and_legal_fixtures(
        self,
    ) -> None:
        output = VERIFICATION_TEXT.split("## 8. 输出", 1)[1]
        for fragment in (
            "真实违规夹具",
            "合法近似夹具",
            "实际目标输入结果",
            "只报告现状扫描",
            "不宣称已经防回归",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, output)

    def test_architecture_metrics_preserve_audit_baseline_lineage(self) -> None:
        ordered = (
            "审计来源：当前工作树 / 指定提交 / 指定产物",
            "内容身份：取得时刻、版本或哈希",
            "聚合定义：单文件 / 类型 / 逻辑所有者",
            "既有未提交变化：",
        )
        positions = [ARCHITECTURE_TEXT.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "基线是审计当时磁盘上的实际内容",
            "不能用 Git HEAD 替代",
            "旧基线失效",
            "追溯到同一审计基线和同一聚合定义",
            "审计快照到当前状态",
            "本任务实际改动",
            "相对 Git 的差异",
            "不把它算成本任务减少的职责、代码或依赖",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)

    def test_migration_route_requires_evidence_before_writes(self) -> None:
        remediation = SKILL_TEXT.split("## 根因治理", 1)[1].split(
            "## 外部工具兼容性", 1
        )[0]
        gate = next(
            line
            for line in remediation.splitlines()
            if "references/architecture-cohesion-governance.md" in line
        )
        ordered = (
            "references/architecture-cohesion-governance.md",
            "references/architecture-cohesion-verification.md",
            "公共接口、组合根或控制器拆分前完成",
            "成员与协作者迁移账本",
            "全部消费者清单",
            "异步初始化、重置或调度变化先落实",
            "references/change-prevention-delivery-boundaries.md",
            "时间过程合同",
            "门槛未满足不得写入",
        )
        positions = [gate.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        migration = ARCHITECTURE_TEXT.split(
            "### 宽公共表面和组合根迁移保留合同身份", 1
        )[1].split("### 可选能力按独立支持面拆分公共合同", 1)[0]
        self.assertIn("生产代码、跨语言绑定、测试、脚本和验证器中的正式消费者", migration)
        delivery = (
            REFERENCES_ROOT / "change-prevention-delivery-boundaries.md"
        ).read_text(encoding="utf-8")
        temporal = delivery.split("再建立时间过程合同，而不是只写最终状态", 1)[1].split(
            "### 活动状态与消费者", 1
        )[0]
        self.assertIn("必须依次出现的可观察里程碑", temporal)
        self.assertIn("证明每个时刻而非只证明终点的验收证据", temporal)

    def test_facade_and_composition_root_migrations_preserve_contract_identity(
        self,
    ) -> None:
        for fragment in (
            "成员与协作者迁移账本",
            "旧方法、属性、信号、事件、回调、导出或构造参数",
            "必须保持同一实例的协作者及其身份约束",
            "消费者继续导入同一个根类型，却仍调用旧成员",
            "只搜索旧类型名、文件名或导入不能发现这类残留",
            "对象身份不变量",
            "不能根据其它调用点常见的局部变量名补造依赖",
            "来源缺失或身份关系不清楚的调用点必须单独迁移",
            "每种不同的调用点形态实际构造或运行",
            "动态绑定、通配导入、反射或跨语言绑定会削弱静态分析",
            "成员残留与身份检查用于证明接口迁移完成",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)

    def test_state_authority_migrations_close_old_layer_write_ownership(
        self,
    ) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 宽公共表面和组合根迁移保留合同身份",
            1,
        )[1].split("### 可选能力按独立支持面拆分公共合同", 1)[0]
        ordered = (
            "可变事实或业务草稿及其稳定身份",
            "旧层的全部写入、默认值重算、定时保存、恢复和生命周期回调",
            "最终权威所有者及其提交、持久化和活动运行时消费者",
            "旧层获准保留的瞬态展示状态、类型化意图和只读投影",
            "同一活动实例的装配身份",
            "旧写入退出、真实入口提交和关闭重开证据",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "新建模型、helper 或 bridge 只证明新边界能够被表达",
            "事实仍有两个所有者",
            "展示层只提交类型化意图并读取投影",
            "瞬态展示状态可以留在界面",
            "按写入、保存、恢复和生命周期调用形态扫描旧层",
            "同一个正式模型实例经过提交、活动运行时消费、关闭和重开",
            "只构造新模型、检查属性存在或让测试直接调用 setter",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_protocol_surfaces_have_liveness_and_one_semantic_contract(
        self,
    ) -> None:
        ordered = (
            "事件或字段，包括线名称、类型和版本",
            "唯一语义所有者",
            "稳定操作身份与代次",
            "正式生产者",
            "传输或存储边界",
            "生产消费者及其用户可观察结果",
            "权威事实 / 必要投影 / 有明确消费者与保留期的诊断信息 / 死表面",
            "保留、统一或退出决定",
            "真实链验证和旧标识残留证据",
        )
        positions = [ARCHITECTURE_TEXT.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "不能单独证明一个运行时事件或字段有存活价值",
            "必要投影只能从权威事实生成",
            "同一个字段名称、类型、操作身份和版本含义",
            "两个字段互为别名",
            "新旧消费者各读一种名称",
            "退出旧字段、旧事件、旧别名、旧默认值和旧恢复分支",
            "不能由消费者测试手写 payload",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)

    def test_public_surface_liveness_is_not_inferred_from_repository_references(
        self,
    ) -> None:
        for fragment in (
            "仓内调用点为零只能作为有界内部符号的退出证据",
            "HTTP、WebSocket、IPC、CLI、插件入口、框架注册、公共导出",
            "机器可读发现或 schema",
            "版本与发布承诺",
            "已知外部消费者",
            "只能标为未知或受阻",
            "不能因仓内搜索无命中就删除、改名或宣告原功能已经迁移",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)

    def test_unified_contracts_reject_ignored_applicable_qualifiers(self) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 统一合同按语义单元闭合采用关系",
            1,
        )[1].split("## 5. 设计最终边界", 1)[0]
        ordered = (
            "语义单元、字段、限定条件或状态身份",
            "唯一所有者与正式生产者",
            "适用消费者",
            "实际消费方式：查询、判断、校验、传递或投影",
            "明确不适用及理由",
            "旧解释、默认值和回退退出",
            "代表性验证",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "只导入、构造合同或读取部分字段不能证明迁移完成",
            "每个适用字段都必须真正参与对应消费者",
            "忽略适用限定条件仍是半迁移",
            "明确记为 N/A",
            "不为了形式完整制造虚假消费",
            "真实违规夹具证明忽略适用限定条件会失败",
            "合法近似夹具证明明确 N/A 不会误报",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_equal_wire_literals_do_not_merge_domain_identities(self) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 统一合同按语义单元闭合采用关系",
            1,
        )[1].split("## 5. 设计最终边界", 1)[0]
        for fragment in (
            "相同序列化值不等于同一领域身份",
            "仍保留独立类型、枚举或命名常量",
            "不能交叉使用",
            "不同身份只共享底层序列化机制",
            "真实违规夹具证明跨领域常量会失败",
            "合法近似夹具证明相同字面量的独立身份不会误报",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_architecture_residue_scans_close_semantic_invariants(self) -> None:
        for fragment in (
            "同一问题类型、关键词、目录位置或代码形态",
            "最早错误事实、最终所有者",
            "受影响的生产者到消费者链",
            "只记录为独立问题并停在原授权边界",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)
        implementation = VERIFICATION_TEXT.split("## 6. 实施与退出", 1)[1].split(
            "## 7. 真实验证", 1
        )[0]
        for fragment in (
            "语义闭合条件",
            "禁止存在的所有权或依赖方向",
            "允许存在的最终边界",
            "自然语言误报或范围外独立问题",
            "零匹配只有在扫描器成功覆盖预期输入",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, implementation)

    def test_architecture_guards_separate_rules_from_target_inputs(self) -> None:
        implementation = VERIFICATION_TEXT.split("## 6. 实施与退出", 1)[1].split(
            "## 7. 真实验证", 1
        )[0]
        for fragment in (
            "规则定义控制面与被检查的活动对象分开",
            "活动源码、脚本、验证器和公共合同等目标根",
            "规则定义中的哨兵文本不能被当成活动调用",
            "不能为了消除自命中而排除整个测试目录或脚本目录",
            "区分声明文本与活动语义的结构化扫描",
            "用另一个表面不同的代表性目标注入同类残留",
            "准确语义单元和语言作用域",
            "模块顶层绑定、类型成员、函数局部变量、导入、调用或字符串绑定",
            "一个真实违规夹具和一个文本相近但语义合法的夹具成对验证",
            "不会漏报",
            "不会误报",
            "与实际目标根使用同一解析和选择路径",
            "对应边界保持未知",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, implementation)

    def test_adapter_families_separate_shared_policy_from_source_variants(
        self,
    ) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 适配器族先拆开共同政策与合法变体",
            1,
        )[1].split("### 测试专用影子实现不算生产覆盖", 1)[0]
        ordered = (
            "重复实现族与正式入口",
            "共同业务政策及顺序",
            "只有适配器知道的来源事实",
            "会改变生命周期或失败语义的真实例外",
            "最终族级所有者、窄适配器接口和正式消费者",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "不在“全部合并”和“全部复制”之间二选一",
            "由一个族级流程、策略或组合所有者维护",
            "适配器接口只返回来源事实或执行平台专用动作",
            "标准适配器不得通过覆写重新复制",
            "输入职责、生命周期或失败语义不同",
            "不要为了复用建立只有一层转发的基类",
            "分别运行一个标准适配器和每类真实例外",
            "新增来源无需复制共同流程",
            "架构门禁阻止标准适配器重新覆写不变量",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_private_test_dependencies_move_to_valid_consumption_boundaries(
        self,
    ) -> None:
        section = VERIFICATION_TEXT.split(
            "### 测试依赖和失败作用域随成员迁移",
            1,
        )[1].split("同时冻结代码移动前的失败作用域", 1)[0]
        ordered = (
            "私有方法、模块常量、monkeypatch、fixture 和内部状态",
            "公共行为、最终所有者的领域规则、结构不变量，还是过期耦合",
            "公共行为改从正式入口到达",
            "最终所有者的窄接口",
            "结构测试点名准确不变量",
            "不能为旧测试恢复私有兼容层",
            "不能只改 monkeypatch 路径使其变绿",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

    def test_decomposition_preserves_failure_isolation_and_target_behavior(
        self,
    ) -> None:
        section = VERIFICATION_TEXT.split(
            "同时冻结代码移动前的失败作用域",
            1,
        )[1].split("不得按行数平均切文件", 1)[0]
        for fragment in (
            "在哪里捕获异常、记录错误、重试、继续或中止",
            "事务与清理覆盖什么",
            "逐项失败没有升级成整批失败",
            "必须中止的错误没有被吞掉",
            "后续合法项仍按原合同处理",
            "生产者、合同、边界或消费者的断言和夹具",
            "稳定发现身份和已冻结的目标行为基线",
            "无关断言、并发改动或目标仍未知的失败",
            "不能用脏工作树当前文字",
            "反向改写目标行为",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_async_workflows_close_by_stage_without_central_redispatch(
        self,
    ) -> None:
        ordered = (
            "阶段所有者校验输入并生成类型化命令",
            "任务边界持久化命令并交给对应执行器",
            "执行器只负责外部、平台或计算操作并产生类型化结果",
            "同一阶段所有者消费正式结果并提交领域状态",
            "展示投影从已提交状态生成可观察结果",
            "当前界面消费该投影",
        )
        positions = [ARCHITECTURE_TEXT.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "新增一个阶段需要同时修改启动任务的中央分支",
            "只包含一个简单异步调用",
            "组合根只装配阶段所有者、执行器、存储和投影",
            "通用分派器只按稳定类型找到所有者",
            "计算字段、展示字段和调度元数据不能混入",
            "新增一个阶段不应再修改多个中央业务分支",
            "架构守卫应阻止中央协调器重新出现阶段逻辑",
            "直接构造结果或让界面读取手写状态",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)

    def test_prior_audit_findings_close_architecture_contract(self) -> None:
        for fragment in (
            "稳定发现身份",
            "迁移顺序由唯一真源和依赖图决定",
            "不能为了让后续阶段暂时运行而留下内部兼容层",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)
        for fragment in (
            "最终所有者被活动消费者使用",
            "完整回归和真实用户链证明行为保持，不能替代结构收口",
            "原始发现逐项对应",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, VERIFICATION_TEXT)

    def test_repository_ownership_is_not_inferred_from_sql_location(self) -> None:
        ordered = (
            "repository 与公共接口",
            "拥有的聚合、稳定身份和写入不变量",
            "直接读写的表、集合、文件或索引",
            "明确拥有的只读投影及其一致性语义",
            "事务、重启恢复、批处理和释放生命周期",
            "允许和禁止的跨聚合依赖",
        )
        positions = [ARCHITECTURE_TEXT.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "只证明物理位置改变，不证明领域已经解耦",
            "隐藏查询另一个聚合并据此决定其领域规则",
            "不能把自身 `.repository`",
            "窄公共接口、注入的 resolver、明确命名的查询服务或应用服务",
            "不能为了消除依赖而丢掉合法语义",
            "显式只读投影可以组合多个聚合或表",
            "不成为任何聚合的第二业务真源",
            "不能按“一张表一个 repository”机械判断",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)

    def test_test_only_shadow_implementation_is_not_production_coverage(
        self,
    ) -> None:
        for fragment in (
            "测试专用影子实现不算生产覆盖",
            "生产入口实际到达的实现",
            "测试入口实际到达的实现",
            "只被测试、样例或验证器引用的实现",
            "测试数据构造器",
            "生产入口与测试共同消费正式唯一所有者",
            "从生产公共入口或其真实上游到达该所有者",
            "退出影子 helper",
            "残留检查同时比较生产引用集合和测试引用集合",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, ARCHITECTURE_TEXT)

    def test_first_party_operation_entries_share_binding_and_request_finalizer(
        self,
    ) -> None:
        ordered = (
            "稳定操作身份",
            "同步或长任务属性",
            "阶段或 handler 所有者",
            "请求 schema 与默认值",
            "必要的请求身份和关联信息",
            "幂等或恢复语义",
            "全部第一方入口",
        )
        section = ARCHITECTURE_TEXT.split(
            "### 多入口操作共享一份绑定与请求收口",
            1,
        )[1]
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "绑定只有一个可执行真源",
            "启动时集合相等检查",
            "同一个请求收口边界",
            "补齐和校验通用 envelope",
            "入口专用 preparer 只负责把用户输入转换为操作参数",
            "缺项、孤儿项和重复绑定立即失败",
            "至少从一个第一方简写或界面动作发起代表性操作",
            "只调用通用 execute",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_optional_capability_contracts_follow_independent_support(self) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 可选能力按独立支持面拆分公共合同",
            1,
        )[1].split("### 多入口操作共享一份绑定与请求收口", 1)[0]
        ordered = (
            "核心必需合同",
            "独立可选能力",
            "支持与不可用证据",
            "生命周期和失败语义",
            "迁移状态与旧回退退出条件",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "全部正式实现都必须履行",
            "被独立支持、独立配置、独立失效",
            "分别建立窄接口或能力端口",
            "这种组合不能反向成为每个实现都必须满足的宽前提",
            "成员缺失时返回乐观默认",
            "生产实现、平台适配器、组合根、测试替身和 fixture",
            "修正替身或共享夹具",
            "只注入对应窄端口并保留“部分能力”身份",
            "不能为了让旧替身继续通过而恢复产品动态回退",
            "一个完整能力实现",
            "一个只支持部分可选能力的实现",
            "一个不支持该可选能力的实现",
            "核心路径不因可选能力缺失而被误判失效",
            "不能只因类型声明存在就标为已迁移",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_fault_injection_substitutes_reach_the_intended_failure_stage(
        self,
    ) -> None:
        section = ARCHITECTURE_TEXT.split(
            "### 可选能力按独立支持面拆分公共合同",
            1,
        )[1].split("验收至少包含一个完整能力实现", 1)[0]
        for fragment in (
            "故障注入替身必须先按最终合同完成参数、协作者和对象身份绑定",
            "已经到达原定故障注入阶段",
            "旧签名、缺失参数、错误构造或替身初始化",
            "只能判为验证器迁移失败",
            "不能作为事务、回滚、恢复或失败语义的证据",
            "拒绝真实无效输入，仍是产品合同失败",
            "让目标边界按预定故障类别失败",
            "由正式恢复消费者核对原状态、稳定身份和后置条件",
            "不能把“测试重新变绿”替代这条失败链",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_new_architecture_contracts_have_one_reference_owner(self) -> None:
        reference_texts = {
            path.name: path.read_text(encoding="utf-8")
            for path in REFERENCES_ROOT.glob("*.md")
        }
        for heading in (
            "### 依赖图先核对输入与解析覆盖",
            "### 转换合并先明确输入语义",
            "### 公开模块入口贯通解析与加载",
            "### 相近实现先比较计量与边界合同",
            "### 共享源码迁移覆盖交付消费者",
            "### 适配器族先拆开共同政策与合法变体",
            "### 测试专用影子实现不算生产覆盖",
            "### Repository 边界按聚合所有权验收",
            "### 统一合同按语义单元闭合采用关系",
            "### 宽公共表面和组合根迁移保留合同身份",
            "### 可选能力按独立支持面拆分公共合同",
            "### 多入口操作共享一份绑定与请求收口",
        ):
            owners = [name for name, text in reference_texts.items() if heading in text]
            with self.subTest(heading=heading):
                self.assertEqual(
                    owners,
                    ["architecture-cohesion-governance.md"],
                )
        heading = "### 测试依赖和失败作用域随成员迁移"
        owners = [name for name, text in reference_texts.items() if heading in text]
        self.assertEqual(owners, ["architecture-cohesion-verification.md"])


if __name__ == "__main__":
    unittest.main()
