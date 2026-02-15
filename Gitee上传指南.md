# Gitee 代码上传完整指南

## 目录
1. [准备工作](#1-准备工作)
2. [创建 Gitee 仓库](#2-创建-gitee-仓库)
3. [本地项目初始化](#3-本地项目初始化)
4. [连接并上传代码](#4-连接并上传代码)
5. [后续更新代码](#5-后续更新代码)
6. [常见问题解决](#6-常见问题解决)
7. [常用命令速查](#7-常用命令速查)
8. [最佳实践建议](#8-最佳实践建议)

---

## 1. 准备工作

### 1.1 注册 Gitee 账号
1. 访问 https://gitee.com
2. 点击右上角「注册」按钮
3. 选择注册方式：
   - **手机注册**：输入手机号 + 验证码 + 密码
   - **邮箱注册**：输入邮箱 + 验证码 + 密码
   - **第三方登录**：微信、QQ、GitHub 等快捷登录
4. 完成注册后，设置用户名（建议简短好记，如 `zhangsan`）

### 1.2 安装 Git
**Windows 用户：**
1. 访问 https://git-scm.com/download/win 下载安装包
2. 双击安装，一路点击「Next」即可（保持默认设置）
3. 安装完成后，打开命令提示符，输入验证：
   ```bash
   git --version
   ```
   显示版本号即安装成功，如：`git version 2.40.0.windows.1`

**Mac 用户：**
```bash
# 使用 Homebrew 安装
brew install git

# 验证
git --version
```

### 1.3 配置 Git 用户信息
打开终端（Windows 使用 PowerShell 或 CMD），配置全局用户信息：

```bash
# 设置用户名（替换为你的 Gitee 用户名）
git config --global user.name "你的用户名"

# 设置邮箱（替换为你的注册邮箱）
git config --global user.email "your_email@example.com"

# 验证配置
git config --global user.name
git config --global user.email
```

---

## 2. 创建 Gitee 仓库

### 2.1 网页端创建
1. 登录 https://gitee.com
2. 点击右上角 **+** 号 → 「新建仓库」
3. 填写仓库信息：
   - **仓库名称**：`image-viewer`（建议英文，简洁明了）
   - **仓库介绍**：`本地图片查看器 - Python + PyQt5 实现`（可选）
   - **可见性**：
     - ☑️ **私有**（仅自己可见，推荐个人项目）
     - ⭕ **开源**（所有人可见，适合分享）
   - **初始化仓库**：
     - ☑️ 勾选「使用 Readme 文件初始化」
     - ⭕ 选择「添加 .gitignore」→ 选择 `Python` 模板
     - ⭕ 选择「添加开源许可证」（如 MIT）
4. 点击「创建」按钮

### 2.2 获取仓库地址
创建完成后，进入仓库页面，点击「克隆/下载」按钮，复制 **HTTPS** 地址：
```
https://gitee.com/你的用户名/image-viewer.git
```

---

## 3. 本地项目初始化

### 3.1 进入项目目录
```bash
# Windows
D:
cd D:\Trae\Code\project6

# Mac/Linux
cd /path/to/project6
```

### 3.2 初始化 Git 仓库
```bash
# 初始化 Git
git init
```
执行后会显示：`Initialized empty Git repository in D:/Trae/Code/project6/.git/`

### 3.3 创建 .gitignore 文件
在项目根目录创建 `.gitignore` 文件，排除不需要上传的文件：

```bash
# Windows PowerShell
New-Item .gitignore -ItemType File

# 或者用文本编辑器直接创建
```

**`.gitignore` 内容：**
```gitignore
# Python 编译文件
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# 虚拟环境
venv/
env/
ENV/
.venv/

# IDE 配置
.vscode/
.idea/
*.swp
*.swo
*~

# PyInstaller 构建文件
build/
dist/
*.spec

# 但不排除 dist 目录下的 exe 文件（如果你想保留）
# !dist/图片查看器.exe

# 其他
*.log
.DS_Store
Thumbs.db
```

### 3.4 添加文件到暂存区
```bash
# 查看当前状态（可选）
git status

# 添加所有文件
git add .

# 或者逐个添加
git add src/
git add README.md
git add 技术总结文档.md
git add Gitee上传指南.md
```

### 3.5 提交到本地仓库
```bash
# 提交并添加说明
git commit -m "初始提交：图片查看器 v1.0"

# 或者更详细的提交信息
git commit -m "feat: 初始版本

- 实现图片查看基本功能
- 支持拖拽、缩放、导航
- 添加自动播放功能
- 生成可执行文件"
```

---

## 4. 连接并上传代码

### 4.1 连接远程仓库
```bash
# 添加远程仓库（替换为你的实际地址）
git remote add origin https://gitee.com/你的用户名/image-viewer.git

# 验证连接
git remote -v
```

### 4.2 设置 Gitee 凭据
**方法一：使用 Git 凭据管理器（推荐）**
```bash
# Windows 会自动弹出登录框，输入 Gitee 账号密码即可
```

**方法二：配置 SSH 密钥（更安全，免密码）**

1. **生成 SSH 密钥：**
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   
   # 或者使用 RSA（旧系统兼容）
   ssh-keygen -t rsa -b 4096 -C "your_email@example.com"
   ```
   按三次回车，使用默认路径和空密码

2. **复制公钥内容：**
   ```bash
   # Windows
   cat ~/.ssh/id_ed25519.pub | clip
   
   # Mac
   pbcopy < ~/.ssh/id_ed25519.pub
   
   # Linux
   cat ~/.ssh/id_ed25519.pub
   # 手动复制输出内容
   ```

3. **添加到 Gitee：**
   - 登录 Gitee → 右上角头像 → 「设置」
   - 左侧菜单 → 「SSH 公钥」
   - 点击「添加公钥」
   - 标题：如 "我的电脑"
   - 公钥：粘贴刚才复制的内容
   - 点击「确定」，输入密码确认

4. **测试连接：**
   ```bash
   ssh -T git@gitee.com
   ```
   看到 `Hi 用户名! You've successfully authenticated` 即成功

5. **修改远程地址为 SSH：**
   ```bash
   git remote set-url origin git@gitee.com:你的用户名/image-viewer.git
   ```

### 4.3 推送到远程仓库
```bash
# 推送到主分支
git push -u origin master

# 如果默认分支是 main
git push -u origin main

# 如果提示分支不存在，先查看本地分支
git branch
```

**首次推送可能需要输入 Gitee 账号密码**，输入即可。

推送成功后，访问 `https://gitee.com/你的用户名/image-viewer` 即可看到代码。

---

## 5. 后续更新代码

### 5.1 修改后提交（标准流程）
```bash
# 1. 查看修改了哪些文件
git status

# 2. 添加修改的文件
git add 文件名      # 添加指定文件
git add .           # 添加所有修改

# 3. 提交到本地仓库
git commit -m "描述这次修改的内容"

# 4. 推送到远程仓库
git push
```

### 5.2 常用提交信息规范
```bash
# 功能新增
git commit -m "feat: 添加图片旋转功能"

# Bug 修复
git commit -m "fix: 修复缩放时图片模糊问题"

# 文档更新
git commit -m "docs: 更新使用说明"

# 代码重构
git commit -m "refactor: 优化图片加载逻辑"

# 样式调整
git commit -m "style: 调整按钮样式"
```

### 5.3 查看提交历史
```bash
# 简洁查看
git log --oneline

# 图形化查看
git log --oneline --graph

# 详细查看
git log
```

---

## 6. 常见问题解决

### ❌ 问题 1：提示 "fatal: not a git repository"
**原因**：当前目录不是 Git 仓库  
**解决**：
```bash
# 先进入项目目录
cd D:\Trae\Code\project6

# 再初始化
git init
```

### ❌ 问题 2：提示 "remote origin already exists"
**原因**：远程仓库已存在  
**解决**：
```bash
# 删除现有远程连接
git remote remove origin

# 重新添加
git remote add origin https://gitee.com/你的用户名/image-viewer.git
```

### ❌ 问题 3：推送时提示 "failed to push some refs"
**原因**：远程仓库有本地没有的更新  
**解决**：
```bash
# 先拉取远程更新
git pull origin master

# 如果有冲突，手动解决后重新提交
# 然后再次推送
git push
```

### ❌ 问题 4：提示 "Permission denied" 或认证失败
**原因**：凭据错误或 SSH 配置问题  
**解决**：
```bash
# 方法一：清除凭据重新输入
# Windows：控制面板 → 凭据管理器 → Windows 凭据 → 删除 gitee.com 的凭据

# 方法二：检查 SSH 配置
ssh -T git@gitee.com

# 方法三：改用 HTTPS 并输入密码
git remote set-url origin https://gitee.com/你的用户名/image-viewer.git
```

### ❌ 问题 5：不小心提交了敏感信息（如密码）
**解决**：
```bash
# 修改文件，删除敏感信息

# 添加修改
git add 文件名

# 修改最后一次提交
git commit --amend

# 强制推送（谨慎使用）
git push --force
```

### ❌ 问题 6：文件过大上传失败
**原因**：Gitee 单个文件限制 100MB  
**解决**：
```bash
# 如果 exe 文件过大，可以不提交到 Git
# 在 .gitignore 中添加：
dist/

# 使用 Gitee Release 功能发布大文件
```

---

## 7. 常用命令速查

| 命令 | 作用 |
|------|------|
| `git init` | 初始化仓库 |
| `git status` | 查看状态 |
| `git add .` | 添加所有文件 |
| `git commit -m "msg"` | 提交更改 |
| `git push` | 推送到远程 |
| `git pull` | 拉取远程更新 |
| `git log --oneline` | 查看提交历史 |
| `git remote -v` | 查看远程地址 |
| `git branch` | 查看分支 |
| `git checkout -b 分支名` | 创建并切换分支 |

---

## 8. 最佳实践建议

### ✅ 提交频率
- 完成一个功能就提交一次
- 不要积攒大量修改再提交
- 提交信息要写清楚做了什么

### ✅ 文件管理
- **必须上传**：源代码、文档、配置文件
- **不要上传**：编译生成的文件、虚拟环境、大文件
- **可选上传**：exe 文件（如果不大）

### ✅ 分支策略（项目变大后）
```bash
# 主分支保持稳定
git checkout master

# 开发新功能创建分支
git checkout -b feature-xxx

# 开发完成后合并回主分支
git checkout master
git merge feature-xxx
```

### ✅ 使用 Gitee 的额外功能
1. **Issue**：记录 Bug 和功能需求
2. **Wiki**：编写详细文档
3. **Release**：发布版本和附件（适合放 exe）
4. **Pages**：搭建项目主页

---

## 快速开始（极简版）

如果你已经安装好 Git 并注册 Gitee，只需执行：

```bash
# 1. 进入项目目录
cd D:\Trae\Code\project6

# 2. 初始化
git init

# 3. 添加文件
git add .

# 4. 提交
git commit -m "初始提交"

# 5. 连接远程（替换为你的地址）
git remote add origin https://gitee.com/你的用户名/image-viewer.git

# 6. 推送
git push -u origin master
```

---

**祝你使用 Gitee 愉快！** 🎉

如有问题，可以访问 Gitee 帮助中心：https://gitee.com/help
