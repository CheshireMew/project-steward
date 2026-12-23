# GitHub Star History 治理

## 适用范围

用户询问 README 里的 Star History 为什么失效、以后还能不能显示、怎样替换，要求为一个或多个 GitHub 仓库接入长期可维护的星标历史图，或 `readme-delivery.md` 已判定当前任务是公开 GitHub 仓库的完整 README 优化（包括同次首次公开发布）时读取本页。最后一种情形是默认交付，不等待用户再次点名 Star History。

Star History 是目标仓库 README 与主页展示的独立优化结果。仅仅调用 Project Steward、要求它自我进化、进行项目综合审计、修改普通项目或发布仓库，都不会触发本页；只有明确的 Star History 结果，或 README 主路径已经判定为完整优化时才适用。本页的提交、推送和工作流派发权限只属于这项展示结果，不能扩张到其它项目改动或 Project Steward 自我进化。

只问原因、现状或复杂度时保持只读：检查 README 当前图片来源、实际 HTTP 结果、仓库可见性、Actions 策略、工作流是否存在和启用、最近已经完成的运行结果以及输出分支，不修改仓库，也不等待进行中的运行。用户明确要求接入、修复或替换，或完整 README 优化的默认交付条件成立时进入实施；除非用户明确退出 Star History 或要求只改本地，完成位置默认到精确提交、推送和工作流派发。派发成功后立即停止并把远端图表生成与 README 消费标为异步未验证；只有用户另行明确要求远端验收时才读取已经完成的运行。适用性按 `readme-delivery.md` 判定，同次建仓尚未完成时保留待核对状态；权限、Actions 或推送失败时标为受阻，不得把失败重新解释为“不需要”。

## 默认实现

Project Steward 仓库是唯一生成器与可复用工作流来源：

- `.github/workflows/star-history.yml` 接受其它仓库调用；
- `.github/actions/star-history/action.yml` 负责固定执行环境和参数边界；
- `scripts/github_star_history.py` 是读取、渲染和发布的唯一实现；
- 每个调用仓库只保留定时 / 手动触发器与 README 图片引用；
- 生成结果写入调用仓库的 `star-history` 分支，默认文件是 `star-history.svg` 和 `star-history-dark.svg`；
- 使用调用仓库每次运行时自动签发的 `github.token`，不建立长期个人访问令牌，也不把凭据传给第三方服务。

生成器读取 GitHub stargazers API 的带时间戳结果，确认分页结果数量与仓库权威星标数一致，随后生成确定性的亮色和暗色 SVG。两个文件通过 Git Data API 在一次提交中更新；内容未变化时不提交。图表横轴止于最后一次星标日期，因此没有新星标时定时运行也不会产生日期漂移。

## 调用仓库

在调用仓库建立 `.github/workflows/star-history.yml`。Project Steward 自身使用 `update-star-history.yml` 调用同目录的可复用工作流，检查和派发时选择调用器。

```yaml
name: Update Star History

on:
  schedule:
    - cron: "17 3 * * 1"
  workflow_dispatch:

permissions:
  contents: write

jobs:
  update:
    permissions:
      contents: write
    uses: CheshireMew/project-steward/.github/workflows/star-history.yml@main
```

README 使用调用仓库自己的原始文件地址：

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OWNER/REPOSITORY/star-history/star-history-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/OWNER/REPOSITORY/star-history/star-history.svg">
  <img alt="GitHub Star History" src="https://raw.githubusercontent.com/OWNER/REPOSITORY/star-history/star-history.svg">
