# 轻云连点器 V2.2

Windows 10 / 11 x64 单文件工具。把键鼠连点、按键替换、组合动作和录制回放放在同一张动作列表里。

[下载 Windows 版](https://github.com/v-49/qingyun-clicker/releases/download/v2.2.0/QingyunClicker-v2.2.exe) · [下载离线网页演示](https://github.com/v-49/qingyun-clicker/releases/download/v2.2.0/QingyunClicker-v2.2-Web.html) · [使用说明](docs/v2.2.md) · [更新记录与校验文件](https://github.com/v-49/qingyun-clicker/releases/tag/v2.2.0)

![轻云连点器 V2.2 的日常连点和游戏按键示例](docs/images/v2.2-main.png)

## 快速开始

1. 运行 `QingyunClicker-v2.2.exe`，确认 Windows 管理员权限提示。无需安装 Python 或 AutoHotkey。
2. 点“添加动作”，点“未设置按键”，按下键盘按键或鼠标按钮。连续输入可录入组合键，最后一次输入 1 秒后完成。
3. 选择“间隔”或“按住”。需要改键时点“绑定”，设置触发键、输出与执行方式。
4. 用底栏的“启动”或总启停快捷键控制当前组。新用户默认使用 F8，升级用户保留已保存的快捷键。

右上角的“？”提供七种操作示例。网页演示只模拟界面，配置和 Windows 版分开保存。

## 本次更新

- 定时按钮支持关机和黑屏。鼠标悬停时，图标变成上下箭头。滚动、上下拖动或点箭头切换，点击文字设置时间。再点倒计时可取消。
- 定时黑屏会停止动作和录制，启动 Windows 空白屏保。移动鼠标或按键即可返回。显示器可能仍然通电，连点不会自动重启。定时关机会请求 Windows 关机，请提前保存文档。
- 顶部显示当前组、自动动作数和绑定动作数。点击顶部组名可定位，点击组头可切换。每个动作有独立开关，误删后 10 秒内可撤销。
- 改进短间隔调度。若持续时长或组合间隔限制了重复速度，界面会提示理论最短周期。
- 重复启动会回到已有窗口。快捷键被占用时可以改键或重试。导入会先校验配置，底栏“…”可恢复上次替换前的副本。

## 动作与录制

| 操作 | 用法 |
|---|---|
| 间隔连点 | 间隔为两次按下之间的时间，范围 1–99999 ms。持续为每次保持时间，范围 0–99999 ms，默认 50 ms。 |
| 按住与绑定 | 持续按住、跟随按住、按住连发或短连发。可绑定鼠标侧键，设置组合间隔，或保留触发键原功能。 |
| 录制动作 | 3 秒准备后开始。F9 或总启停键结束，录制保存到当前组。点击名称可编辑、试放、撤销、重做或还原。 |
| 回放 | 支持单次、循环、指定次数和按住触发。轨迹加速可选 1×、2×、3×、5×，只加速没有按住按键的连续屏幕移动。 |
| 分组管理 | 拖动左侧六点手柄调整顺序。组头“…”提供重命名、复制、删除，底部“…”提供 JSON 导入、导出、恢复。 |

总开关只控制当前组。自动动作直接执行，绑定动作等待触发。切组时先停止旧组。不同输出可并行，争用同一按键或鼠标位置的动作会按顺序执行。停止时释放仍按下的按键。

录制期间请避开敏感输入。录制可区分屏幕坐标与相对移动。使用屏幕坐标回放时，请保持虚拟桌面范围与录制时一致。最终通过 Alt+Tab 返回软件并结束录制时，会自动剪去这次返回过程，可以还原原始时间线。详见[录制说明](docs/fullscreen-recording-plan.md)和[轨迹加速说明](docs/v2-release.md)。

## 升级与兼容性

首次启动优先复制 V2.1 已保存的动作组和快捷键，之后独立保存。旧版本的数据保留。若同时打开多个旧版窗口，请先将各窗口里要保留的配置分别导出。V2.2 支持导入原有版本 1 和版本 2 的配置。

V2.2 使用 Windows 原生前台输入。旧 AHK 配置转换前需要确认。依赖窗口定向输入时可继续使用 [V2.1](https://github.com/v-49/qingyun-clicker/releases/tag/v2.1.0)。部分应用可能过滤合成输入，请仅在允许自动化的环境中使用，切换应用前先停止。

配置保存在本机。首次启动会将内置运行库释放到 `%LOCALAPPDATA%\QingyunClicker\runtime`，后续启动校验并复用。在窗口空白处右键可打开缓存目录，或清理缓存并退出。清理缓存会保留动作配置。

## 从源码运行

在 Windows x64 上使用 Python 3.12。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe main.py
```

测试和打包可分别运行以下命令。

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\build_shell.ps1
.\.venv\Scripts\python.exe prototype/v22/build.py
```

生成文件位于 `dist`。Windows 打包脚本会在隔离目录检查单文件启动和缓存恢复。网页演示也可以直接打开 [prototype/v22/index.html](prototype/v22/index.html)。

[MIT License](LICENSE)
