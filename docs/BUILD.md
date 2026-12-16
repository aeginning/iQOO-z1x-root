# GitHub Actions 构建指南

本文说明如何使用仓库内的 GitHub Actions 工作流构建并签名 APK。

## 手动构建

工作流文件：`.github/workflows/android-apk.yml`

- 支持 `workflow_dispatch` 手动触发。
- 向 `main` 发起 Pull Request 时自动触发。
- 推送到 `main` 或 `feature/execution-scheme-picker` 时自动触发。
- 在 Actions 页面选择 **Build Android APK → Run workflow** 可手动启动。

打开仓库的 **Actions → Build Android APK**，进入运行记录查看步骤和日志。

## 配置签名密钥

进入 **Settings → Secrets and variables → Actions → Repository secrets**，添加：

| 名称 | 值 |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | JKS / keystore 文件的 Base64 编码 |
| `ANDROID_KEYSTORE_PASSWORD` | keystore 密码 |
| `ANDROID_KEY_ALIAS` | 密钥别名 |
| `ANDROID_KEY_PASSWORD` | 密钥密码 |

不要将 keystore、Base64 内容或密码提交到 Git 仓库。请离线备份原始 keystore 和密码。签名密钥丢失后，通常无法使用相同应用签名身份发布可覆盖安装的更新。

工作流会从 Android SDK Build Tools 中定位 `apksigner`，签名后执行验证，再上传名为 `Unlock-MaterialYou-release-<run number>` 的 Artifact。

## 下载 APK

1. 打开 Actions 页面并选择成功的工作流运行记录。
2. 确认 Build、Sign、Upload 步骤均成功。
3. 在页面底部的 **Artifacts** 下载 `Unlock-MaterialYou-release-<run number>`。

Artifact 有保留期限，当前工作流设置为 30 天。

## 本地构建

需要 JDK 17、Android SDK Platform 30、Build Tools 35.0.0，以及 `curl`、`unzip`、`zip`。

在仓库根目录执行：

```bash
chmod +x ./build.sh
./build.sh
```

本地脚本生成 `out/Unlock-MaterialYou-unsigned.apk`。它不会自动使用 GitHub Secrets，也不会生成或保存签名密钥。

## 常见问题

### Sign APK 提示缺少 Secret

检查四个 Secret 是否都位于 **Repository secrets**，且名称完全一致。Secret 值保存后不会再次显示。

### 找不到 apksigner

确认工作流已使用仓库当前版本的 `.github/workflows/android-apk.yml`，且 Android Build Tools 安装步骤成功。

### APK 无法覆盖安装

覆盖安装要求新旧 APK 使用相同签名证书。不要随意重新生成 keystore；卸载旧应用可能导致应用数据丢失。
