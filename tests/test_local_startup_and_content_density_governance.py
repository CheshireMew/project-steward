from __future__ import annotations

import re
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]


def read(relative: str) -> str:
    return (SKILL_ROOT / relative).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    """Read one uniquely owned Markdown section, excluding its next peer."""
    marker = heading + "\n"
    if text.count(marker) != 1:
        raise AssertionError(f"Expected one section: {heading}")
    level = len(heading) - len(heading.lstrip("#"))
    body = text.split(marker, 1)[1]
    following = re.search(rf"^#{{1,{level}}} ", body, re.MULTILINE)
    return body[: following.start()] if following else body


class LocalStartupAndContentDensityTests(unittest.TestCase):
    def test_main_and_audit_route_to_the_same_method_owners(self) -> None:
        main = read("SKILL.md")
        ui_route = section(main, "## 产品体验与界面治理")
        audit_route = section(main, "## 项目综合审计")
        self.assertIn("references/ux-design.md", ui_route)
        self.assertIn("references/layout-responsive.md", ui_route)
        self.assertIn("references/project-audit.md", audit_route)

        audit = section(
            read("references/project-audit.md"), "## 7. 审计用户界面与完整体验"
        )
        for owner, heading in (
            ("ux-design.md", "Windows 本地项目的双击启动"),
            ("layout-responsive.md", "首屏内容与纵向留白检查"),
        ):
            with self.subTest(owner=owner):
                self.assertIn(f"`{owner}`", audit)
                self.assertIn(f"“{heading}”", audit)
                self.assertIn(
                    "有运行授权时" if owner == "ux-design.md" else "同一正式内容",
                    section(read(f"references/{owner}"), f"### {heading}"),
                )

        # The router and audit select the methods without owning duplicate copies.
        for relative, heading in (
            ("references/ux-design.md", "Windows 本地项目的双击启动"),
            ("references/layout-responsive.md", "首屏内容与纵向留白检查"),
        ):
            owners = [
                path.relative_to(SKILL_ROOT).as_posix()
                for path in (SKILL_ROOT / "references").glob("*.md")
                if f"### {heading}\n" in path.read_text(encoding="utf-8")
            ]
            self.assertEqual(owners, [relative])

    def test_local_launch_is_user_facing_and_does_not_expand_to_every_project(
        self,
    ) -> None:
        launch = section(
            read("references/ux-design.md"), "### Windows 本地项目的双击启动"
        )
        self.assertIn("桌面应用或本地网页", launch)
        self.assertIn("可发现、可双击的启动入口", launch)
        self.assertIn("不为形式重复增加 BAT", launch)
        self.assertIn("没有本地交互运行承诺的项目", launch)
        self.assertIn("不因此被要求增加双击入口", launch)
        self.assertIn("只有获准实施才创建或修复", launch)

        # Keep the formal runner, machine boundary and actual user result connected.
        for boundary in (
            "项目正式 runner 和配置加载规则",
            "从脚本自身位置确定工作目录",
            "含空格及非 ASCII 路径",
            "与双击相同的包装入口",
            "一次成功启动和一次受控失败",
            "准确服务端点及可用页面或实际任务结果",
            "真实非零退出状态",
            "怎样停止及如何再次启动",
            "user-environment-governance.md",
        ):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, launch)
        self.assertIn("不在每次启动时重新安装、打包或全量构建", launch)
        self.assertIn("未运行时标为待运行验证", launch)

    def test_density_uses_visible_content_and_traces_vertical_space(self) -> None:
        density = section(
            read("references/layout-responsive.md"), "### 首屏内容与纵向留白检查"
        )
        for boundary in (
            "首屏需要读到的真实信息",
            "标题与必要摘要",
            "已经明确选择的宣传页、作品叙事或沉浸展示",
            "计算样式与最终矩形",
            "介绍区内边距与通用区块外边距重复",
            "外边距折叠和布局上下文",
            "拥有间距、排版或媒体比例的共享来源",
            "不通过缩小正文、命中范围、隐藏摘要或裁掉关键图片",
            "不把一次项目的页头高度、字号或封面比例写成通用阈值",
            "桌面与窄屏的实际内容视口",
            "首条标题和摘要的位置",
            "当前构建和正常入口",
            "临时覆盖样式只用于诊断",
            "未验证边界",
        ):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, density)


if __name__ == "__main__":
    unittest.main()
