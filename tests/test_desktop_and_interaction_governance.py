from __future__ import annotations

from governance_text_fixtures import *


class DesktopAndInteractionGovernanceTests(unittest.TestCase):


    def test_committed_state_reaches_the_current_live_projection(self) -> None:
        ordered = ('唯一提交边界、聚合身份与提交版本', '提交成功后发布的语义事件', '打开中的编辑器、缓存聚合与派生视图怎样共享、协调、失效或重载', '界面绑定实际订阅的框架可观察属性、模型信号或事件', '无需关闭、重开或手工刷新即可观察的最终结果')
        positions = [PREVENTION_TEXT.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in ('普通方法，只证明重新调用时返回正确', '空集合到首项、首项到更多项以及移除末项', '没有活动缓存、动态投影或多个变更入口的普通单入口状态修改不增加这份合同', '保持同一编辑器或界面打开', '立即完成一次依赖新状态的后续编辑', '快照必须携带读取时的聚合身份、基线版本或等价顺序边界', '较晚返回的旧快照只能更新它负责的基线分区', '无损缓存增量并在快照提交后重放', '用受控屏障暂停正式快照生产者', '最终同时包含基线内容和实时增量', '覆盖其完整责任范围的快照', '只改变已列字段的补丁', '字段省略表示保持当前值', '显式清空必须使用合同内可区分的值或操作', '消费者不得把补丁当快照', '旧 generation、倒退版本或责任范围不匹配', '先发布包含多个字段的完整快照', '只更新一个高频指标的补丁', '证明其它字段仍然保留', '交错一个旧 generation 或倒退版本的补丁'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PREVENTION_TEXT)
        root_cause_route = MAIN_TEXT.split('## 根因治理', 1)[1].split('## 外部工具兼容性', 1)[0]
        self.assertIn('局部状态、心跳或遥测更新', root_cause_route)
        self.assertIn('完整快照与局部补丁', root_cause_route)
        for fragment in ('权威状态正确但活动界面仍旧', '提交版本正确而没有事件', '事件正确但活动缓存仍是旧版本', '普通查询方法此刻能返回新值', '全局刷新、关闭重开、切换页面、固定延时', '**活动投影**'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, REMEDIATION_TEXT)


    def test_verification_coverage_is_bound_to_real_build_targets(self) -> None:
        for fragment in (
            "建立目标覆盖矩阵",
            "被目标条件排除的导入、类型、资源、权限和生命周期代码",
            "任何一项通过都不能替代另一项",
            "不能与修改前的其它层拼成一次完整通过",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PREVENTION_TEXT)

        self.assertIn("目标专属代码", PROJECT_AUDIT_TEXT)
        for fragment in (
            "多个原生约束",
            "有序或原子状态转换",
            "每个会被平台观察到的中间状态都必须合法",
            "真实 Windows 窗口与目标 DPI",
            "平台警告视为失败",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)

    def test_public_audit_uses_live_remote_and_external_capability_evidence(
        self,
    ) -> None:
        for fragment in (
            "分开本地与实时远端事实",
            "本地缓存的远端跟踪引用",
            "实时远端默认分支与 HEAD",
            "不能把“没有读到”写成“远端不存在”",
            "验证外部默认能力的现实可用性",
            "项目自己的有界连接测试",
            "不能从一次 `401`、`402`、超时或官方资料冲突扩大成服务永久关闭",
            "未获运行授权时只报告合同证据",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PROJECT_AUDIT_TEXT)


    def test_new_file_writers_activate_construction_sites_and_residue_checks(
        self,
    ) -> None:
        for fragment in (
            "新增写入能力先建立副作用激活图",
            "原本只负责构造对象的调用点也可能成为新的生产者",
            "正式入口、CLI、后台任务、桌面窗口、smoke、测试 fixture 和共享 helper",
            "不得静默创建工作区",
            "实际测试必须消费副作用激活图",
            "不能为了得到干净结果直接删除来源不明的文件",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PREVENTION_TEXT)


    def test_deferred_desktop_ui_work_survives_only_its_owned_lifecycle(
        self,
    ) -> None:
        for fragment in (
            "延迟界面工作与对象生命周期",
            "`callLater`、排队信号",
            "生命周期足以覆盖实际执行期",
            "只服务当前页面或面板的工作随该对象销毁并停止",
            "继续排空事件循环",
            "即使没有改变退出码",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)


    def test_desktop_blocking_work_preserves_event_loop_and_result_identity(
        self,
    ) -> None:
        for fragment in (
            "界面线程与后台工作",
            "文件遍历、复制与大文件读写、网络和 provider 调用",
            "只有用代表性数据测得明确上界",
            "不能用开发机上“通常很快”",
            "操作身份、generation、输入内容身份、目标对象",
            "取消发生在任务开始前时不能创建工作目录",
            "不能触碰其它任务或用户已有文件",
            "框架规定只能由界面线程创建、转换或释放",
            "不 mock 掉正在验证的慢生产者",
            "在后台任务终态之前已经被事件循环处理",
            "正常完成、被新 generation 替代、取消以及关闭目标",
            "只断言工作线程已创建、处理器很快返回",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)

        for fragment in (
            "外部 CLI 是否允许配置完整命令字符串或原始 argv",
            "界面事件处理器是否同步执行随输入增长的文件、网络、provider、媒体、进程或序列化工作",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PROJECT_AUDIT_TEXT)


    def test_desktop_runtime_smoke_enumerates_lazy_surfaces_and_uses_fresh_process(
        self,
    ) -> None:
        for fragment in (
            "运行时表面清单与新鲜进程",
            "主窗口、其它主要窗口、首次访问才创建的页面或面板",
            "逐项首次打开、关闭或离开、再次进入",
            "`ReferenceError`、未定义组件、属性、信号、主题或翻译",
            "即使进程最终退出码为零",
            "`QApplication` 或等价应用单例、单实例锁、事件循环",
            "经过同一个生产 `main` 入口",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)


    def test_desktop_visual_materials_are_adopted_only_when_runtime_fit_is_proven(
        self,
    ) -> None:
        for fragment in (
            "先把结构、信息层级和互动机制与视觉表面分开",
            "不是“更现代”的默认皮肤",
            "实际任务密度、背景变化、目标 Windows 合成能力、QML 渲染路径",
            "高密度编辑器、长时间阅读区、参数面板",
            "稳定不透明表面",
            "目标硬件的真实 Windows 合成与 QML 渲染链",
            "稳定不透明回退",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)


    def test_desktop_validation_separates_offscreen_and_native_windows_evidence(
        self,
    ) -> None:
        for fragment in (
            "离屏或 headless 环境用于验证组件能够创建",
            "窗口管理器、系统标题栏、最大化与最小化",
            "DPI 与多显示器迁移、系统背景材质或 Windows 合成器行为",
            "真实 Windows 桌面会话和实际窗口",
            "稳定身份、创建点、框架配置与默认值",
            "Playwright `page.screenshot()` 和 `webContents.capturePage()`",
            "统一标为 `content-only`",
            "不能证明 `integrated` 或 `native-explicit`",
            "真实 Windows 整窗证据",
            "准确原生窗口身份",
            "应用标题栏与全部窗口按钮完整",
            "hard-to-reproduce-diagnostics.md",
            "正式复位或使用新鲜上下文",
            "外框与内容区差值只证明存在非客户区",
            "不自动等于系统标题栏",
            "不可见调整边缘",
            "按各边内缩和窗口状态解释",
            "不能要求差值恒为零",
            "像素阈值固化成通用合同",
            "未解释的顶部带状区域",
            "不修改产品来迁就测试驱动",
            "两层分别建立证据",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)

        shell_evidence = DESKTOP_TEXT.split(
            "## 2. 窗口呈现状态与系统保留区",
            1,
        )[1].split("### 半透明、模糊与系统背景材质", 1)[0]
        self.assertNotRegex(shell_evidence, r"\b(?:14|16)\s*(?:px|像素)")
        self.assertIn("正式复位或换用新鲜上下文", HARD_DIAGNOSTIC_TEXT)


    def test_native_runtime_supply_and_process_isolation_are_governed(
        self,
    ) -> None:
        for fragment in (
            "原生依赖供应、ABI 与进程隔离",
            "源码存在不能证明目标平台存在可用的构建 SDK 和运行时二进制",
            "插件目录只包含插件",
            "进程级环境变量、DLL 搜索路径、插件搜索路径、全局工厂和注册表",
            "加载 → 打开 → 主界面消费真实数据",
            "后续导出或其它原生消费者继续完成用户结果",
            "重复创建和销毁",
            "用户明确要求不打包",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)

    def test_autonomous_closure_and_terminal_lifecycle_are_active(self) -> None:
        for fragment in ('内部轮次不是新的授权边界', '同一用户结果、同一受影响链和已冻结权限', '不能修改产品来迁就测试驱动或夹具', '新鲜运行证据'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, LEARNING_TEXT + PREVENTION_TEXT + REMEDIATION_TEXT)
        for fragment in ('终止原因、结果状态和传输收尾', '事件消费完成', '有界时间内以退出码 0 正常退出', '标准输出和标准错误的编码'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, DESKTOP_TEXT)
        self.assertIn('发起者、终止原因、结果状态、传输收尾', LOG_TEXT)
        self.assertNotIn('执行节奏与停止判断', AGENT_TEXT)
        self.assertNotIn('持久意图', AGENT_TEXT)


    def test_restricted_execution_alternatives_have_a_complete_lifecycle(
        self,
    ) -> None:
        for fragment in (
            "### 受限执行路径与临时产物",
            "最小只读探测或无副作用预演",
            "准确目标根与临时根",
            "预期体积",
            "正式消费者",
            "清理授权",
            "等价写入",
            "写回前重新读取目标",
            "清理结果",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PREVENTION_TEXT)


    def test_layered_scroll_experience_selects_architecture_before_tuning(self) -> None:
        for fragment in ('多个跨页面症状', '方向性输入所有权', '旧控制器退出条件'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PREVENTION_TEXT)






    def test_existing_objects_use_explicit_relation_changes_and_accepted_variances(self) -> None:
        for fragment in ('已有对象使用一份关系变更合同', '目标所有者、相邻锚点与顺序', '“新增”只创建点名对象', '其余已经确认的关系继续保持', '把已接受差异从阻塞项中分开', '不得阻塞本轮交付的现有差异'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PREVENTION_TEXT)







    def test_editable_visual_deliverables_and_scene_graph_transforms_are_governed(self) -> None:
        self.assertIn('可视层级、变换、动效所有权', MAIN_TEXT)



    def test_longer_than_expected_work_exposes_real_state_without_scope_drift(
        self,
    ) -> None:
        for fragment in (
            "把它视为过程透明度证据",
            "不是增加无意义播报",
            "不能用“流程需要”掩盖范围扩张",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, LEARNING_TEXT)

    def test_per_result_timing_separates_work_wait_rework_and_uncertainty(
        self,
    ) -> None:
        for fragment in (
            "按用户结果建立耗时账本",
            "主动检查与实现时间",
            "工具、构建和 CI 等待时间",
            "诊断、返工和重复验证时间",
            "等待用户决定或外部状态时间",
            "从请求到交付的墙钟时间",
            "无法准确还原",
            "不能为了回答完整而编造每项分钟数",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, LEARNING_TEXT)


    def test_technical_migration_does_not_authorize_visual_redesign(self) -> None:
        for fragment in ('不能把“迁移后更容易维护”和“迁移后应该换一种设计”合并成一个结果', '技术迁移与呈现变化分开授权', '实现迁移合同', '呈现保护合同', '设计改造入口', '保护区不能借改版被替换'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PREVENTION_TEXT)








if __name__ == "__main__":
    unittest.main()
