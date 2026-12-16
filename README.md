# 解锁 · Material You

面向 Android 设备的实验性解锁 / 临时 Root 辅助工具，采用 Material You 风格界面。项目当前处于开发与设备适配阶段，**不是通用 Root 方案，也不保证适用于所有 vivo / iQOO 设备或内核**。

> [!WARNING]
> Root、内核模块和底层调试操作可能导致设备重启、系统不稳定、数据丢失或无法启动。请只在自己拥有并有权管理的设备上使用。操作前备份重要数据，并确认自己具备恢复设备的能力。请勿在主力设备或重要数据环境中盲目尝试。

## 项目概览

- **项目名称：** 解锁 · Material You
- **仓库：** [aeginning/iQOO-z1x-root](https://github.com/aeginning/iQOO-z1x-root)
- **构建方式：** 自定义 Shell 构建脚本（非 Gradle 工程）
- **当前状态：** 实验性开发；设备兼容性和功能仍需逐机验证

应用界面包含设备 / Root 状态展示、无线调试辅助、内置 Shell 命令入口和操作日志等区域。界面出现某项功能不代表设备已经满足运行条件；请以应用实际检测结果和设备环境为准。

## 兼容性与限制

- 兼容性取决于设备型号、系统版本、内核版本、补丁状态以及所需管理器 / 服务。
- 当前界面提示的管理器支持范围为 **SukiSU Nova**；KernelSU 官方版、Magisk、APatch 等不能据此视为受支持。
- 项目资源中包含针对特定内核环境的组件。不要将某个机型或内核上的运行结果推断为其他设备也可用。
- 运行前请核对设备型号、完整内核版本和项目所需组件；未验证的设备应视为不兼容或未知。
- Root 状态可能是临时的，重启后不保证保留。

## 获取源码

直接下载仓库：

- [下载 main 分支 ZIP](https://github.com/aeginning/iQOO-z1x-root/archive/refs/heads/main.zip)
- [浏览仓库文件](https://github.com/aeginning/iQOO-z1x-root)

源码工程压缩包位于仓库根目录：`解锁-MaterialYou-GitHub-Actions构建工程.zip`。GitHub Actions 会在构建时解压其中的 `app/` 和 `c/` 目录。

## 使用 GitHub Actions 构建 APK

仓库已配置自动构建工作流：

1. 打开仓库的 **Actions** 页面。
2. 选择 **Build Android APK**。
3. 工作流支持手动触发；向 `main` 提交代码、向 `main` 发起 Pull Request，以及向 `main` 或 `feature/execution-scheme-picker` 推送代码时也会自动触发。
4. 打开对应的运行记录，等待 Build、Sign 和 Upload 步骤完成。
5. 在运行记录页面底部的 **Artifacts** 区域下载 APK。

[查看 Actions 构建记录](https://github.com/aeginning/iQOO-z1x-root/actions)

#详细的构建、签名和故障排查步骤见 [GitHub Actions 构建指南](docs/BUILD.md)。

## 签名 Secrets 配置

工作流使用仓库级 Actions Secrets 对 APK 进行签名。进入：

**Settings → Secrets and variables → Actions → Repository secrets**

添加以下四项：

| Secret 名称 | 内容 |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | 私有 JKS / keystore 文件的 Base64 编码 |
| `ANDROID_KEYSTORE_PASSWORD` | keystore 密码 |
| `ANDROID_KEY_ALIAS` | 密钥别名 |
| `ANDROID_KEY_PASSWORD` | 密钥密码 |

不要将 keystore、Base64 内容或密码提交到仓库、Issue、日志或聊天中。请在安全位置备份原始 keystore 和密码；丢失后通常无法用相同签名身份更新已安装的应用。公开仓库的 Fork / 外部 Pull Request 不应获得签名 Secrets。

## 构建环境

当前工作流使用以下工具链：

- Ubuntu GitHub-hosted runner
- JDK 17
- Android SDK Platform 30
- Android Build Tools 35.0.0
- Shizuku API 13.1.5
- R8 / D8 8.9.35

构建脚本为仓库根目录的 `build.sh`。脚本会下载 Shizuku AAR 和 R8 依赖，编译 Android 资源与 Java 源码，使用 D8 生成 DEX，并通过 zipalign 对 APK 对齐。

### 本地构建提示

本地构建需要预先安装 JDK 17、Android SDK Platform 30、Build Tools 35.0.0、`curl`、`unzip` 和 `zip`，并正确设置 `ANDROID_HOME` 或 `ANDROID_SDK_ROOT`。在仓库根目录执行：

```bash
chmod +x ./build.sh
./build.sh
```

构建脚本生成的是对齐后的**未签名 APK**：`out/Unlock-MaterialYou-unsigned.apk`。通过仓库 Actions 工作流并成功配置 Secrets 后，才会生成签名产物。

## 安全与隐私

- 仅在自己拥有或明确获授权的设备上使用。
- 不要运行来源不明的命令、模块、内核组件或第三方修改包。
- Root 权限会显著扩大应用和命令对系统的控制范围；执行 Shell 命令前先理解其作用。
- 不要在公开仓库中存放私钥、密码、设备个人数据或调试日志中的敏感信息。
- 使用者需自行评估设备兼容性、数据备份和恢复风险。

## 问题反馈

提交问题时，请尽量提供：

- 设备型号
- Android / Funtouch OS 或 OriginOS 版本
- 完整内核版本
- 使用的 APK 构建记录链接
- 脱敏后的错误日志与复现步骤

请勿上传密钥、密码、个人数据或包含敏感信息的完整调试日志。

[提交 Issue](https://github.com/aeginning/iQOO-z1x-root/issues)

## 许可证与致谢

当前仓库根目录未发现明确的 LICENSE 文件。**在维护者补充许可证前，请不要默认项目源码可以自由再分发、修改后发布或用于商业用途。** 项目中引用的第三方库和组件仍分别受其原有许可证约束。
