"""Git 版本控制使用分享 —— 自动截图脚本（终端渲染图）"""

import os, time
from selenium import webdriver
from selenium.webdriver.common.by import By

OUT = os.path.join(os.path.dirname(__file__), "screenshots_git")
os.makedirs(OUT, exist_ok=True)

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"><style>
body {{ background:#1e1e1e; font:14px/1.5 'Consolas','Courier New',monospace; color:#d4d4d4; padding:20px; margin:0; }}
.step {{ color:#569cd6; font-size:16px; font-weight:bold; border-bottom:1px solid #333; padding-bottom:6px; margin-bottom:12px; }}
.green {{ color:#6a9955; }}
.purple {{ color:#c586c0; }}
.hl {{ background:#264f78; padding:2px 6px; border-radius:3px; }}
.red {{ color:#f44747; }}
</style></head><body>
<div class="step">PS {title}</div>
<pre>{content}</pre>
</body></html>"""

def make_screenshot(title, content, filename):
    html = TEMPLATE.format(title=title, content=content.replace("\n", "<br>"))
    html_path = os.path.join(OUT, f"_{filename}.html")
    png_path = os.path.join(OUT, filename)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    driver = webdriver.Chrome()
    driver.set_window_size(900, 700)
    driver.get(f"file:///{html_path.replace(os.sep, '/')}")
    time.sleep(0.5)
    body = driver.find_element(By.TAG_NAME, "body")
    h = body.size["height"] + 60
    driver.set_window_size(900, max(400, min(h, 2000)))
    time.sleep(0.3)
    driver.save_screenshot(png_path)
    print(f"  [OK] {filename}")
    driver.quit()

# Step 1: 安装与配置
make_screenshot("安装与初始配置", """\
# ① 安装（Windows 装 Git for Windows 即可）
git --version
    git version 2.45.1.windows.1

# ② 首次使用必须配置身份（否则无法 commit）
git config --global user.name "你的名字"
git config --global user.email "你的邮箱"

# 查看配置
git config --global --list
    user.name=你的名字
    user.email=你的邮箱

# ③ 生成 SSH 密钥（用于 GitHub/Gitee 免密登录）
ssh-keygen -t ed25519 -C "你的邮箱"
    # 一路回车，公钥在 ~/.ssh/id_ed25519.pub
    # 把公钥内容粘贴到 GitHub/Gitee 的 SSH Keys 设置页
""", "step01_安装与配置.png")

# Step 2: init / add / commit
make_screenshot("基本操作 init/add/commit", """\
# ① 初始化仓库（生成 .git 目录）
PS D:\\git_demo> git init
    Initialized empty Git repository

# ② 新建文件后查看状态
PS D:\\git_demo> git status
    Untracked files:
        README.md
        app.py

# ③ 添加到暂存区
PS D:\\git_demo> git add README.md app.py
# 或添加全部：git add .

# ④ 提交到本地仓库
PS D:\\git_demo> git commit -m "chore: 初始化项目"
    2 files changed, 3 insertions(+)

# ⑤ 查看历史
PS D:\\git_demo> git log --oneline
    4f26065 chore: 初始化项目
""", "step02_init_add_commit.png")

# Step 3: 工作区状态流转
make_screenshot("工作区 / 暂存区 / 版本库", """\
# Git 三大区域流转：
#   工作区(Working) → 暂存区(Stage) → 版本库(Repository)
#
#   修改文件 app.py
#   git add app.py      ← 工作区 → 暂存区
#   git commit -m "..." ← 暂存区 → 版本库

PS D:\\git_demo> git status
Changes not staged for commit:
    modified:   app.py          # 改了但还没 add
Untracked files:
    config.ini                  # 从未跟踪
    debug.log

# 撤销修改（危险！）
git restore app.py              # 丢弃工作区修改
git restore --staged app.py     # 从暂存区撤回（保留修改）
""", "step03_工作区状态.png")

# Step 4: .gitignore
make_screenshot(".gitignore 配置", """\
# 创建 .gitignore，忽略不需要版本控制的文件
PS D:\\git_demo> notepad .gitignore

# .gitignore 内容：
    # 依赖目录
    venv/
    .venv/
    # 日志
    *.log
    # 本地配置（含密钥）
    config.ini
    # Python 缓存
    __pycache__/
    *.pyc

# 验证忽略生效
PS D:\\git_demo> git status
    Changes not staged:
        modified:   app.py
    Untracked files:
        .gitignore        # config.ini / debug.log 已被忽略，不再出现
PS D:\\git_demo> git check-ignore debug.log config.ini
    debug.log
    config.ini            # 确认这两个被忽略
""", "step04_gitignore.png")

# Step 5: 分支管理
make_screenshot("分支管理 branch/checkout/merge", """\
# ① 创建并切换到新分支（开发新功能）
PS D:\\git_demo> git checkout -b feature/login
    Switched to a new branch 'feature/login'

# ② 在分支上开发并提交
PS D:\\git_demo> git add login.py
PS D:\\git_demo> git commit -m "feat: 新增登录功能"
    3 files changed, 16 insertions(+)

# ③ 切回主分支并合并
PS D:\\git_demo> git checkout master
PS D:\\git_demo> git merge feature/login
    Fast-forward    # 快进合并，无冲突

# ④ 删除已合并的分支
PS D:\\git_demo> git branch -d feature/login
    Deleted branch feature/login

# 查看所有分支：git branch      （当前分支带 *）
""", "step05_分支管理.png")

# Step 6: 远程 push
make_screenshot("远程仓库 push", """\
# ① 在 GitHub/Gitee 网页上新建空仓库，复制地址
#    推荐 SSH 地址：git@gitee.com:用户名/仓库.git

# ② 关联远程仓库（取名 origin）
PS D:\\git_demo> git remote add origin git@gitee.com:user/git_demo.git
PS D:\\git_demo> git remote -v
    origin  git@gitee.com:user/git_demo.git (fetch)
    origin  git@gitee.com:user/git_demo.git (push)

# ③ 首次推送，并关联上游分支
PS D:\\git_demo> git push -u origin master
    * [new branch]      master -> master
    branch 'master' set up to track 'origin/master'.
""", "step06_push.png")

# Step 7: pull 拉取协作
make_screenshot("拉取更新 pull", """\
# 场景：同事已向远程推送了新提交，你本地落后了

# ① 拉取并合并远程更新
PS D:\\git_demo> git pull
    Updating 36c3b18..fd79f7e
    Fast-forward
     README.md | 2 ++

# ② 拉取后本地自动合并，log 多出同事的提交
PS D:\\git_demo> git log --oneline
    fd79f7e docs: 协作者补充项目说明      ← 同事的提交
    36c3b18 feat: 新增登录功能
    4f26065 chore: 初始化项目

# 等价拆解：git pull = git fetch + git merge

# 冲突时：pull 会提示 CONFLICT，需手动编辑
# 文件解决冲突后：git add <文件> && git commit
""", "step07_pull.png")

print(f"\n所有截图已保存到 {OUT}/")
print("请打开 PNG 用画图工具添加红框标注后保存。")
print("标注要求：")
print("  step01: 红框标出 git --version 与 config 配置")
print("  step02: 红框标出 init/add/commit 三连")
print("  step03: 红框标出 工作区→暂存区→版本库 三区")
print("  step04: 红框标出 .gitignore 内容与 check-ignore 验证")
print("  step05: 红框标出 checkout -b / merge / branch -d")
print("  step06: 红框标出 remote add 与 push -u origin master")
print("  step07: 红框标出 pull 后的 Fast-forward 合并")