</picture>
```

`@main` 表示所有调用仓库共享 Project Steward 当前的稳定实现，修复不需要逐仓复制。只有调用器和图片里的 `OWNER/REPOSITORY` 属于各项目；不要复制生成脚本，也不要保留旧的第三方 Star History 图片作为回退，因为回退会让失效来源继续处于活动架构中。

## 默认完成事务

接入、修复或替换按一个连续事务完成：

1. 对已有仓库，从准确 Git 根确认调用仓库身份、当前分支、现有 upstream、远端默认分支、GitHub CLI 登录状态以及工作流写权限；README 中的所有者和仓库名必须来自该身份。首次公开发布按 `readme-delivery.md` 冻结目标身份，创建后核对再推送。
2. 写入调用工作流和 README 后按 `readme-delivery.md` 运行包含 `--require-star-history` 的本地检查，建立本轮获准改动的依赖闭包。混合工作树只按文件或内容片段暂存该闭包，不使用整个工作树代替发布范围。
3. 创建只包含该闭包的提交并推送到现有 upstream。推送前重新读取远端分支，发现分叉、保护策略、认证失败或未获准依赖时停止；本专项不创建远端、不改变可见性，也不强制推送。与首次发布合并时复用已审核的首次提交和推送，不重复建仓或制造空提交。
4. 默认分支推送成功后，完整优化先按 `readme-delivery.md` 处理 Topics 与 About。最后手动派发一次调用仓库的工作流，派发成功后立即停止，不运行 `gh run watch` 或其它轮询。

```powershell
gh workflow run star-history.yml --repo OWNER/REPOSITORY --ref DEFAULT_BRANCH
```

5. 用户后来明确要求远端验收时，从该次已经结束的运行核对 `star-history` 分支、两个 SVG、日志星标数、两个 raw 地址和 GitHub README 的明暗主题显示。需要验证 `changed=false` 时另行派发并再次停止，不在同一任务中等待。

普通实施只报告已经写入、已经提交、已经推送和工作流已经派发，不概括成图表已经可用。独立远端验收只有在上述链路全部成立时才报告图表可用；工作流尚未完成、输出分支尚未生成、raw 地址仍返回错误或 README 仍无法显示时，分别报告异步未验证或准确失败层。

## 真实验收

实施不能停在 YAML 能解析或单元测试通过。按正式链路验证：

```text
调用仓库的定时或手动触发
→ 调用 Project Steward 可复用工作流
→ github.token 读取调用仓库 stargazers 时间戳
→ 生成器同时发布亮色和暗色 SVG
→ 调用仓库 star-history 分支保存一次原子提交
→ raw.githubusercontent.com 返回 SVG
→ README 的 picture 元素读取并展示
```

用户明确要求远端验收时，至少核对已经结束的工作流运行成功、日志报告的星标数等于仓库当前星标数、输出分支同时存在两个 SVG、原始地址返回 SVG 内容，并在 GitHub README 的深浅主题入口确认图像能够显示。再次手动运行且星标未变时，派发后停止；下一次验收再确认生成器报告 `changed=false`，输出分支没有新增提交。

## 生命周期与故障定位

GitHub 会自动停用连续 60 天没有仓库活动的公开仓库定时工作流。图片不会因此立即消失，但会停止更新。检查时区分“输出仍存在”和“生产者仍在运行”；恢复后启用并手动触发一次：

```powershell
gh workflow enable star-history.yml --repo OWNER/REPOSITORY
gh workflow run star-history.yml --repo OWNER/REPOSITORY
```

常见故障按边界定位：

- 调用工作流无法加载：确认 Project Steward 仓库和 `main` 分支可访问，并检查调用仓库的 Actions 允许策略；
- API 返回 403：确认调用工作流明确授予 `contents: write`，组织策略没有把令牌降为只读；
- API 没有 `starred_at`：确认请求使用带时间戳的 stargazers 媒体类型，并且当前令牌可以读取仓库 Metadata；
- 数量校验失败：星标可能恰在分页期间变化，重新运行；生成器不得用不完整数据发布看似成功的图；
- 分支存在但 README 不显示：直接检查两个 raw URL、响应内容与 README 最终 `srcset`，不要用本地手写 SVG 冒充生产结果；
- 定时任务长期没有运行：检查工作流是否被 GitHub 自动停用，启用后再走一次完整链路。

本页是叶子资源；完成诊断、实施或验收后返回 `SKILL.md` 的“README 与主页”路径。
