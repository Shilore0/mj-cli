# Changelog

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

## [Unreleased]

- Linux 默认用 sudo 安装到 `/opt/mj-cli`，保留独立安装、更新、卸载脚本。用 `--current-dir` 选择源码软链模式。
- 自动识别系统与当前目录安装。卸载只清理对应的链接和受管理的系统副本，保留源码及 Shell 配置。

- 新增 `mj --doctor`、`mj --test-audio` 和把 WAV 送到客户端的 `mj --ssh-audio`。
- 外部播放器失败时尝试下一个候选，显示故障原因，保留显式播放器设置。

- 新增毁灭博士、雷神和美队三套静音动画，以及 `doom`、`rdj`、`thor`、`steve`、`avengers` 和中文别名。
- 源码安装保留同名命令，卸载只清理本仓库的软链。

## [1.9] - 2026-11-12

### 新增

- Release 附加两个**固定文件名**的别名包（`mj-cli-latest_all.deb`、
  `mj-cli-latest.noarch.rpm`），`releases/latest/download/` 的链接从此永远指向最新版，
  README 里的纯命令行安装不用再跟着改版本号。
- README 新增「纯命令行安装（打包版）」小节：Debian 系与 RPM 系各一条从下载到安装的命令，
  附固定版本的下载写法。

## [1.8] - 2026-11-10

### 修复

- **rpm 事务检查失败：`Header SHA256 digest: BAD`**。签名头里的 SHA1(269)/SHA256(273)
  算错了对象——按 rpm 的约定它们只覆盖**主头**，而我算成了「主头 + 载荷」（那是 MD5(1004)
  的算法）。三个摘要现在都对得上。
- **`file /usr/bin 与 filesystem 包冲突`**。不再把 `/usr`、`/usr/bin`、`/usr/lib`、
  `/usr/share`、`/usr/share/man` 这些属于 `filesystem` 包的目录声明成自己的，
  只声明 `/usr/lib/mj-cli` 与 `/usr/share/doc/mj-cli`；文件与软链照常安装。
- 两个问题都补了自检断言（摘要必须匹配、系统目录不得出现在条目里）。

## [1.7] - 2026-11-10

### 新增

- **连发**：位置参数里每出现一次 `mj` 就播一次——`mj mjmjmj` 播 3 次，`mj mj mj` 也一样，
  `mj MJ MJ` 是 2 次且带音乐。每次独立抽签（允许连着两次同一个彩蛋）。
- `--repeat N` / `-n N`：把整串再重复 N 遍。
- `mj --pick-only mjmjmj` 一行输出一次（`wc -l` 即次数）；`mj --explain` 显示 `sends: N 次连发`；
  输出被重定向时用 `、` 把名字连起来。
- 连发时按需缓存已解码的帧包，重复同一个彩蛋不会重复解压。

## [1.6] - 2026-11-10

### 修复

- **rpm 装不上：`error: invalid signature tag Archivesize (1046)`**。
  手工写的 RPM 头少了 rpm 的「区域标签」（签名头 tag 62 / 主头 tag 63）和末尾 16 字节
  的 region trailer，于是 rpm 按老式自由格式解析、越界把主头的 1046 当成签名标签。
  现在两个头都按 rpmbuild 的布局写 region，并用真实的官方 rpm 逐字节核对过结构。
  顺带对齐细节：去掉已废弃的 `ARCHIVESIZE`、补 `HEADERI18NTABLE`、
  `FILEDIGESTALGO` 改为每个文件一条。
- 新增两条单元测试锁住 region 结构，避免以后再退化。

## [1.5] - 2026-11-09

### 新增

- `update.sh` / `update.ps1`：从 GitHub 一键更新。比较版本 → `git merge --ff-only` →
  重跑安装脚本；`--check` 只看不更，`--force` 丢弃本地改动硬更新；
  本地有未提交改动时拒绝执行，素材（`assets/`）更新时给出提示。
