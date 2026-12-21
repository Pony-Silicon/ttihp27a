# Pony-Silicon · TTIHP27a

Pony-Silicon 团队在这里协作设计电路、记录仿真结果，为 **Tiny Tapeout IHP 27a** 流片做准备。

| 项目 | 当前安排 |
| --- | --- |
| 目标批次 | TTIHP27a（IHP-2703），提交截止日为 2027 年 3 月 8 日（[官方排期](https://tinytapeout.com/chips/)） |
| 团队协作 | 在本仓库创建开发分支，完成后发起合并申请（Pull Request，简称 PR） |
| 正式版本 | `main`，由 [jiangBo0731](https://github.com/jiangBo0731) 负责合并 |

[查看任务](https://github.com/Pony-Silicon/ttihp27a/issues) · [查看合并申请](https://github.com/Pony-Silicon/ttihp27a/pulls) · [新建合并申请](https://github.com/Pony-Silicon/ttihp27a/compare)

## main 分支的七条保护规则

这些规则已在 GitHub 上启用，**管理员也要遵守**。

| 序号 | 规则 | 具体要求 |
| --- | --- | --- |
| 1 | 禁止直接推送 | 不能直接修改 `main`。请从最新的 `main` 新建分支，把改动推到自己的分支。 |
| 2 | 必须通过 PR 合并 | 向 `main` 发起 PR，审核通过后由合并负责人合入。 |
| 3 | 至少一人批准 | 至少一位有写权限的成员要在 GitHub 上选择 **Approve** 并提交审核。若后续推送改变了 PR 的内容，原批准失效，需要重新审核。 |
| 4 | 不能自己批准 | PR 作者不能批准自己的申请。最新改动也必须由最后一次推送者以外的人批准。 |
| 5 | 解决所有评审意见 | 逐条处理评审意见，确认问题解决后点击 **Resolve conversation**。合并前，所有行内讨论都要标记为已解决。 |
| 6 | 禁止强制推送 | 不能用 `git push --force` 等操作覆盖 `main` 的历史记录。 |
| 7 | 禁止删除 | 不能删除 `main` 分支。 |

## 第一次参与开发

接受组织邀请并加入 `ttihp27a-dev` 后，就可以在本仓库创建分支，无需 Fork 到个人账号。

在准备存放项目的目录里执行下面的命令。如果以前下载过同名旧仓库，请保留旧目录，换一个空目录操作。迁移时只复制需要的设计文件，避免带入旧仓库的 `.git` 目录和提交历史。

```bash
git clone https://github.com/Pony-Silicon/ttihp27a.git
cd ttihp27a
git remote -v
```

> **所有开发分支都是公开的。** 文件推送后即对外可见，即使还没合入 `main`。请勿上传密钥、受限工艺文件、未经授权的资料或含个人信息的日志。首次提交前可用 `git var GIT_AUTHOR_IDENT` 检查署名和邮箱。需要隐藏个人邮箱时，请使用 [GitHub 提供的代用邮箱](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address)。

## 从修改到合并

### 1. 为一项任务建一个分支

先用 `git status` 确认上次的改动已妥善保存。下面以补充仿真说明为例，请按实际任务替换分支名和文件路径。

```bash
git fetch origin
git switch --no-track -c docs/sim-guide origin/main
```

修改原理图或版图前，先和组员约定由谁编辑同一个文件，避免多人同时改动后难以合并。

### 2. 检查并推送改动

在编辑器中新建或修改 `docs/simulation.md`，保存后执行以下命令。用 `git diff --cached` 检查即将提交的内容，确认只包含本次改动后再提交。

```bash
git add -- docs/simulation.md
git diff --cached
git commit -m "补充仿真运行说明"
git push -u origin docs/sim-guide
```

### 3. 发起合并申请

打开 [Pull requests](https://github.com/Pony-Silicon/ttihp27a/pulls)，点击 **New pull request**。目标分支 **base** 选 `main`，来源分支 **compare** 选自己的开发分支。确认文件差异后，点击 **Create pull request**，填写标题和说明，再点一次 **Create pull request** 提交。

请说明以下三点，方便其他组员复核。

- **改了什么**　涉及哪些文件、模块或接口？其他模块是否需要配合修改？
- **如何验证**　电路改动请注明测试台、仿真条件和复现步骤。文档改动请说明核对了哪些内容。
- **结果如何**　写出实际结果和仍未验证的项目。需要组员重点检查的地方请单独列出。

### 4. 交叉审核并合并

1. **审核人**打开 **Files changed** 查看差异，必要时复现仿真。确认无误后依次点击 **Review changes → Approve → Submit review**。有问题时可在对应行留言，或选择 **Request changes**。
2. **提交人**在原分支修改并再次推送，同一份 PR 会自动更新。处理完评审意见后，请审核人复查最新版本。
3. **合并负责人**确认审核通过、讨论已解决且没有冲突，再将改动合入 `main`。下一项任务从更新后的 `origin/main` 新建分支。
