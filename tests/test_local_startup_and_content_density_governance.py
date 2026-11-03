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

    def test_main_and_audit_route_to_the_same_method_owners(self):
        main = read('SKILL.md')
        audit = section(read('references/project-audit.md'), '## 7. 审计用户界面与完整体验')
        self.assertIn('$ui-craft', main)
        self.assertIn('$ui-craft', audit)
        self.assertIn('references/local-launch-governance.md', main)
        self.assertIn('local-launch-governance.md', audit)
        self.assertNotIn('references/layout-responsive.md', main)
        self.assertNotIn('references/ux-design.md', main)

    def test_local_launch_is_user_facing_and_does_not_expand_to_every_project(self) -> None:
        launch = section(read('references/local-launch-governance.md'), '### Windows 本地项目的双击启动')
        self.assertIn('桌面应用或本地网页', launch)
        self.assertIn('可发现、可双击的启动入口', launch)
        self.assertIn('不为形式重复增加 BAT', launch)
        self.assertIn('没有本地交互运行承诺的项目', launch)
        self.assertIn('不因此被要求增加双击入口', launch)
        self.assertIn('只有获准实施才创建或修复', launch)
        for boundary in ('项目正式 runner 和配置加载规则', '从脚本自身位置确定工作目录', '含空格及非 ASCII 路径', '与双击相同的包装入口', '一次成功启动和一次受控失败', '准确服务端点及可用页面或实际任务结果', '真实非零退出状态', '怎样停止及如何再次启动', 'user-environment-governance.md'):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, launch)
        self.assertIn('不在每次启动时重新安装、打包或全量构建', launch)
        self.assertIn('未运行时标为待运行验证', launch)

if __name__ == "__main__":
    unittest.main()