- README 的「更新」章节改成一键更新为主、手工 `git pull` 为辅。

## [1.4] - 2026-11-09

### 修复

- **蛛丝在小尺寸下消失**：以前是最近邻采样，1 像素宽的蛛丝（「倒挂」垂下来的那根线）
  在 18/26 列档位被整条跳过。现在改成盒式采样，并对细线保留最亮像素、对中性灰白的亮部
  做取亮处理，蛛丝在 18 / 26 / 36 / 50 / 68 档位都能看见；「耍帅」手上的蛛丝同理。
- 解码用的工作分辨率从 112 提到 320，避免细线在缩放阶段就被平均掉。

## [1.3] - 2026-11-09

### 新增

- `mj --where`：打印安装位置（程序目录、启动器、素材、Python、音频后端、PATH 里的 mj），
  排查「到底装到哪去了」用。

## [1.2] - 2026-11-09

### 修复

- `install.ps1` 只写入了 Windows PowerShell 5.1 的 profile，导致 PowerShell 7（`pwsh`）里
  敲 `MJ` 仍然没声音。现在 5.1 与 7 的 profile 都会写入，`uninstall.ps1` 也会两处都清理。

### 文档

- README 新增「安装 / 更新 / 彻底删除」三个完整章节，Windows 安装单独成节
  （含前置条件、脚本改了什么、常见差异）。

## [1.1] - 2026-11-09

### 新增

- Windows 支持：`bin/mj.cmd` 启动器，`install.ps1` / `uninstall.ps1`（改用户 PATH，
  不碰系统设置）。`cmd` 与 PowerShell 都能直接敲 `mj` / `MJ`。
- 音效新增 `winsound` 后端：Windows 自带，不需要外部播放器。
- 传统 conhost 自动打开 VT 转义（`mj/win_console.py`），否则会显示原始 ANSI 序列。
- 新增 `MJ_AS` 环境变量：启动器用它把「你实际敲的名字」传给程序，
  因为 Windows 会规范化命令名的大小写。

### 修复

- **画面上出现白色横线**：渲染行尾的透明格子前没有复位颜色，导致该行最后一个像素的
  背景色一路刷到行尾，形成横贯画面的浅色条带。现在行尾空白前也会发 `SGR 0`。
  （所有帧包已重建，见到白线的版本请升级。）

## [1.0] - 2026-11-09

首个正式版本。

### 新增

- 命令行工具 `mj`：每次运行独立掷硬币，各 50% 概率播放「倒挂」或「耍帅」的透明蜘蛛侠。
- 终端渲染：真彩色半块字符（`▀` / `▄`），透明像素留空，终端底色透出；
  备用屏幕播放，退出或 `Ctrl+C` 自动恢复。
- 预渲染 ANSI 帧包：帧在构建期就渲染并 zlib 压缩，运行期只解压 + 输出（0.07–0.13 ms/帧）。
- 5 档尺寸（18/26/36/50/68 列）× 深色/浅色两套主题，运行时按终端大小自动挑选。
- 声音跟随调用名大小写：`mj` 默认静音，`MJ` 默认带音乐；
  `--audio` / `--no-audio` 可反转，`--explain` 可查看判定理由。
- 音轨与动画一对一绑定，构建期用 PCM 摘要校验，防止素材错配。
- 可选 `--window`：GTK3 + cairo 的逐像素透明桌面悬浮窗，失败自动退回终端。
- 打包：纯 Python 手写的 deb / rpm 打包器（不依赖 dpkg-deb / rpmbuild），
  附打包自检与安装自检脚本。
- 素材构建脚本：从 Side-by-Side Alpha 源片重建透明 webm、wav 与 ANSI 帧包。

### 说明

- 依赖 Python ≥ 3.8，无第三方库。
- 素材来源于 [MI-KUNs/CN-TikTok-MJ](https://github.com/MI-KUNs/CN-TikTok-MJ)，
  权属与使用限制见 `THIRD_PARTY_NOTICES.md`。
