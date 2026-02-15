# GitHub 代码上传完整指南

> 本指南详细介绍如何将图片查看器项目上传到 GitHub 进行代码备份和版本管理

---

## 目录

1. [准备工作](#一准备工作)
2. [创建 GitHub 仓库](#二创建-github-仓库)
3. [本地项目初始化](#三本地项目初始化)
4. [连接并上传代码](#四连接并上传代码)
5. [后续更新代码](#五后续更新代码)
6. [常见问题解决](#六常见问题解决)
7. [常用命令速查](#七常用命令速查)

---

## 一、准备工作

### 1.1 注册 GitHub 账号

1. 打开浏览器访问：https://github.com
2. 点击页面右上角的 **"Sign up"** 按钮
3. 填写注册信息：
   - **Email address**: 你的邮箱地址
   - **Password**: 设置密码（至少8位，包含字母和数字）
   - **Username**: 用户名（只能包含字母、数字和连字符）
4. 点击 **"Create account"**
5. 完成邮箱验证（登录邮箱点击验证链接）

### 1.2 安装 Git 工具

**检查是否已安装 Git：**

```powershell
# 打开 PowerShell 或 CMD，输入：
git --version

# 如果显示版本号，如：git version 2.40.0，说明已安装
# 如果提示找不到命令，需要安装 Git
```

**安装 Git：**

1. 下载地址：https://git-scm.com/download/win
2. 下载后双击安装程序
3. 安装过程中保持默认选项即可（一直点击 Next）
4. 安装完成后重启终端

### 1.3 配置 Git 用户信息

```powershell
# 设置用户名（替换为你的 GitHub 用户名）
git config --global user.name "你的用户名"

# 设置邮箱（替换为你注册 GitHub 时使用的邮箱）
git config --global user.email "your@email.com"

# 验证配置是否成功
git config --list
```

---

## 二、创建 GitHub 仓库

### 2.1 在 GitHub 上创建新仓库

1. 登录 GitHub 账号
2. 点击页面右上角 **+** 号，选择 **"New repository"**
3. 填写仓库信息：

   | 选项 | 填写内容 | 说明 |
   |------|----------|------|
   | **Repository name** | `image-viewer` | 仓库名称，建议使用英文 |
   | **Description** | `基于Python和PyQt5的本地图片查看器` | 项目描述 |
   | **Public / Private** | ☑️ Public | 公开（任何人可见）或私有 |
   | **Add a README file** | ☑️ 勾选 | 自动创建说明文件 |
   | **Add .gitignore** | 选择 `Python` | 自动忽略不需要上传的文件 |
   | **Choose a license** | 可选 `MIT License` | 开源协议 |

4. 点击绿色按钮 **"Create repository"**
5. 创建成功后，页面会跳转到新仓库，复制仓库地址：
   - 点击绿色 **"<> Code"** 按钮
   - 复制 HTTPS 地址，如：`https://github.com/你的用户名/image-viewer.git`

---

## 三、本地项目初始化

### 3.1 进入项目目录

```powershell
# 切换到项目目录
cd d:\Trae\Code\project6

# 查看当前目录下的文件（确认位置正确）
ls
```

### 3.2 创建 .gitignore 文件

**`.gitignore` 文件用于告诉 Git 哪些文件不需要上传。**

```powershell
# 创建 .gitignore 文件
notepad .gitignore
```

将以下内容粘贴进去并保存：

```gitignore
# Python 缓存文件
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# 构建输出文件
build/
dist/
*.spec
*.exe

# 虚拟环境
venv/
env/
ENV/

# IDE 配置文件
.vscode/
.idea/
*.swp
*.swo
*~

# 操作系统文件
.DS_Store
Thumbs.db

# 日志文件
*.log

# 本地配置文件（包含敏感信息）
.env
.env.local
```

### 3.3 初始化本地 Git 仓库

```powershell
# 初始化 Git 仓库（在项目根目录执行）
git init

# 执行后会显示：Initialized empty Git repository in D:/Trae/Code/project6/.git/
```

### 3.4 添加文件到暂存区

```powershell
# 查看当前文件状态
git status

# 添加所有文件到暂存区（除了 .gitignore 中忽略的文件）
git add .

# 再次查看状态，确认文件已被添加
git status
```

### 3.5 提交到本地仓库

```powershell
# 提交文件到本地仓库，并写提交说明
git commit -m "初始提交：图片查看器 v4.0 - 支持左右区域导航、自动播放、纯黑主题"

# 提交成功后会显示类似信息：
# [main (root-commit) a1b2c3d] 初始提交：图片查看器 v4.0
#  10 files changed, 800 insertions(+)
```

---

## 四、连接并上传代码

### 4.1 连接远程仓库

```powershell
# 添加远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/你的用户名/image-viewer.git

# 验证远程仓库是否添加成功
git remote -v

# 应该显示：
# origin  https://github.com/你的用户名/image-viewer.git (fetch)
# origin  https://github.com/你的用户名/image-viewer.git (push)
```

### 4.2 推送到 GitHub

```powershell
# 将本地代码推送到 GitHub
# -u 参数表示将本地 main 分支与远程 main 分支关联
git push -u origin main

# 如果是第一次推送，会提示输入用户名和密码
# 用户名：你的 GitHub 用户名
# 密码：不是登录密码，而是 Personal Access Token（见下方说明）
```

**关于 Personal Access Token：**

GitHub 不再支持用密码直接登录，需要创建 Token：

1. 登录 GitHub
2. 点击右上角头像 → **Settings**
3. 左侧菜单最下方 → **Developer settings**
4. 选择 **Personal access tokens** → **Tokens (classic)**
5. 点击 **Generate new token (classic)**
6. 填写信息：
   - **Note**: `Git 上传代码`
   - **Expiration**: 选择过期时间（建议 90 天）
   - **Scopes**: 勾选 `repo`（完整仓库访问权限）
7. 点击 **Generate token**
8. **立即复制生成的 token**（只显示一次！）
9. 在命令行提示输入密码时，粘贴这个 token

### 4.3 验证上传成功

1. 刷新 GitHub 仓库页面
2. 应该能看到上传的所有文件
3. 点击文件可以查看代码内容

---

## 五、后续更新代码

当你修改了代码后，按以下步骤更新到 GitHub：

### 5.1 标准更新流程

```powershell
# 1. 进入项目目录
cd d:\Trae\Code\project6

# 2. 查看修改了哪些文件（红色表示未添加，绿色表示已添加）
git status

# 3. 添加所有修改的文件到暂存区
git add .

# 或者只添加特定文件：
# git add src/viewer.py

# 4. 提交到本地仓库，写清楚修改内容
git commit -m "修复：优化图片缩放流畅度"

# 5. 推送到 GitHub
git push

# 如果是第一次之后的推送，不需要 -u 参数
```

### 5.2 提交信息规范

良好的提交信息有助于后期回顾：

```powershell
# 格式：<类型>: <描述>

# 示例：
git commit -m "新增：添加图片旋转功能"
git commit -m "修复：解决内存泄漏问题"
git commit -m "优化：提升图片加载速度"
git commit -m "文档：更新使用说明"
git commit -m "重构：简化事件处理逻辑"
```

**常用类型：**
- `新增` / `feat`: 新功能
- `修复` / `fix`: 修复 bug
- `优化` / `perf`: 性能优化
- `文档` / `docs`: 文档更新
- `重构` / `refactor`: 代码重构
- `样式` / `style`: 界面样式调整

---

## 六、常见问题解决

### 问题 1：提示 "fatal: not a git repository"

**原因**：当前目录不是 Git 仓库

**解决**：
```powershell
# 确认在项目根目录
cd d:\Trae\Code\project6

# 重新初始化
git init
```

### 问题 2：提示 "failed to push some refs"

**原因**：远程仓库有更新，本地没有同步

**解决**：
```powershell
# 先拉取远程更新
git pull origin main

# 然后再推送
git push
```

### 问题 3：提示 "Permission denied" 或认证失败

**原因**：Token 无效或过期

**解决**：
1. 检查 Token 是否正确
2. 重新生成 Token（参考 4.2 节）
3. 或者在 Windows 中清除凭据：
   - 打开 **控制面板** → **用户账户** → **凭据管理器**
   - 找到 `git:https://github.com`，删除后重新推送

### 问题 4：误上传了敏感文件

**解决**：
```powershell
# 从 Git 中移除文件（但保留本地文件）
git rm --cached 文件名

# 提交修改
git commit -m "移除敏感文件"
git push

# 添加到 .gitignore 防止再次上传
echo "文件名" >> .gitignore
```

### 问题 5：想撤销最后一次提交

**解决**：
```powershell
# 撤销最后一次提交，但保留修改的文件
git reset --soft HEAD~1

# 撤销最后一次提交，不保留修改
git reset --hard HEAD~1

# 如果已推送到远程，强制推送（谨慎使用！）
git push --force
```

---

## 七、常用命令速查

### 基础命令

| 命令 | 功能 |
|------|------|
| `git init` | 初始化本地仓库 |
| `git status` | 查看当前状态 |
| `git add .` | 添加所有文件到暂存区 |
| `git add 文件名` | 添加指定文件 |
| `git commit -m "说明"` | 提交到本地仓库 |
| `git push` | 推送到远程仓库 |
| `git pull` | 从远程拉取更新 |

### 查看信息

| 命令 | 功能 |
|------|------|
| `git log` | 查看提交历史 |
| `git log --oneline` | 简洁查看历史 |
| `git remote -v` | 查看远程仓库地址 |
| `git branch` | 查看当前分支 |

### 撤销操作

| 命令 | 功能 |
|------|------|
| `git checkout -- 文件名` | 撤销文件修改 |
| `git reset HEAD 文件名` | 取消暂存 |
| `git reset --soft HEAD~1` | 撤销最后一次提交 |

### 分支操作

| 命令 | 功能 |
|------|------|
| `git branch 分支名` | 创建新分支 |
| `git checkout 分支名` | 切换到分支 |
| `git checkout -b 分支名` | 创建并切换分支 |
| `git merge 分支名` | 合并分支 |

---

## 八、最佳实践建议

### 8.1 提交频率

- **小步快跑**：每次完成一个小功能就提交
- **不要积攒**：不要等所有功能完成才提交
- **保持清晰**：每次提交只包含相关的修改

### 8.2 提交信息

- **简洁明了**：一句话说明做了什么
- **使用中文**：团队都是中国人可以用中文
- **说明原因**：修复 bug 时说明原因

### 8.3 文件管理

- **及时更新 .gitignore**：新产生的临时文件及时添加
- **不要上传**：
  - 密码、密钥等敏感信息
  - 大型二进制文件（视频、大图片）
  - 自动生成的文件（缓存、构建输出）

### 8.4 备份策略

- **定期推送**：每天工作结束前推送代码
- **重要节点**：版本发布前打标签
  ```powershell
  git tag -a v1.0 -m "版本 1.0 发布"
  git push origin v1.0
  ```

---

## 九、图形化工具推荐

如果不习惯命令行，可以使用图形化工具：

| 工具 | 平台 | 特点 |
|------|------|------|
| **GitHub Desktop** | Windows/Mac | GitHub 官方出品，简洁易用 |
| **GitKraken** | 全平台 | 功能强大，界面美观 |
| **SourceTree** | Windows/Mac | 免费，功能全面 |
| **VS Code** | 全平台 | 内置 Git 支持，轻量级 |

---

## 总结

上传代码到 GitHub 的标准流程：

```powershell
# 1. 初始化（只需一次）
git init

# 2. 添加文件
git add .

# 3. 提交到本地
git commit -m "提交说明"

# 4. 连接远程（只需一次）
git remote add origin https://github.com/用户名/仓库名.git

# 5. 推送到 GitHub
git push -u origin main

# 后续更新只需：
git add .
git commit -m "更新说明"
git push
```

---

**祝你使用 GitHub 愉快！代码永不丢失！**
