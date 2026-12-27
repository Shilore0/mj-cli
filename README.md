# mj —— 命令行版蜘蛛侠与复联彩蛋

敲 `mj`（或 `MJ`）回车，终端里会掉下来一只透明的 Q 版蜘蛛侠：各 50% 的独立概率，
要么「倒挂」着从天花板垂下来，要么「耍帅」挂着蛛丝比心。

运行时使用 Python 3.8 及以上版本的标准库。建议使用支持 24 位真彩色的终端。

```console
$ mj
```

## 复联彩蛋

安装后直接运行 `doom`、`thor` 或 `steve`。每次播放结束都会恢复原来的终端画面。

| 毁灭博士 | 雷神 | 美国队长 |
|---|---|---|
| ![毁灭博士](docs/doom.gif) | ![雷神](docs/thor.gif) | ![美国队长](docs/steve.gif) |
| `doom`、`rdj`、`doomsday` | `thor` | `steve` |
| 毁灭博士、我即是毁灭、唐尼 | 雷神、喵喵锤、海总 | 美队、美国翘臀、桃总 |

`avengers`、`复联`、`复仇者集结` 每次从三个角色中随机选一个。中英文名字都是独立命令。
别名按录屏和角色关系整理，随机规则由本项目定义。原有 `mj` / `MJ` 仍只抽蜘蛛侠。

```sh
rdj
thor --theme light --size 36
steve --fps 18
avengers --repeat 3
复联 --pick-only
```

复联动画是从聊天录屏抠像修复的静音版本，默认每秒 24 帧。GIF 展示的是素材，
实际终端用真彩色半块字符播放。重定向时只打印命令名，`--force` 强制输出 ANSI。
如果已有同名工具，请看下方的独立目录安装示例。

## 长什么样

| 倒挂 | 耍帅 |
|---|---|
| ![倒挂](docs/preview-hang.png) | ![耍帅](docs/preview-pose.png) |

深色部分就是终端自己的背景——蜘蛛侠是「透明」的，只有像素落在终端底色上。
上面两张是 68 列最大档位的实际渲染结果（大终端才会用这一档）。

## 这个梗是什么

2026 年 7 月 29 日《蜘蛛侠：崭新之日》上映，8 月 1 日到 8 月 7 日抖音做了限时联动：
在**私信/群聊**里给好友发 `MJ`，屏幕会突然蹦出一只 Q 版蜘蛛侠——倒挂下来、比心、
朝你发射爱心。有说法认为还有「蜘蛛侠」「小蜘蛛」「彼得帕克」等关键词能触发不同动作。

`MJ` 是老粉的集体记忆：托比版的女友是玛丽·简（Mary Jane），荷兰弟版的女友是
米歇尔·琼斯（Michelle Jones），缩写都是 MJ。而《英雄无归》里奇异博士那道遗忘咒，
让全世界（包括 MJ）忘掉了彼得·帕克——于是「发一个 MJ 他就会来」这件事，
甜和虐是同时成立的。梗因此在评论区彻底跑偏：彩蛋本来只在私信生效，大家却在
任何视频下面刷 `MJ`，刷到最后平台紧急开了弹幕屏蔽。

这个项目把那个彩蛋搬到了终端里：不刷屏、不打扰别人，敲两个字母自己看。

## 安装

### Linux 源码安装

默认安装到 `/opt/mj-cli`，所有用户都能通过 `/usr/local/bin` 使用命令。
脚本在写入系统目录时调用 sudo，需要密码时由 sudo 在终端中提示。
已是 root 的用户可直接运行。脚本不安装 Python，也不会改写 Shell 配置。

```bash
git clone https://github.com/Shilore0/mj-cli.git
cd mj-cli
./install.sh
mj --where
doom
```

| 模式 | 安装命令 | 命令目录 | 原仓库 |
|---|---|---|---|
| 系统安装 | `./install.sh` | `/usr/local/bin` | 确认安装后可以删除 |
| 当前目录 | `./install.sh --current-dir` | `~/.local/bin` | 直接运行仓库代码，请保留原目录 |

