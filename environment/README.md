# TTIHP27a 仿真环境

这套脚本在本地用 ngspice 运行 IHP SG13CMOS5L 晶体管级仿真。第一次配置会自动准备镜像、下载模型、编译 Verilog-A，并用一个 NMOS 和一个 PMOS 验证工作点。随后的仿真可以离线运行。

## 快速开始

先确认当前分支包含本目录，再从仓库根目录运行脚本。启动 Docker 或 Podman 后，执行一条命令。

```bash
bash environment/setup.sh
```

如果请 AI 帮忙，可以把下面这段话和本分支的链接一起发给能操作本地终端的 AI。

> 请读取 `simulation-environment` 分支的 `AGENTS.md` 和 `environment/README.md`。检查我的本机环境，保留现有工作，配置仿真并运行示例。告诉我实际使用的版本、两路电流和结果位置。不要上传文件。

**准备条件**　使用 Bash、Git 2.35 或更高版本、`realpath` 和可用的容器引擎。macOS 可使用 Docker Desktop，Linux 可使用 Docker 或 Podman，Windows 建议使用 WSL2，在 Linux 文件系统内检出仓库以保留符号链接。脚本优先使用运行中的 Docker。要指定引擎，可以执行 `CONTAINER_ENGINE=podman bash environment/setup.sh`，后续运行也可加同样的前缀。

首次下载需要联网。请预留镜像所需的磁盘空间，已验证的 ARM64 镜像在本机约为 16 GB。已有匹配的镜像和模型会直接复用。脚本不安装系统软件。

## 如何判断配置成功

看到 `MOS reference currents OK` 和 `Setup complete.` 表示示例通过。打开 `results/environment/example/ngspice.log` 可查看本次仿真输出。

[示例网表](example.spice) 使用 TT 工艺角、27 °C、W = 2 µm、L = 1 µm。两个器件的 gate 与 source、drain 与 source 之间的电压幅值均为 0.60 V，衬底分别接自己的 source。

| 电流幅值 | 参考仿真结果 |
| --- | ---: |
| NMOS `id_n_a` | 40.5519 µA |
| PMOS `id_p_a` | 5.54145 µA |

脚本允许每路电流与参考值相差 1% 以内。这个范围只用于发现环境配置错误，不代表工艺偏差或设计指标。

## 复现自己的仿真

重复运行示例只需执行 `bash environment/run.sh`。其他测试使用仓库内的 ngspice 网表。假设你的测试目录是 `ota/`，可按需选择其中一条命令。

```bash
bash environment/run.sh ota/ac.spice
bash environment/run.sh ota/ac.spice ota/plot_ac.py
```

第一条只运行网表。第二条在同一个容器中接着运行 Python 脚本。请把网表、它引用的子电路和可选的 Python 脚本放在同一目录内。网表可用 `.include` 引用同目录文件。请用相对路径输出数据和图，Python 画图时用 `savefig` 保存。

上述例子的日志保存在 `results/ota/ac/ngspice.log`。这个目录也是程序的工作目录。重跑会覆盖同名输出。网表目录和 PDK 在仿真时以只读方式挂载，容器退出后不会保留 `/tmp` 中的文件。检查日志和具体测量值，示例通过只说明基础环境可用。

## 工具和工艺版本

[versions.env](versions.env) 固定 JKU IIC-OSIC-TOOLS 2026.12 的多架构镜像、ngspice 47 和 Tiny Tapeout 的 IHP-Open-PDK 提交 `04d45a1`。SG13CMOS5L 通过符号链接复用 SG13G2 的部分模型源码，所以 `pdk/04d45a1/` 下有两个工艺目录，实际选用的是 `ihp-sg13cmos5l`。

本环境只下载电路仿真所需的模型，不提供完整的版图工具配置。当前 [TTIHP27a 整片仓库](https://github.com/TinyTapeout/tinytapeout-ihp-27a) 固定在 `04d45a1`，本地仿真沿用这个版本。[项目模板的预检](https://github.com/TinyTapeout/tt-gds-action/blob/ttihp27a/precheck/action.yml#L46-L47) 使用 `e73adb4`，[整片仓库的提交检查](https://github.com/TinyTapeout/tinytapeout-ihp-27a/blob/main/.github/workflows/project_submission.yaml#L38-L51) 则使用整片构建的 PDK。正式提交时以该批次当时的官方流程为准。

## 常见问题

- **找不到容器引擎**　先确认 `docker info` 或 `podman info` 能正常运行。Docker Desktop 的命令行工具也可以放在 `~/.docker/bin`。
- **找不到模型**　确认安装过程未中断、项目目录允许容器访问并保留符号链接。重新运行 `bash environment/setup.sh`，查看第一个报错。
- **换电脑**　只传源文件。在新电脑上重新配置，不要复制编译好的 OSDI 文件，也不要把 `pdk/` 和 `results/` 提交到 Git。

已在 Apple Silicon Mac 和 Docker Desktop 上验证。其他平台和 Podman 尚未实机验证。
