# 解锁 · Material You UI

## GitHub Actions 自动构建

1. 将改版源码 ZIP 解压，把其中全部文件和文件夹上传到仓库根目录（不要把 ZIP 本身放在仓库里）。
2. 确认仓库根目录同时存在 `app/`、`c/`、`build.sh` 和 `.github/workflows/android-apk.yml`。
3. 打开仓库的 **Actions** 标签页，选择 **Build Android APK**，点击 **Run workflow**；push 到 main/master 也会自动触发。
4. 构建成功后，在运行记录底部 **Artifacts** 下载 APK。

## 签名

不配置 Secrets 时会用临时 CI 密钥签名，适合测试安装；不同运行产生的签名不同，不能作为无缝升级版本。

如需长期更新，请在 Settings → Secrets and variables → Actions 添加：
- KEYSTORE_BASE64：JKS 文件 Base64
- KEYSTORE_PASSWORD：keystore 密码
- KEY_ALIAS：别名
- KEY_PASSWORD：密钥密码

不要提交 keystore 或密码到仓库。

## 依赖与限制

构建使用 JDK 17、Android SDK Platform 30、Build Tools 35.0.0；Shizuku 13.1.5 和 R8/D8 8.9.35 由脚本下载。
该项目是自定义 aapt2/javac/D8 构建，不是 Gradle 工程。编译成功不代表 payload 适用于所有机型；请在目标设备验证功能。
