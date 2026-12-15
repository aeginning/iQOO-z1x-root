# 解锁 · Material You UI

## GitHub Actions 自动构建

1. 将完整源码（包括 app、c、assets、jniLibs）上传到仓库根目录。
2. 打开 **Actions → Build Android APK → Run workflow**；推送到 main/master 也会自动触发。
3. 成功后在运行记录底部 **Artifacts** 下载 `Unlock-MaterialYou-<run number>`。

## 签名策略

本仓库只公开源码，不保存或生成临时签名密钥。CI 产物为 **未签名 APK**（unsigned），用于构建验证和公开分发源码产物；Android 设备通常不能直接安装未签名 APK。若要发布可安装版本，应由发布者在可信环境使用自己的私有签名密钥签名，并且绝不能把私钥或密码提交到公开仓库。

## 构建环境

- JDK 17
- Android SDK Platform 30
- Android Build Tools 35.0.0
- Shizuku API 13.1.5（从 Maven Central 下载）
- R8/D8 8.9.35（从 Google Maven 下载）

## 注意

- 项目使用自定义 `build.sh`，不是 Gradle 工程。
- 编译成功不代表内置 payload 适用于所有设备/内核；请在目标设备验证。