系统副本包含程序、素材、安装与卸载脚本、更新脚本及其 Python 辅助程序。
它不包含 Git 历史、测试和构建缓存。请勿将个人文件放入系统副本，升级会整体替换该目录。
如发现 `/opt/mj-cli` 已存在且无法确认归本项目管理，脚本会停止。

当前目录模式也可写成 `--local`，不需要 sudo。请确保 `~/.local/bin` 在 PATH 中。
如需避开同名程序或为开发版指定单独目录，安装、更新和卸载时都要设置相同的 `MJ_BIN_DIR`。

```bash
export MJ_BIN_DIR="$HOME/.local/mj-dev/bin"
./install.sh --current-dir
"$MJ_BIN_DIR/doom"
./uninstall.sh --current-dir
```

安装脚本跳过命令目录里已有的同名文件和其他程序的链接。用 `type -a mj doom`
确认当前 Shell 会执行哪一份。未安装也可以在仓库运行 `python3 bin/mj`。
本页描述当前分支，已发布的历史包可能缺少部分命令。

### Windows

要求：Windows 10 / 11 + Python 3.8 以上（安装 Python 时勾选
"Add python.exe to PATH"）。

**1. 拿到源码**：`git clone https://github.com/Shilore0/mj-cli.git`，或从 Releases
下载 zip 解压。

**2. 在源码目录跑一次安装脚本**（不需要管理员权限）：

```powershell
cd C:\path\to\mj-cli
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

**3. 新开一个 PowerShell 或 cmd 窗口**（PATH 和 profile 都只对新进程生效），验证：

```powershell
mj --version
mj            # 静音
MJ            # 带音乐
```

脚本只改当前用户的两处，都能一键撤销（见「彻底删除」）：

| 动作 | 位置 |
|---|---|
| 把 `bin` 加进**当前用户**的 PATH | 用户环境变量 `Path` |
| 写一个 `mj` 函数，用来区分 `MJ` / `mj` | Windows PowerShell 5.1 与 PowerShell 7 的 profile，两处都写 |

Windows 上的几点差别：

- **声音**走系统自带的 `winsound`，不用装 ffplay / paplay；`mj --explain` 里会显示
  `player : winsound`。
- **控制台**：推荐 Windows Terminal；传统 conhost 也能用（程序会临时开启 ANSI 转义，
  退出时还原）。
- **`--window` 不支持**：那是 Linux 的 GTK 悬浮窗，会提示一句后走终端模式。
- **中文乱码**：直接看没问题；把输出接到管道（`|`）时 PowerShell 会用 GBK 解码 UTF-8，
  先执行一次 `[Console]::OutputEncoding = [Text.Encoding]::UTF8`。

### 纯命令行安装（打包版）

不碰网页，从下载到安装两条命令搞定（`latest` 链接永远指向最新发布版）：

Debian / Ubuntu / Mint：

```bash
curl -fsSL -o /tmp/mj-cli.deb \
  https://github.com/Shilore0/mj-cli/releases/latest/download/mj-cli-latest_all.deb
sudo dpkg -i /tmp/mj-cli.deb || sudo apt-get install -f
mj --version
```

Fedora / RHEL / Rocky / openEuler：

```bash
curl -fsSL -o /tmp/mj-cli.rpm \
  https://github.com/Shilore0/mj-cli/releases/latest/download/mj-cli-latest.noarch.rpm
sudo dnf install /tmp/mj-cli.rpm
mj --version
```

> 别用 `sudo dnf install <URL>` 直装：dnf 的 URL 下载路径在某些发行版（实测
> openEuler 24.03）会把文件下坏，报 `Can not load RPM file: ...`。
> 包本身没问题，先用 curl 落盘再装就稳了。

想装固定版本，把 `latest/download` 换成 `download/v版本号` 并用带版本号的文件名：

```bash
curl -fsSL -o /tmp/mj-cli.rpm \
  https://github.com/Shilore0/mj-cli/releases/download/v1.9/mj-cli-1.9-1.noarch.rpm
