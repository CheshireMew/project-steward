from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
ARCHITECTURE_NAME = "architecture-cohesion-governance.md"
VERIFICATION_NAME = "architecture-cohesion-verification.md"
STATE_NAME = "active-state-projection-governance.md"
ARCHITECTURE = (REFERENCES / ARCHITECTURE_NAME).read_text(encoding="utf-8")
VERIFICATION = (REFERENCES / VERIFICATION_NAME).read_text(encoding="utf-8")
MAIN = (ROOT / "SKILL.md").read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


class ArchitectureReuseGovernanceTests(unittest.TestCase):
    def assert_details(self, text: str, *details: str) -> None:
        for detail in details:
            with self.subTest(detail=detail):
                self.assertIn(detail, text)

    def test_runtime_capabilities_are_reviewed_before_import_graph_projections(self) -> None:
        responsibility = section(ARCHITECTURE, "## 2. 建立职责与依赖图")
        runtime = responsibility.split("### 依赖图先核对输入与解析覆盖", 1)[0]
        self.assert_details(runtime,
            "构造注入、对象持有、闭包捕获和回调绑定",
            "比较实际使用与可到达能力",
            "组合根的合法装配单列",
            "无导入环不能证明宽对象依赖已经收窄")
        verification = section(VERIFICATION, "## 7. 真实验证")
        self.assert_details(verification,
            "正式组合根产生业务消费者",
            "注入依赖的实际能力与最终接口")

    def test_migration_uses_scoped_checks_before_and_after_the_change(self) -> None:
        plan = section(VERIFICATION, "## 6. 实施与退出").split("用户要求治理时", 1)[0]
        checks = section(VERIFICATION, "## 7. 真实验证")
        output = section(VERIFICATION, "## 8. 输出")
        methods = {p.name: p.read_text(encoding="utf-8").splitlines()
                   for p in REFERENCES.glob("*.md")}
        self.assertIn("未执行的行为保持待验证", plan)
        rows = [line.strip("|").split("|") for line in plan.splitlines() if line.startswith("| ")]
        for trigger, topic, evidence in (
            ("多处决定同一规则", "同一规则在不同入口的行为对照", "首次分歧"),
            ("同一结果先后被计算或写入", "覆盖前的实际用途", "覆盖前的用途"),
            ("多条流程交付同类结果", "共同步骤与提交范围", "实际提交与回滚范围"),
            ("同一记录合并新信息后可能触发动作", "记录变化与业务决定", "记录变化与新增动作"),
            ("多个入口共用查询", "查询范围的交集与差集", "查询命中与排除"),
            ("拆分后新增实例属性或委托成员", "装配后的成员解析", "装配后的调用目标"),
            ("移动协作者", "协作者的绑定时机", "实际接收者"),
            ("拆分界面组件或统一控件配置来源", "组件挂载与配置消费", "控件交互与实际提交"),
            ("默认值或继承值可经编辑入口保存", "原样保存前后的有效结果", "原样保存后的来源与输出"),
            ("配置或数据源切换后复用进程内状态", "隐式依赖保留资源来源", "同一进程内的派生值"),
            ("合并在途工作", "共享任务与订阅的同键交接", "同键交接和关闭结果"),
        ):
            heading = "### " + topic
            with self.subTest(topic=topic):
                targets = [target.strip() for condition, target in rows if condition.strip() == trigger]
                self.assertEqual(targets, [topic])
                self.assertEqual(checks.splitlines().count(heading), 1)
                self.assertEqual([name for name, lines in methods.items() if heading in lines],
                                 [VERIFICATION_NAME])
                self.assertIn(evidence, output)

    def test_overwritten_results_require_path_and_effect_evidence(self) -> None:
        body = section(VERIFICATION, "### 覆盖前的实际用途").split("\n### ", 1)[0]
        analysis, exit_check = body.split("获准移除后")
        self.assert_details(analysis,
            "最终消费者", "各可达分支", "覆盖前的读取者", "失败回退或独立输出",
            "首次读取前被替换", "没有必须保留的副作用或错误检查")
        self.assert_details(exit_check, "同一输入经正式入口", "输出、错误和副作用",
                            "旧计算已经退出", "不能单独证明前值无用")

    def test_shared_delivery_preserves_entry_specific_commit_and_recovery(self) -> None:
        body = section(VERIFICATION, "### 共同步骤与提交范围").split("\n### ", 1)[0]
        policy, recovery = body.split("存在部分切换风险时")
        self.assert_details(policy, "固定清单和动态枚举", "提交条件和失败语义",
                            "独立提交责任", "分别从受影响入口核对成功后的实际集合")
        self.assert_details(recovery, "已切换一项", "触发失败", "原有目标和本次新增目标",
                            "漏恢复或越界回滚", "只有纯转换时不引入事务")

    def test_settings_round_trip_distinguishes_inheritance_from_equal_values(self) -> None:
        body = section(VERIFICATION, "### 原样保存前后的有效结果").split("\n### ", 1)[0]
        save, inheritance = body.split("若承诺保留继承")
        self.assert_details(save, "显式值恰好等于当前默认值", "保存前的实际结果", "不做修改直接保存",
                            "从持久状态重开", "字段来源", "顺序及下游派生结果",
                            "与选项展示顺序不同", "原样保存被禁用时核对无写入")
        self.assert_details(inheritance, "改变上游默认值", "继承项跟随、显式项保持",
                            "没有保存路径时不做此项验证")

    def test_record_merge_checks_decisions_even_when_the_flag_is_unchanged(self) -> None:
        body = section(VERIFICATION, "### 记录变化与业务决定").split("\n### ", 1)[0]
        self.assert_details(body,
            "合并前后的事实、业务决定和已经生效的动作", "原标记保持不变",
            "从正式入口建立记录", "重放相同输入", "补充不影响决定的信息",
            "足以改变决定的新证据", "重放该证据", "新增动作及执行次数",
            "纯记录合并不引入处置流程")

    def test_query_comparison_distinguishes_overlap_from_equivalence(self) -> None:
        body = section(VERIFICATION, "### 查询范围的交集与差集").split("\n### ", 1)[0]
        self.assert_details(body,
            "单个状态", "共同命中、仅一方命中、双方都不命中", "按约定可能出现的组合",
            "漏用或误加条件", "同一批数据从各入口查询", "按记录标识核对命中与排除")

    def test_member_resolution_covers_shadowing_after_injection(self) -> None:
        body = section(VERIFICATION, "### 装配后的成员解析").split("\n### ", 1)[0]
        self.assert_details(body,
            "实例属性、本类与继承方法、委托方法和回调绑定", "查找顺序", "遮蔽",
            "不同接收者上的同名成员", "完成注入和注册后", "调用方实际使用的路径",
            "实际接收者和执行结果")

    def test_component_extraction_and_settings_adoption_have_separate_triggers(self) -> None:
        body = section(VERIFICATION, "### 组件挂载与配置消费").split("\n### ", 1)[0]
        mounting, settings = body.split("统一控件配置来源时")
        self.assert_details(mounting,
            "拆分组件时", "模板容器", "用户实际使用的父页面",
            "实际挂载、可见并可操作", "交互核对接收者和结果")
        self.assert_details(settings,
            "权威来源的默认值或边界", "未设置时的初值、已有显式值和边界约束",
            "实际提交内容", "替换响应只能证明", "仅拆组件时不额外变更配置")

    def test_rule_comparison_links_each_special_case_to_its_owner(self) -> None:
        body = section(VERIFICATION, "### 同一规则在不同入口的行为对照").split("\n### ", 1)[0]
        self.assert_details(body,
            "允许不同的策略及各自依据", "同一份输入序列和初始状态",
            "各正式入口", "独立确定的预期", "重复输入、交错完成或失败后恢复",
            "状态变化、对外结果和副作用次数", "首次分歧及其生产者",
            "各端测试读取同一份", "保留合法差异")
        for name, topic in (
            ("data-consumption-contracts.md", "各来源进度与汇总状态"),
            ("derived-artifact-governance.md", "独立源码中的共享片段与执行快照"),
        ):
            with self.subTest(name=name):
                self.assertIn(f"`{name}` 的“{topic}”", body)
                target = (REFERENCES / name).read_text(encoding="utf-8")
                self.assertIn("### " + topic, target.splitlines())

    def test_binding_time_is_checked_through_the_real_caller(self) -> None:
        body = section(VERIFICATION, "### 协作者的绑定时机").split("\n### ", 1)[0]
        self.assert_details(body,
            "构造时固定、调用时查找，还是重建后切换", "闭包、已绑定方法、转发属性和事件监听",
            "结果可区分的两个实例", "沿同一入口复查实际接收者、调用次数和结果",
            "旧监听何时解除", "固定绑定允许旧实例继续使用原依赖",
            "不为此增加产品热切换能力")

    def test_shared_cleanup_cannot_release_a_successor_with_the_same_key(self) -> None:
        body = section(VERIFICATION, "### 共享任务与订阅的同键交接").split("\n### ", 1)[0]
        owner = "cache-media-and-network-performance.md"
        topic = "请求全过程的截止与恢复"
        self.assertIn(f"`{owner}` 的“{topic}”", body)
        self.assertIn("### " + topic, (REFERENCES / owner).read_text(encoding="utf-8").splitlines())
        self.assert_details(body,
            "实际任务或订阅身份", "底层注册次数", "另一个仍能收到事件且没有重复通知",
            "最后一次退订", "暂停旧任务，启动同键新任务，再放行旧任务",
            "另一调用加入新任务", "误减等待者或取消新任务", "收尾期间关闭",
            "排空与实际释放", "串行交接", "仍由各业务所有者决定")

    def test_numeric_candidates_reach_contract_comparison_and_existing_artifact_owner(self) -> None:
        heading = "### 数值实现按目标合同对照"
        comparison = ARCHITECTURE.split("### 相近实现先比较计量与边界合同", 1)[1].split("\n### ", 1)[0]
        self.assert_details(comparison, "数值计算候选", heading.removeprefix("### "))
        verification = section(VERIFICATION, heading).split("\n### ", 1)[0]
        self.assert_details(verification,
            "目标合同与证据", "单位与缩放", "采样间隔与顺序",
            "初始化及预热长度", "缺失与非有限值", "零分母",
            "舍入及绝对或相对容差", "正式规格、正式消费者与既有兼容承诺",
            "不能任选一份实现作基准", "合法算法变体保留独立语义",
            "同一组有区分力的输入经正式入口", "最新值与序列、主路与回退",
            "仅在目标合同承诺等价时", "恒定与变化序列",
            "恰好达到预热和不足", "全部正式消费者采用目标合同")
        owner = "derived-artifact-governance.md"
        self.assertEqual(verification.count(f"`{owner}`"), 1)
        self.assertIn("版本与缓存失效", verification)
        self.assertTrue((REFERENCES / owner).is_file())
        owners = [path.name for path in REFERENCES.glob("*.md")
                  if heading in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [VERIFICATION_NAME])

    def test_implicit_dependencies_preserve_provenance_and_supported_entry_scopes(self) -> None:
        heading = "### 隐式依赖保留资源来源"
        responsibility = section(ARCHITECTURE, "## 2. 建立职责与依赖图")
        runtime = responsibility.split("### 依赖图先核对输入与解析覆盖", 1)[0]
        self.assert_details(runtime, "全局、线程局部及上下文", heading.removeprefix("### "))
        verification = section(VERIFICATION, heading).split("\n### ", 1)[0]
        self.assert_details(verification,
            "全局、线程局部、`ContextVar`", "资源来源、选择者、绑定顺序",
            "作用域与解除绑定责任", "资源复用保留唯一生命周期所有者",
            "不能靠重新创建第二个实例掩盖",
            "合法的请求或追踪上下文不强制改为构造注入",
            "实际支持的 CLI、后台任务、独立构造及正式组合入口",
            "核对协作者实例身份", "有效绑定取得预期资源",
            "缺失绑定按既定合同明确失败或使用有来源的合法默认",
            "交错或解除绑定后不串用资源", "不据此新增项目未承诺的入口")
        self.assertIn("### 资源复用保留唯一生命周期所有者", VERIFICATION)
        self.assert_details(verification, "模块初始化时读取的值", "下层缓存",
                            "同一进程内先读一次", "只改变一个实际依赖", "保留对象标识",
                            "下游派生值", "既有固定快照保持原值", "不要求增加热更新")
        owners = [path.name for path in REFERENCES.glob("*.md")
                  if heading in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [VERIFICATION_NAME])

    def test_semantic_candidates_include_partial_flows_and_preserve_distinct_versions(self) -> None:
        comparison = section(ARCHITECTURE, "## 4. 识别真正的重复").split("### 转换合并", 1)[0]
        self.assert_details(comparison,
            "按决定、状态转换和调用形态生成",
            "不限变量名或整函数",
            "请求序号、错误回退和读写状态合并",
            "业务版本、草稿修订与请求代次按各自语义独立")
        self.assert_details(section(VERIFICATION, "## 7. 真实验证"),
            "不同命名和局部实现",
            "独立业务版本保留明确排除依据")

    def test_pure_reuse_closes_transitive_activation_and_routes_async_state(self) -> None:
        comparison = section(ARCHITECTURE, "## 4. 识别真正的重复").split("### 转换合并", 1)[0]
        self.assert_details(comparison,
            "传递依赖与构造副作用",
            "不得经包装器引入工作台、认证会话或资源启动",
            "应用政策留在适配器",
            f"异步查询复用读取 `{STATE_NAME}`")
        verification = section(VERIFICATION, "## 7. 真实验证")
        self.assert_details(verification,
            "共用 helper 经过真实包装链",
            "未激活无关会话或资源",
            f"`{STATE_NAME}` 唯一维护")

    def test_shared_predicates_preserve_checks_across_mutable_intervals(self) -> None:
        comparison = section(ARCHITECTURE, "## 4. 识别真正的重复").split("### 转换合并", 1)[0]
        self.assert_details(comparison,
            "输入职责、业务责任、输出合同、消费者和停止位置相同才合并",
            "跨等待、锁释放或外部调用的相同校验",
            "时点、可变事实与所保护动作",
            "共享判断不等于合并必要检查点")
        verification = section(VERIFICATION, "## 7. 真实验证")
        checkpoint = verification.split("适用时验证校验时点：", 1)[1].split("\n\n", 1)[0]
        self.assert_details(checkpoint,
            "受控等待或外部调用改变权限、版本或归属",
            "随后检查仍能阻止失效动作",
            "事实未变时仍可执行",
            "没有可变间隔且责任相同的纯判断可合并",
            "已发生外部副作用",
            "不能因复核失败重复执行")

    def test_action_projection_shares_domain_decisions_without_granting_execution(self) -> None:
        binding = ARCHITECTURE.split("### 多入口操作共享一份绑定与请求收口", 1)[1].split("\n### ", 1)[0]
        self.assert_details(binding,
            "领域生成的只读操作投影及同语义名称",
            "投影是读取快照",
            "执行须复核当前权限、版本与归属",
            "类型或场景允许的合法空值保留明确例外")
        verification = section(VERIFICATION, "## 7. 真实验证")
        projection = verification.split("核对操作投影时，", 1)[1].split("\n\n", 1)[0]
        self.assert_details(projection,
            "列表、详情和实际存在的其它入口",
            "同一领域决定及同义动作名称",
            "展示后改变资格",
            "旧投影不得让提交绕过当前校验",
            "条件未变的合法动作仍可成功",
            "纯排版文案不要求归入领域动作名称")

    def test_optional_projection_does_not_skip_required_cross_aggregate_effects(self) -> None:
        repository = ARCHITECTURE.split("### Repository 边界按聚合所有权验收", 1)[1].split("\n### ", 1)[0]
        self.assert_details(repository,
            "外层协调跨聚合后续处理",
            "各所有者只改自身状态",
            "列明必需处理与可选投影",
            "后者关闭、缺记录或提前返回不得跳过必需处理",
            "真实失败遵循既定原子性与失败作用域")
        verification = section(VERIFICATION, "## 7. 真实验证")
        aftermath = verification.split("跨聚合后续处理按", 1)[1].split("\n\n", 1)[0]
        self.assert_details(aftermath,
            "顺序、原子边界及失败去向",
            "投影关闭、可选记录缺失、正常存在和真实写入失败",
            "前三者不能跳过其它必需效果",
            "按原合同回滚、中止或隔离",
            "不能一概捕获继续",
            "各聚合仍通过自身公开写入入口更新")

    def test_registration_rejection_is_atomic_within_its_namespace(self) -> None:
        registration = ARCHITECTURE.split("### 多入口操作共享一份绑定与请求收口", 1)[1].split("### 让异步工作流", 1)[0]
        self.assert_details(registration,
            "命名空间、存量绑定冲突与同批内部重复",
            "全部通过才提交",
            "拒绝时原表不变",
            "合法独立命名空间不合并")
        verification = section(VERIFICATION, "## 7. 真实验证")
        self.assert_details(verification,
            "已有绑定冲突与批内重复",
            "比较拒绝前后原表",
            "合法命名空间和成功注册",
            "预先构造的最终映射不算入口证据")

    def test_projection_and_unconfirmed_submission_checks_reach_unique_owners(self) -> None:
        methods = {path.name: path.read_text(encoding="utf-8") for path in REFERENCES.glob("*.md")}
        for source, anchor, owner, heading in (
            (ARCHITECTURE, "### Repository 边界按聚合所有权验收",
             "database-transaction-governance.md", "### 查询投影与局部写入命令"),
            (ARCHITECTURE, "### 多入口操作共享一份绑定与请求收口",
             "durable-operation-governance.md", "### 客户端未确认提交与服务端接受分开"),
            (VERIFICATION, "### 查询范围的交集与差集",
             "cache-media-and-network-performance.md", "### 筛选、排序、计数与截断按查询语义排列"),
            (VERIFICATION, "### 组件挂载与配置消费",
             "database-transaction-governance.md", "### 查询投影与局部写入命令"),
            (VERIFICATION, "### 共同步骤与提交范围",
             "durable-operation-governance.md", "### 完整结果集合一起发布或撤回"),
            (VERIFICATION, "### 原样保存前后的有效结果",
             "database-transaction-governance.md", "## 5. 配置冲突同时比较值与语义来源"),
            (VERIFICATION, "### 隐式依赖保留资源来源",
             "derived-artifact-governance.md", "### 活动读取缓存必须覆盖它实际返回的全部事实"),
        ):
            with self.subTest(anchor=anchor, owner=owner):
                boundary = section(source, anchor).split("\n### ", 1)[0]
                title = heading.split(". ", 1)[1] if heading.startswith("## ") else heading[4:]
                self.assertIn(f"`{owner}` 的“{title}”", boundary)
                self.assertEqual(
                    [name for name, text in methods.items() if heading in text.splitlines()],
                    [owner],
                )
                self.assertNotIn(heading, MAIN)

    def test_approved_mechanisms_have_reachable_unique_method_owners(self) -> None:
        route = MAIN.split("## 根因治理", 1)[1].split("## 外部工具兼容性", 1)[0]
        binding = next(line for line in route.splitlines() if "内聚、耦合、语义重复或上帝模块" in line)
        self.assertLess(binding.index(ARCHITECTURE_NAME), binding.index(VERIFICATION_NAME))
        self.assertIn("门槛未满足不得写入", binding)
        methods = {path.name: path.read_text(encoding="utf-8") for path in REFERENCES.glob("*.md")}
        for anchor in (
            "构造注入、对象持有、闭包捕获和回调绑定",
            "不限变量名或整函数",
            "应用政策留在适配器",
            "拒绝时原表不变",
            "共享判断不等于合并必要检查点",
            "领域生成的只读操作投影及同语义名称",
            "外层协调跨聚合后续处理",
        ):
            with self.subTest(anchor=anchor):
                self.assertEqual([name for name, text in methods.items() if anchor in text], [ARCHITECTURE_NAME])
        heading = "### 异步请求的全部副作用共享当前身份"
        self.assertEqual([name for name, text in methods.items() if heading in text.splitlines()], [STATE_NAME])

    def test_readonly_projection_checks_reach_existing_stability_and_cost_owners(self) -> None:
        heading = "### 只读投影不转移写入权"
        responsibility = section(ARCHITECTURE, "## 2. 建立职责与依赖图")
        self.assert_details(responsibility,
            "存在只读视图或需关闭的共享、临时资源时",
            f"`{VERIFICATION_NAME}`", heading.removeprefix("### "))
        verification = section(VERIFICATION, heading).split("\n### ", 1)[0]
        self.assert_details(verification,
            "实时视图或固定快照",
            "查找、迭代、getter 和序列化",
            "外层映射禁止增删不等于内部对象只读",
            "原始输入、返回对象和各类嵌套集合",
            "不能绕过唯一写入入口改变权威状态",
            "读取没有补写来源状态",
            "合法读缓存与既定访问统计单列",
            "固定快照及其既有版本保持原值",
            "实时视图可以随正式提交更新，不强制改成固定快照",
            "涉及惰性内容或重复复制大对象时")
        for owner, anchor in (
            ("structured-data-boundary.md", "身份确定后的结构化对象不能继续漂移"),
            ("cache-media-and-network-performance.md", "元数据读取与惰性内容分开计量"),
        ):
            with self.subTest(owner=owner):
                self.assertEqual(verification.count(f"`{owner}`"), 1)
                self.assertIn(anchor, (REFERENCES / owner).read_text(encoding="utf-8"))
        owners = [path.name for path in REFERENCES.glob("*.md")
                  if heading in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [VERIFICATION_NAME])

    def test_resource_review_preserves_ownership_scope_and_drain_order(self) -> None:
        heading = "### 资源复用保留唯一生命周期所有者"
        responsibility = section(ARCHITECTURE, "## 2. 建立职责与依赖图")
        self.assert_details(responsibility, "| 资源所有权 |",
            "由谁创建、复用、借用、排空和关闭", heading.removeprefix("### "))
        verification = section(VERIFICATION, heading).split("\n### ", 1)[0]
        self.assert_details(verification,
            "创建入口、实际实例、拥有者、借用者",
            "合同要求复用时再登记复用键、共享作用域",
            "从正式组合根和业务入口核对身份与创建次数",
            "每次新建的工厂各有缓存不能证明资源已经复用",
            "临时实例按自己的作用域创建和退出，不强制全局池化",
            "成功、失败、取消及构造或包装半途失败",
            "借用者不关闭共享实例",
            "在途工作排空前资源仍有效，排空后由唯一拥有者关闭",
            "重复关闭按既有幂等或拒绝合同验收",
            "没有这类资源时不新增池、租约或持久任务",
            "`root-cause-remediation.md`", "平台与生命周期")
        self.assertIn("## 6. 平台与生命周期",
            (REFERENCES / "root-cause-remediation.md").read_text(encoding="utf-8"))
        owners = [path.name for path in REFERENCES.glob("*.md")
                  if heading in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [VERIFICATION_NAME])

    def test_fault_evidence_requires_target_hits_and_runner_completion(self) -> None:
        heading = "### 测试依赖和失败作用域随成员迁移"
        verification = section(VERIFICATION, heading)
        capabilities = ARCHITECTURE.split("### 可选能力按独立支持面拆分公共合同", 1)[1].split("\n### ", 1)[0]
        self.assert_details(capabilities, f"`{VERIFICATION_NAME}`", heading.removeprefix("### "))
        self.assertNotIn("故障注入替身必须先按最终合同", ARCHITECTURE)
        self.assert_details(verification,
            "临时命名、发布步骤或清理路径变化后",
            "目标操作、阶段和命中次数或等价调用证据",
            "断言预期故障确实触发",
            "零命中、命中其它阶段或被提前异常截断",
            "不能只依赖私有临时文件后缀",
            "普通成功用例不要求故障注入计数",
            "正式 runner 的退出码、未处理异常和 teardown 后的迟到回调",
            "断言全部通过但退出非零或存在未处理异步错误时，该次验证仍失败",
            "与预定注入操作、阶段和恢复断言相符", "其它任务的异常单独归因",
            "保留断言结果和清理结果", "归属不明时不宣告通过",
            "`root-cause-remediation.md`", "平台与生命周期",
            "不能忽略错误或修改无关产品行为")


if __name__ == "__main__":
    unittest.main()
