# 把长篇小说工作台上传到 GitHub

推荐第一次用网页上传。准备好的仓库文件夹名为 `novel-workbench`，真正可安装的技能位于 `skills/novel-workbench/`。上传的是整个仓库文件夹里的内容，安装时取技能子文件夹。

## 方法一：网页上传

1. 登录 GitHub，打开 [创建仓库](https://github.com/new)。
2. 选择自己的账号，仓库名称填 `novel-workbench`。如果这个名字已有仓库，换一个未使用的仓库名；里面的技能名可以继续叫 novel-workbench。
3. 描述可填：`长篇中文小说协作 Skill：从构思、逐章创作到完本，维护方向、文风与事实记录。`
4. 选择 Public 或 Private。想让其他人方便下载就用 Public；只自己使用可以 Private。
5. 不让 GitHub 自动生成 README、.gitignore 或许可证，因为准备好的包里已经有这些文件。点击 **Create repository**。
6. 新的空仓库页面点击 **uploading an existing file**；如果已经有文件，使用 **Add file → Upload files**。
7. 解压仓库包，打开外层 `novel-workbench`，将里面的 `README.md`、`LICENSE`、`NOTICE.md`、`UPSTREAM-LICENSE`、`.gitignore`、`docs`、`skills`、`tests` 一起拖到上传区。不要只上传 ZIP，也不要把最外层文件夹再嵌套一层。
8. macOS Finder 若看不到 `.gitignore`，按 `Command + Shift + .` 显示隐藏文件后再拖入。上传完成后检查目录层级。
9. 提交说明填 `Release novel-workbench 1.0.0`，点击 **Commit changes**。

GitHub 网页支持拖入文件夹，每次最多 100 个文件、单文件不超过 25 MiB。本仓库在这些限制内。网页上传不依据 .gitignore 自动排除拖入的文件，因此只选择准备好的仓库内容。

完成后，仓库根目录应当是：

```text
novel-workbench/
├── README.md
├── LICENSE
├── NOTICE.md
├── UPSTREAM-LICENSE
├── .gitignore
├── docs/
├── tests/
└── skills/
    └── novel-workbench/
        ├── SKILL.md
        ├── agents/
        ├── assets/
        ├── references/
        ├── scripts/
        ├── LICENSE
        ├── NOTICE.md
        └── UPSTREAM-LICENSE
```

打开 `skills/novel-workbench/SKILL.md`，确认入口可见；再从 README 点击使用指南，确认文档链接能打开。许可与来源文件一起保留。

## 方法二：终端上传

已熟悉 Git 的情况下使用。先在网页创建空仓库，步骤与上面相同；准备好 Git 和 GitHub 身份验证。以下 `YOUR_USERNAME` 与目录需要换成自己的实际值。

**必须先进入这次准备好的仓库目录，并在里面初始化独立仓库。** 不在个人目录或小说项目目录执行添加文件的命令。

```bash
cd "/你的目录/novel-workbench"
git init -b main
git rev-parse --show-toplevel
```

检查最后一行输出确实是这个 `novel-workbench` 目录，再继续：

```bash
git add README.md LICENSE NOTICE.md UPSTREAM-LICENSE .gitignore docs skills tests
git diff --cached --stat
git commit -m "Release novel-workbench 1.0.0"
git remote add origin https://github.com/YOUR_USERNAME/novel-workbench.git
git push -u origin main
```

如果机器尚未配置提交者信息，按 Git 提示设置自己的姓名和邮箱；想隐藏个人邮箱可使用 GitHub 账号设置提供的 noreply 邮箱。

HTTPS 身份验证使用 GitHub 支持的凭据方式。装有 GitHub CLI 时，可先运行 `gh auth login` 和 `gh auth setup-git`；不要把个人令牌写进仓库文件或远程地址。已有 origin 时先用 `git remote -v` 核对，不盲目覆盖。

## 发布后如何安装

给支持从 GitHub 安装技能的智能体这条地址，并说“安装这里的 skill”：

```text
https://github.com/YOUR_USERNAME/novel-workbench/tree/main/skills/novel-workbench
```

仓库名或默认分支不同就替换相应部分。私有仓库需要安装方具有读取权限。

也可以在 GitHub 点 **Code → Download ZIP**，解压后把 `skills/novel-workbench/` 整个文件夹放进宿主实际支持的技能目录。本制作环境使用 `~/.codex/skills/novel-workbench/`。安装包里面的许可和来源说明不能遗漏。

## 后续更新

小改动可在 GitHub 打开文件后点编辑；涉及多个参考与模板时，建议在本地一起修改、测试后提交。网页再次上传同路径文件可以更新对应文件，但不会自动删除本地已经移除的旧文件，需要在仓库里明确处理。

改版本时同步 `SKILL.md` 的 metadata.version、状态模板里的默认技能版本和 README；在改进说明中写清主要变化。不要为了更新技能直接覆盖小说项目里的本书规则。

希望保留稳定下载版本时，在仓库 **Releases → Draft a new release** 创建 `v1.0.0` 标签，选择对应提交并写版本说明。后续版本另建标签，方便回退。首次上传本身已经可以分享和安装，Release 是可选步骤。

## 原作者署名如何处理

技能名称、界面显示和日常创作回复使用我们的「长篇小说工作台」。由于这版沿用了原版文件、案例和样章，CC BY-NC 4.0 要求保留阿序AI的适当署名、许可链接并说明修改；本包将其集中到 NOTICE 和许可文件，README 也注明衍生关系。

保留现有内容时不能清除全部署名，也不能把它标成完全独立原创或改为 MIT。辅助独立小说的商业发表有额外许可，技能本身的商业分发与转售不在其中。完全去除原作者署名需获得额外授权，或做不复用受保护文字与样章的独立实现。

## 官方操作参考

以下 GitHub 官方页面已于 2026-12-03 查阅：

- [创建新仓库](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)
- [向仓库上传文件](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)

GitHub 页面语言和布局可能变化，以相同功能的按钮为准。此指南说明如何上传，不代表已经为你在 GitHub 创建或发布了仓库。