sudo dnf install /tmp/mj-cli.rpm
```

### deb / rpm

从 [Releases](https://github.com/Shilore0/mj-cli/releases) 下载，或用仓库里 `dist/` 的包：

```bash
sudo dpkg -i mj-cli_1.9-1_all.deb      # Debian / Ubuntu / Mint
sudo rpm -ivh mj-cli-1.9-1.noarch.rpm  # Fedora / RHEL / Rocky / openSUSE
```

装完 `/usr/bin/mj`、`/usr/bin/MJ` 都指向 `/usr/lib/mj-cli/bin/mj`，
程序与素材在 `/usr/lib/mj-cli/`，另有 man page（`man mj`）。

## 更新

### Linux 系统副本

删除源码仓库后也能直接运行下列脚本。检查更新需要 Git 和网络，无需 sudo。
更新时先在临时目录下载并检查新版，再通过 sudo 替换程序、脚本和命令链接。

```bash
/opt/mj-cli/update.sh --check
/opt/mj-cli/update.sh
mj --where
```

默认跟踪 `Shilore0/mj-cli` 的 `main` 分支。可用 `MJ_UPDATE_REMOTE` 指定可信的仓库地址，
用 `MJ_UPDATE_BRANCH` 指定分支。仅对本次调用生效。`--force` 会重新部署相同版本。
如需从现有副本恢复缺失的命令链接，执行 `/opt/mj-cli/install.sh`。

### Linux 当前目录

在 Git 仓库运行 `./update.sh --current-dir`，默认从 `origin/main` 快进更新并刷新用户链接。
`--check` 只检查。工作树有改动时请先提交或暂存。**`--force` 会丢弃本地修改和未推送的提交。**
ZIP 解压版可下载新源码后重新运行安装脚本。

### Windows

```powershell
powershell -ExecutionPolicy Bypass -File .\update.ps1 -Check
powershell -ExecutionPolicy Bypass -File .\update.ps1
```

### deb / rpm

使用包管理器安装新版，例如 `sudo dpkg -i 新包.deb` 或 `sudo rpm -Uvh 新包.rpm`。
包管理器维护 `/usr/lib/mj-cli` 和 `/usr/bin`，请勿用源码脚本更新或卸载这些包。

## 彻底删除

### 源码安装（Linux）

```bash
./uninstall.sh                 # 在仓库中自动识别
/opt/mj-cli/uninstall.sh       # 已删除原仓库时，从系统副本卸载
```

任选与现有安装对应的一条命令。

- 系统安装通过 sudo 移除 `/usr/local/bin` 中仍指向项目启动器的命令和别名，再删除带安装标记的 `/opt/mj-cli`。
- 当前目录安装仅移除指向该目录的命令链接，保留所有源码、素材和 Git 记录。
- 同时安装两份时，从仓库运行更新或卸载脚本优先操作该仓库的用户链接；从系统副本运行则操作系统安装。
  也可在仓库中用 `--system` 或 `--current-dir` 明确选择。
- 不会删除其他程序的链接或更改 Shell 配置。旧参数 `--purge` 仍可使用，行为与普通卸载相同。

如 Shell 仍缓存旧路径，运行 `hash -r`，再用 `type -a mj` 检查其他安装。

### 源码安装（Windows）

```powershell
cd C:\path\to\mj-cli
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1
```

它会把 `bin` 从**用户 PATH** 里移除，并删掉两个 PowerShell profile 里的 `mj` 函数块
（删完开新窗口验证）。之后直接删掉整个文件夹即可。

### deb / rpm

```bash
sudo dpkg -r mj-cli          # 连配置一起清：sudo dpkg --purge mj-cli
sudo rpm -e mj-cli
```

确认删干净：

```bash
command -v mj || echo 命令已移除
ls /usr/lib/mj-cli 2>/dev/null || echo 目录已删除
```

## 用法

```console
$ mj                 # 抽一次：50% 倒挂 / 50% 耍帅
$ MJ                 # 同上，大写也认
$ mj mjmjmj          # 连发：写了 3 个 mj，就连续播 3 次
$ mj mj mj           # 同上，分开写也算 3 次
$ mj --repeat 3      # 也是连播 3 次
$ mj hang            # 不看抽签结果，直接放「倒挂」
$ mj pose            # 直接放「耍帅」
$ mj --audio         # 小写 mj 默认静音，这样才出声
$ mj --no-audio      # 大写 MJ 默认有音乐，这样才安静
$ mj --size 50       # 限制精灵宽度（档位 18/26/36/50/68 列）
$ mj --theme light   # 浅色终端用这一版（预渲染时就分了两套）
$ mj --window        # 开一个真正透明的桌面悬浮窗（见下）
$ mj --list          # 看看有哪些彩蛋、多少帧、支持哪些尺寸
$ mj --pick-only     # 只抽签不播放，用来验证概率
$ mj --explain       # 打印抽到什么、有没有声音、用哪个素材
$ mj --where         # 打印装在哪：程序目录、启动器、素材、Python、音频后端
```

| 参数 | 说明 |
|---|---|
| `mj` 串（如 `mjmjmj`） | 连发，每个 `mj` 播一次（大小写都行，`MJMJ` = 2 次） |
| `hang` / `pose` | 指定彩蛋，跳过随机；写几次就播几次 |
| `--repeat N` / `-n N` | 把整串再重复 N 遍 |
| `--list` | 列出彩蛋、帧数、尺寸档位 |
| `--pick-only` | 只输出抽到的结果（脚本/测试友好） |
| `--explain` | 不播放，打印彩蛋、声音开关及理由、音轨与播放器等 |
| `--where` | 打印安装位置（排查「装到哪去了」用） |
| `--audio` / `--sound` | 强制出声（小写 `mj` 默认静音） |
| `--no-audio` | 强制静音（大写 `MJ` 默认有音乐） |
| `--size N` | 精灵宽度上限（字符列数） |
| `--theme dark\|light` | 按深色/浅色终端预渲染的版本，默认 `dark` |
| `--fps F` | 覆盖帧率，默认 30 |
| `--window` | 透明悬浮窗模式，失败自动退回终端 |
| `--opacity X` | 窗口模式整体不透明度（0–1） |
| `--seed N` | 固定随机种子，仅测试用 |
| `--force` | 输出被重定向时也照样渲染 |

被重定向（`mj | cat`）时不会往管道里塞几兆转义序列，只打印名字（连发时用 `、` 连起来）。

### 连发

跟抖音里发消息一样，**写几个 `mj` 就播几次**，每次独立抽签（可能连着两次都是「倒挂」）：

```console
$ mj mjmj        # 2 次
$ mj mjmjmj      # 3 次
$ mj MJ MJ       # 2 次，且带音乐（大写）
$ mj --repeat 5  # 5 次
```

`--pick-only` 连发时一行输出一次（`wc -l` 就是次数），`--explain` 会显示 `sends: N 次连发`。

## 声音：大小写决定

| 调用 | 默认 | 想反过来 |
|---|---|---|
| `mj`（小写） | 静音 | `mj --audio` |
| `MJ`（大写） | 带音乐 | `MJ --no-audio` |

两个名字指向同一份程序，程序只看**自己被叫什么名字**，不看参数。
所以你在公共终端、会上投屏的时候敲小写，自己玩的时候敲大写。
（Windows 上命令名不区分大小写，启动器 / profile 函数会把原始大小写通过 `MJ_AS`
传给程序，行为与 Linux 一致。）

音轨跟动画是写死绑定的，不会串：

| 彩蛋 | 音轨 | 来源 |
|---|---|---|
| 倒挂 `hang` | `hang.wav` | `蜘蛛侠-倒挂/3/output.mp4` 的音轨 |
| 耍帅 `pose` | `pose.wav` | `蜘蛛侠-耍帅/2/output.mp4` 的音轨 |

构建素材时会用 PCM 逐字节摘要校验「这个 wav 是不是这条源片的声音」，对不上直接报错，
防止以后换素材悄悄错配。`mj --explain` 可以随时查看当前抽到的彩蛋用的是哪条音轨。

### 声音排查

```sh
mj --doctor             # 只读检查 SSH 环境、播放器、Linux 音频设备和 WAV
mj hang --test-audio    # 在运行命令的机器上试播倒挂音轨
mj pose --audio         # 让本机播放动画和声音
```

Windows 优先使用系统自带的 `winsound`。外部播放器依次尝试 `pw-play`、`paplay`、
`aplay`、`ffplay`、`mpv`、`play`、`cvlc` 和 `afplay`。播放器启动失败或报错退出时，
只要动画还在播放，就尝试下一项并在结束后报告错误。声音失败不影响动画。
`MJ_AUDIO_CMD` 指向单个可执行程序，接收一个 WAV 路径参数。指定后只使用该程序。

`--doctor` 找不到播放器或音轨不可读时返回非零。`--test-audio` 失败也会返回非零。
播放器成功退出时，仍需检查设备连接、系统静音、音量以及默认输出。复联动画没有音轨。

### 无头服务器与 SSH

常规 SSH 会话中的 `MJ` 仍然尝试在服务器播放。在**有扬声器的客户端**安装 ffplay，
用支持二进制管道的 shell 运行下面的命令，将 `user@host` 替换为 SSH 目标。

```sh
ssh -T user@host '/usr/local/bin/mj hang --ssh-audio' | ffplay -nodisp -autoexit -loglevel error -probesize 32 -i -
```

当前目录安装用 `~/.local/bin/mj`，用包安装时把远端路径改成 `/usr/bin/mj`。把 `hang` 换成 `pose` 可播放另一段，
省略角色时随机抽取一次。服务器无需播放器或声卡。标准输出传 WAV，标准错误传 ANSI 动画。
使用 `-T` 保持两个流分离，勿加 `2>&1`。远端 shell 启动脚本也应避免向标准输出写欢迎语。
`-probesize 32` 可减少 ffplay 等待音频数据的时间，网络延迟仍可能影响同步。
此模式只支持单次终端播放，不支持连发、窗口模式或直接输出到 TTY。

## 两种播放模式

**终端模式（默认）**：用真彩色半块字符（`▀` / `▄`）把每两行像素压进一个字符格，
透明像素留空——终端底色直接透出来，这就是命令行里的「透明」。整段动画画在备用
屏幕上，退出时（包括 `Ctrl+C`）恢复原样，不弄脏你的 shell。

**透明悬浮窗（`--window`）**：调用 PyGObject 开一个无边框、置顶、鼠标穿透的
ARGB 窗口，ffmpeg 解码带 alpha 的 VP9 直接交给 cairo 合成，是逐像素真透明。
需要 `python3-gi`、`python3-gi-cairo`、`ffmpeg` 和一个带合成器的桌面；
Wayland 下窗口位置由合成器决定，可能不会正好居中。跑不起来会自动退回终端模式。

## 为什么不卡

帧不在运行时画。构建素材时就把每一帧渲染成了完整的 ANSI 字符串（含颜色），
`assets/terminal/*.bin` 里存的是 zlib 压缩后的文本。播放时每帧只做三件事：

1. `zlib.decompress` 解压一帧文本；
2. 按 `\n` 切开；
3. 每行前面拼一个光标定位转义，一次性写入 stdout。

实测（68 列最大档位）每帧 0.07–0.13 ms，CPU 基本为零；剩下的时间全在
`time.sleep` 里等 30 fps 的节拍，所以机器慢也不会掉帧。

尺寸是离散档位（18/26/36/50/68 列），运行时按终端大小挑一个放得下的最大档，
只做定位不做缩放——同一份字符串在任何屏幕上都是同一张图。

## 素材构建

两组源视频是 Side-by-Side Alpha（左半亮度遮罩、右半 RGB），放在 `source/`：

| 素材 | 源尺寸 | 时长 / 帧率 | Alpha 联合范围 | 裁剪结果 |
|---|---:|---:|---:|---|
| 倒挂 `source/hang/output.mp4` | 2144×2352 | 3.05s / 30fps | x=203..790, y=0..1587 | 638×1612+178+0 |
| 耍帅 `source/pose/output.mp4` | 2160×2336 | 3.01s / 30fps | x=0..1079, y=0..1569 | 1080×1594+0+0 |

```bash
python3 scripts/build_assets.py            # 全量构建
python3 scripts/build_assets.py --no-webm  # 跳过较慢的 VP9 透明编码
FFMPEG_PATH=/usr/bin/ffmpeg python3 scripts/build_assets.py
```

脚本会：计算整段遮罩的联合包围盒（外扩 24px）→ 用 `alphamerge` 合成 RGBA →
产出带 alpha 的 VP9 webm（窗口模式用）、48kHz wav（音效），以及每个彩蛋
5 档宽度 × 2 套主题的预渲染 ANSI 帧包。需要 ffmpeg，`ffprobe` 可选。

> 注意：VP9 的 alpha 是独立的一层，用 ffmpeg 读的时候必须显式加
> `-c:v libvpx-vp9`，否则拿到的是不透明画面。构建脚本和窗口模式都带了这个参数。

产物（`assets/`）：

| 文件 | 说明 |
|---|---|
| `spiderman-{hang,pose}.webm` | 带透明通道的 VP9，供窗口模式实时解码 |
| `{hang,pose}.wav` | 48kHz / 16bit 立体声音轨 |
| `terminal/{hang,pose}.bin` | 深色主题的预渲染 ANSI 帧包（≈2.2MB） |
| `terminal/{hang,pose}.light.bin` | 浅色主题版本 |
| `terminal/index.json` | 每帧的压缩偏移与长度、各档位尺寸 |
| `manifest.json` | 运行期清单 |

`assets/` 已随本目录一起提供，**不重新构建也能直接跑**。

## 目录结构

```text
mj-cli/
├─ bin/mj                     # 启动器（install.sh 软链到 PATH）
├─ mj/
│  ├─ cli.py                  # 参数解析与流程编排
│  ├─ manifest.py             # 素材清单、50/50 抽签
│  ├─ term.py                 # 终端播放（只解压 + 输出）
│  ├─ render_cells.py         # 构建期的像素→ANSI 渲染器
│  ├─ window.py               # 可选：透明悬浮窗
│  └─ audio.py                # 音效播放（paplay/pw-play/aplay/ffplay/mpv…）
├─ source/heroes/             # 复联透明 WebP 母版
├─ scripts/build_heroes.py    # 复联 GIF 与终端帧包
├─ scripts/build_assets.py    # 素材构建
├─ packaging/
│  ├─ build_packages.py       # 手写 deb / rpm 打包器（纯 Python）
│  ├─ smoke-test.sh           # 安装→校验→卸载自检脚本
│  └─ TESTING.md              # 打包与测试说明
├─ dist/                      # 打好的 deb / rpm
├─ source/{hang,pose}/        # Side-by-Side Alpha 源片
├─ assets/                    # 构建产物（已提供）
├─ docs/                      # README 预览图
├─ tests/                     # 运行、音频与安装流程测试
├─ bin/mj.cmd                 # Windows 启动器（cmd / PowerShell）
├─ scripts/linux_install.py    # 系统副本、当前目录及命令链接管理
├─ install.sh / uninstall.sh   # Linux 安装与卸载
├─ install.ps1 / uninstall.ps1 # Windows（改用户 PATH 与 profile）
├─ update.sh / update.ps1      # 更新脚本
├─ Makefile                   # make test / assets / package / smoke
├─ .github/workflows/         # CI（测试+打包+真装）与发版
└─ README.md / RELEASING.md / CONTRIBUTING.md / CHANGELOG.md / LICENSE / THIRD_PARTY_NOTICES.md
```

## 打包（维护者）

两个包内容一致（`all` / `noarch`），都装到 `/usr/lib/mj-cli/`，`/usr/bin` 下只放软链：

| 文件 | 适用 |
|---|---|
| `mj-cli_1.9-1_all.deb` | Debian / Ubuntu / Mint / Kali … |
| `mj-cli-1.9-1.noarch.rpm` | Fedora / RHEL / Rocky / Alma / openSUSE … |

打包器是手写的（`ar` + `tar` + `cpio` + RPM header），不需要 `dpkg-deb`、
`rpmbuild`、`fpm`，Windows 上也能出包：

```bash
python3 packaging/build_packages.py --verify   # 打两个 + 解开自检
python3 packaging/build_packages.py --deb      # 只打 deb
```

在真实 Linux 上跑完整的安装 / 校验 / 卸载：`bash packaging/smoke-test.sh`，
细节见 [packaging/TESTING.md](packaging/TESTING.md)；发版流程见
[RELEASING.md](RELEASING.md)（推 `v*` tag 会自动打包并发布到 Releases）。

## 测试与开发

```bash
make test        # 或 python3 -m unittest discover -s tests -v
make package     # 打 deb/rpm 并自检
make smoke       # 在 Linux 上装一遍、验一遍、卸掉
```

改了渲染逻辑（`mj/render_cells.py`）或换了源片，要跑 `make assets` 重建帧包，
否则包里的画面还是旧的。贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

测试覆盖：抽签分布（4000 次）、允许连击、尺寸档位是否放得下、帧包几何
（每帧行数/列宽）、深浅两套主题是否都构建了、渲染器对全透明/不透明帧的输出、
「小写静音 / 大写带音乐」的判定与参数优先级。

## 平台说明

- 终端模式 Linux / macOS / Windows 都能跑；Linux 与 Windows（PowerShell / Windows Terminal）
  已实测，macOS 未针对验收。
- Windows 上用系统自带的 `winsound` 播放音效；Linux / macOS 上挑 PATH 里的
  `pw-play` / `paplay` / `aplay` / `ffplay` / `mpv`，都没有就静音播放。
- macOS 的 Terminal.app 不支持 24 位色（可改用 iTerm2 / WezTerm / kitty）。
- 终端模式无法覆盖在其他窗口之上——它画在终端自己的屏幕缓冲区里。想要真正
  盖在桌面上的效果，用 `--window`。

## 素材与归属

复联动画来自聊天彩蛋录屏，经过抠像、补帧和特效修整，未包含原始聊天录屏或音轨。
具体改动见 [CONTRIBUTING.md](CONTRIBUTING.md)。这些素材的再分发授权尚未核实。

两组源视频取自 [MI-KUNs/CN-TikTok-MJ](https://github.com/MI-KUNs/CN-TikTok-MJ)
（Apache License 2.0），内容据称来自抖音官方彩蛋，上游未提供进一步权属证明。

抖音、Spider-Man 及相关名称、角色、声音和素材的权利归各自权利人所有。本项目为
非官方、非商业的技术演示，与字节跳动、抖音、Marvel 或 Sony 无隶属、授权或背书
关系。公开分发前请自行确认素材使用符合适用法律、平台规则和权利人要求。

完整说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## License

代码采用 [Apache License 2.0](LICENSE)。第三方素材同时受其来源、相关权利人及
适用法律约束，详见第三方声明。
