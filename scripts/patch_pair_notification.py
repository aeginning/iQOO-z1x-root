from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path("app")
main = root / "src/com/unlock/tool/MainActivity.java"
manifest = root / "AndroidManifest.xml"
s = main.read_text(encoding="utf-8")

# Replace the old notification-listener pairing flow with an app-owned RemoteInput notification.
start = s.find("    private void grabPair() {")
end = s.find("    private void runCmd() {", start)
if start < 0 or end < 0:
    raise SystemExit("pairing method anchors not found")
replacement = r"""
    private static final String PAIR_PREFS = "wireless_pair";
    private static final String PAIR_CODE_KEY = "submitted_code";
    private static final int PAIR_NOTIFICATION_ID = 7106;
    private static final String PAIR_CHANNEL_ID = "wireless_pair_code";
    private volatile boolean mAdbRefreshRunning;

    private void grabPair() { startPairFlow(); }

    private void startPairFlow() {
        getSharedPreferences(PAIR_PREFS, MODE_PRIVATE).edit()
                .putString("pair_mode", "direct").remove(PAIR_CODE_KEY).apply();
        beginPairFlow();
    }

    private void beginPairFlow() {
        // Clear any code left by an earlier pairing attempt before showing a fresh input.
        getSharedPreferences(PAIR_PREFS, MODE_PRIVATE).edit().remove(PAIR_CODE_KEY).apply();
        android.app.NotificationManager oldNm = (android.app.NotificationManager)
                getSystemService(android.content.Context.NOTIFICATION_SERVICE);
        if (oldNm != null) {
            oldNm.cancel(PAIR_NOTIFICATION_ID);
            oldNm.cancel(7108);
            oldNm.cancel(7109);
        }
        say("开启无线调试后，点按系统设置中的“使用配对码配对设备”。");
        showPairCodeNotification();
        try {
            startActivity(new android.content.Intent("android.settings.APPLICATION_DEVELOPMENT_SETTINGS"));
        } catch (Throwable t) {
            try { startActivity(new android.content.Intent(android.provider.Settings.ACTION_SETTINGS)); }
            catch (Throwable ignored) { say("请手动进入设置中的开发者选项 → 无线调试"); }
        }
    }

    private void showPairCodeNotification() {
        if (android.os.Build.VERSION.SDK_INT >= 33 &&
                checkSelfPermission("android.permission.POST_NOTIFICATIONS") != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 7107);
            say("请允许本应用发送通知，之后即可在通知中输入配对码");
            return;
        }
        android.app.NotificationManager nm =
                (android.app.NotificationManager) getSystemService(android.content.Context.NOTIFICATION_SERVICE);
        if (android.os.Build.VERSION.SDK_INT >= 26) {
            nm.createNotificationChannel(new android.app.NotificationChannel(
                    PAIR_CHANNEL_ID, "无线调试配对", android.app.NotificationManager.IMPORTANCE_HIGH));
        }
        // Remove the previous notification and invalidate its RemoteInput PendingIntent.
        nm.cancel(PAIR_NOTIFICATION_ID);
        android.content.Intent receiver = new android.content.Intent(this, PairCodeReceiver.class);
        receiver.setAction("com.unlock.tool.SUBMIT_PAIR_CODE");
        int flags = android.app.PendingIntent.FLAG_UPDATE_CURRENT;
        if (android.os.Build.VERSION.SDK_INT >= 31) flags |= android.app.PendingIntent.FLAG_MUTABLE;
        int requestCode = (int) (System.currentTimeMillis() & 0x7fffffff);
        android.app.PendingIntent pending = android.app.PendingIntent.getBroadcast(this, requestCode, receiver, flags);
        android.app.RemoteInput input = new android.app.RemoteInput.Builder("pair_code")
                .setLabel("输入系统显示的 6 位配对码").build();
        android.app.Notification.Action action = new android.app.Notification.Action.Builder(
                android.graphics.drawable.Icon.createWithResource(this, R.mipmap.ic_launcher),
                "提交配对码", pending).addRemoteInput(input).build();
        android.app.Notification.Builder builder = android.os.Build.VERSION.SDK_INT >= 26
                ? new android.app.Notification.Builder(this, PAIR_CHANNEL_ID)
                : new android.app.Notification.Builder(this);
        builder.setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle("无线调试配对")
                .setContentText("打开系统的“使用配对码配对设备”，在此通知中输入六位配对码")
                .setCategory(android.app.Notification.CATEGORY_STATUS)
                .setOngoing(true).setAutoCancel(false).addAction(action);
        nm.notify(PAIR_NOTIFICATION_ID, builder.build());
        // Give the user enough time to switch back from Developer Options and submit the code.
        // Keep the notification bounded so an abandoned code does not remain indefinitely.
        final long notificationToken = System.currentTimeMillis();
        getSharedPreferences(PAIR_PREFS, MODE_PRIVATE).edit()
                .putLong("pair_notification_token", notificationToken).apply();
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
            android.content.SharedPreferences prefs = getSharedPreferences(PAIR_PREFS, MODE_PRIVATE);
            if (prefs.getLong("pair_notification_token", 0L) == notificationToken) {
                android.app.NotificationManager manager = (android.app.NotificationManager)
                        getSystemService(android.content.Context.NOTIFICATION_SERVICE);
                if (manager != null) manager.cancel(PAIR_NOTIFICATION_ID);
                prefs.edit().remove("pair_notification_token").apply();
            }
        }, 120_000L);
    }

    @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == 7107 && grantResults.length > 0 &&
                grantResults[0] == PackageManager.PERMISSION_GRANTED) showPairCodeNotification();
    }

    private void consumeSubmittedPairCode() {
        android.content.SharedPreferences prefs = getSharedPreferences(PAIR_PREFS, MODE_PRIVATE);
        String code = prefs.getString(PAIR_CODE_KEY, null);
        if (code == null) {
            refreshAdbShellConnection();
            return;
        }
        prefs.edit().remove(PAIR_CODE_KEY).apply();
        if (!code.matches("[0-9]{6}")) { say("配对码格式不正确，请输入系统显示的六位数字"); return; }
        say("已收到配对码，正在发现无线调试配对端口");
        doPair(code);
    }

    private void refreshAdbShellConnection() {
        if (mAdbRefreshRunning) return;
        mAdbRefreshRunning = true;
        new Thread(() -> {
            String endpoint = "";
            boolean ready = false;
            try {
                localAdbFile();
                String mdns = runPairCommand("/data/local/tmp/adb mdns services");
                String found = findMdnsEndpoint(mdns, "_adb-tls-connect._tcp");
                if (found != null) {
                    String connected = runAdbWithExitCode("/data/local/tmp/adb connect " + shellQuote(found));
                    if (adbCommandSucceeded(connected)) {
                        String identity = runAdbWithExitCode("/data/local/tmp/adb -s " +
                                shellQuote(found) + " shell id");
                        ready = adbCommandSucceeded(identity) && identity.contains("uid=2000");
                        if (ready) endpoint = found;
                    }
                }
            } catch (Throwable t) {
                say("恢复无线调试 Shell 通道失败：" + t);
            } finally {
                final String verifiedEndpoint = endpoint;
                final boolean verified = ready;
                mUI.post(() -> {
                    mAdbEndpoint = verifiedEndpoint;
                    mAdbShellReady = verified;
                    refreshExecutionSchemePicker();
                    refreshPermissionStatus();
                });
                mAdbRefreshRunning = false;
            }
        }, "adb-reconnect").start();
    }

    private String discoverMdnsEndpoint(String service) {
        String output = runPairCommand("/data/local/tmp/adb mdns services");
        if (output == null) return null;
        for (String line : output.split("\\r?\\n")) {
            if (!line.contains(service)) continue;
            java.util.regex.Matcher matcher = java.util.regex.Pattern
                    .compile("([0-9]{1,3}(?:\\.[0-9]{1,3}){3}):([0-9]{1,5})").matcher(line);
            String endpoint = null;
            while (matcher.find()) endpoint = matcher.group();
            if (endpoint != null) return endpoint;
        }
        return null;
    }

    private void postPairResultNotification(boolean success, String detail) {
        android.app.NotificationManager nm = (android.app.NotificationManager)
                getSystemService(android.content.Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        if (android.os.Build.VERSION.SDK_INT >= 26) {
            nm.createNotificationChannel(new android.app.NotificationChannel(
                    PAIR_CHANNEL_ID, "无线调试配对", android.app.NotificationManager.IMPORTANCE_HIGH));
        }
        android.app.Notification.Builder b = android.os.Build.VERSION.SDK_INT >= 26
                ? new android.app.Notification.Builder(this, PAIR_CHANNEL_ID)
                : new android.app.Notification.Builder(this);
        b.setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle(success ? "无线调试配对成功" : "无线调试配对未成功")
                .setContentText(detail == null || detail.trim().isEmpty()
                        ? (success ? "ADB 已确认配对成功" : "请打开应用查看配对诊断信息")
                        : detail.trim())
                .setStyle(new android.app.Notification.BigTextStyle().bigText(detail))
                .setAutoCancel(true)
                .setCategory(android.app.Notification.CATEGORY_STATUS);
        nm.notify(success ? 7108 : 7109, b.build());
    }

    private void configureAdbEnvironment(ProcessBuilder builder) throws Exception {
        File home = new File(getFilesDir(), "adb-home");
        File androidUserHome = new File(home, ".android");
        if (!androidUserHome.exists() && !androidUserHome.mkdirs())
            throw new Exception("无法创建 ADB 密钥目录");
        builder.environment().put("HOME", home.getAbsolutePath());
        builder.environment().put("ANDROID_USER_HOME", androidUserHome.getAbsolutePath());
    }

    private File localAdbFile() throws Exception {
        File dir = getFilesDir();
        if (dir == null) throw new Exception("无法访问应用私有目录");
        File adb = new File(dir, "adb");
        if (!adb.exists() || adb.length() == 0) copyAsset("adb", adb);
        if (!adb.setExecutable(true, true) && !adb.canExecute())
            throw new Exception("无法设置 ADB 可执行权限");
        return adb;
    }

    private String localAdbOut(String command) {
        StringBuilder out = new StringBuilder();
        try {
            File adb = localAdbFile();
            String localCommand = command.replace("/data/local/tmp/adb", shellQuote(adb.getAbsolutePath()));
            ProcessBuilder builder = new ProcessBuilder("/system/bin/sh", "-c", localCommand)
                    .redirectErrorStream(true);
            configureAdbEnvironment(builder);
            Process p = builder.start();
            java.io.BufferedReader r = new java.io.BufferedReader(
                    new java.io.InputStreamReader(p.getInputStream(), "UTF-8"));
            String line;
            while ((line = r.readLine()) != null) { out.append(line).append('\n'); say(line); }
            int rc = p.waitFor();
            out.append("__ADB_EXIT_CODE__:").append(rc).append('\n');
        } catch (Throwable t) {
            out.append("本机 ADB 直连执行失败：").append(t).append('\n');
            say("本机 ADB 直连执行失败：" + t);
        }
        return out.toString();
    }

    private String runPairCommand(String command) {
        return localAdbOut(command);
    }

    private String runAdbWithExitCode(String command) {
        String output = runPairCommand(command + "; _adb_rc=$?; printf '\\n__ADB_EXIT_CODE__:%s\\n' \"$_adb_rc\"");
        return output == null ? "ADB 无返回内容" : output;
    }

    private boolean adbCommandSucceeded(String output) {
        if (output == null) return false;
        java.util.regex.Matcher m = java.util.regex.Pattern
                .compile("(?m)^__ADB_EXIT_CODE__:(\\d+)\\s*$").matcher(output);
        if (!m.find() || !"0".equals(m.group(1))) return false;
        return true;
    }

    private void doPair(final String code) {
        mAdbShellReady = false;
        mAdbEndpoint = "";
        mUI.post(this::refreshExecutionSchemePicker);
        new Thread(() -> {
            String mode = getSharedPreferences(PAIR_PREFS, MODE_PRIVATE).getString("pair_mode", "shizuku");
            if ("direct".equals(mode)) {
                try { localAdbFile(); }
                catch (Throwable t) {
                    postPairResultNotification(false, "本机 ADB 初始化失败：" + t + "。可切换 Shizuku 方案重试。");
                    return;
                }
            } else if (!ensureLocalAdb()) {
                postPairResultNotification(false, "Shizuku 初始化失败。请启动 Shizuku 并确认已授权，或重新开始选择本机 ADB 直连。");
                return;
            }
            String mdns = runPairCommand("/data/local/tmp/adb mdns services");
            say("无线调试 mDNS 服务列表：" + mdns);
            String pairing = findMdnsEndpoint(mdns, "_adb-tls-pairing._tcp");
            if (pairing == null) {
                String diagnostic = "没有发现配对端口。请确认：1. 手机与本应用处于同一 Wi-Fi；2. 系统无线调试已开启；3. 已打开“使用配对码配对设备”页面并保持页面开启。mDNS 输出：" + mdns;
                say(diagnostic);
                postPairResultNotification(false, diagnostic);
                return;
            }
            say("发现配对服务：" + pairing);
            String out = runAdbWithExitCode("/data/local/tmp/adb pair " +
                    shellQuote(pairing) + " " + shellQuote(code));
            boolean exitOk = adbCommandSucceeded(out);
            boolean successText = out != null &&
                    (out.toLowerCase(java.util.Locale.ROOT).contains("successfully paired") ||
                     out.contains("已成功配对"));
            boolean paired = exitOk && successText;
            if (!paired) {
                String diagnostic = "配对命令未确认成功。端口：" + pairing + "；ADB 返回：" + out;
                say(diagnostic);
                postPairResultNotification(false, diagnostic);
                return;
            }
            say("ADB 已确认无线调试配对成功，正在建立 Shell 通道：" + pairing);
            String connect = findMdnsEndpoint(mdns, "_adb-tls-connect._tcp");
            if (connect == null) {
                mdns = runPairCommand("/data/local/tmp/adb mdns services");
                connect = findMdnsEndpoint(mdns, "_adb-tls-connect._tcp");
            }
            if (connect == null) {
                mAdbEndpoint = "";
                mAdbShellReady = false;
                mUI.post(this::refreshExecutionSchemePicker);
                postPairResultNotification(false, "配对成功，但没有发现无线调试连接服务；尚未建立 Shell 通道。请保持无线调试开启后重试。");
                return;
            }
            String conn = runAdbWithExitCode("/data/local/tmp/adb connect " + shellQuote(connect));
            boolean connected = adbCommandSucceeded(conn) &&
                    (conn.toLowerCase(java.util.Locale.ROOT).contains("connected") ||
                     conn.toLowerCase(java.util.Locale.ROOT).contains("already"));
            if (!connected) {
                mAdbEndpoint = "";
                mAdbShellReady = false;
                mUI.post(this::refreshExecutionSchemePicker);
                postPairResultNotification(false, "配对成功，但 ADB connect 未成功：" + conn);
                return;
            }
            String identity = runAdbWithExitCode("/data/local/tmp/adb -s " +
                    shellQuote(connect) + " shell id");
            mAdbEndpoint = connect;
            mAdbShellReady = adbCommandSucceeded(identity) && identity.contains("uid=2000");
            mUI.post(this::refreshExecutionSchemePicker);
            if (!mAdbShellReady) {
                postPairResultNotification(false, "ADB 已连接，但 Shell 身份验证未通过。返回：" + identity);
                return;
            }
            say("无线调试 Shell 已验证：" + identity);
            postPairResultNotification(true, "ADB Shell 通道已验证（uid=shell）。注意：这不是 Root 权限。");
            ((android.app.NotificationManager) getSystemService(android.content.Context.NOTIFICATION_SERVICE))
                    .cancel(PAIR_NOTIFICATION_ID);
        }, "wireless-pair").start();
    }

    private String findMdnsEndpoint(String output, String service) {
        if (output == null) return null;
        for (String line : output.split("\\r?\\n")) {
            if (!line.contains(service)) continue;
            String endpoint = null;
            // IPv4, including the port printed by adb mdns services.
            java.util.regex.Matcher ipv4 = java.util.regex.Pattern
                    .compile("((?:[0-9]{1,3}\\.){3}[0-9]{1,3}):([0-9]{1,5})")
                    .matcher(line);
            while (ipv4.find()) endpoint = ipv4.group();
            if (endpoint != null) return endpoint;
            // Bracketed IPv6 literals; retain a possible interface scope suffix.
            java.util.regex.Matcher ipv6 = java.util.regex.Pattern
                    .compile("(\\[[0-9A-Fa-f:]+(?:%[A-Za-z0-9_.-]+)?\\]):([0-9]{1,5})")
                    .matcher(line);
            while (ipv6.find()) endpoint = ipv6.group();
            if (endpoint != null) return endpoint;
            // Hostnames are accepted by adb connect as well.
            java.util.regex.Matcher host = java.util.regex.Pattern
                    .compile("([A-Za-z0-9._-]+\\.local):([0-9]{1,5})").matcher(line);
            while (host.find()) endpoint = host.group();
            if (endpoint != null) return endpoint;
        }
        return null;
    }

"""
s = s[:start] + replacement + s[end:]

# Pairing flow is consumed on return from the notification action.
anchor = "        refreshShader();\n        try { resumePairIfPending(); } catch (Throwable ignore) {}"
if anchor in s:
    s = s.replace(anchor, "        refreshShader();\n        try { consumeSubmittedPairCode(); } catch (Throwable ignore) {}", 1)
else:
    anchor = "        refreshShader();"
    if s.count(anchor) < 1: raise SystemExit("onResume anchor missing")
    # Replace only the occurrence in onResume.
    pos = s.find("    @Override protected void onResume()")
    i = s.find(anchor, pos)
    s = s[:i] + anchor + "\n        consumeSubmittedPairCode();" + s[i+len(anchor):]

# RemoteInput launches MainActivity with FLAG_ACTIVITY_SINGLE_TOP. If it is already
# visible, Android delivers onNewIntent rather than calling onResume again.
if "protected void onNewIntent(android.content.Intent intent)" not in s:
    resume_anchor = "    @Override protected void onResume()"
    if s.count(resume_anchor) != 1:
        raise SystemExit("onResume lifecycle anchor not found uniquely")
    on_new_intent = """    @Override protected void onNewIntent(android.content.Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        consumeSubmittedPairCode();
    }

"""
    s = s.replace(resume_anchor, on_new_intent + resume_anchor, 1)

# The project compiles against Android 30; use the Android 12 mutable flag value
# without referencing the API-31 constant in the compile-time SDK.
s = s.replace("android.app.PendingIntent.FLAG_MUTABLE", "(1 << 25)")

# Provide shell quoting helper because the base UI patch may rewrite root command handling.
if "private String shellQuote(String value)" not in s:
    run_anchor = "    private void runCmd() {"
    if s.count(run_anchor) != 1:
        raise SystemExit("runCmd insertion point not found")
    helper = """    private String shellQuote(String value) {
        if (value == null) return "''";
        return "'" + value.replace("'", "'\\\\''") + "'";
    }

"""
    s = s.replace(run_anchor, helper + run_anchor, 1)
# Remove all stale NotificationListenerService references.
s = re.sub(r"PairCodeListener\.[A-Za-z_][A-Za-z0-9_]*", "null", s)
s = re.sub(r'\s*try \{ resumePairIfPending\(\); \} catch \(Throwable ignore\) \{\}', '', s)
main.write_text(s, encoding="utf-8")

# Remove the old listener and register a private RemoteInput receiver.
# Use XML APIs here: patch_ui.py and branding both serialize this manifest,
# so exact-string insertion can silently miss Android permission declarations.
ANDROID_URI = "http://schemas.android.com/apk/res/android"
ANDROID = "{" + ANDROID_URI + "}"
ET.register_namespace("android", ANDROID_URI)
manifest_tree = ET.parse(manifest)
manifest_root = manifest_tree.getroot()
application = manifest_root.find("application")
if application is None:
    raise SystemExit("AndroidManifest.xml has no application element")

for child in list(application):
    component_name = child.get(ANDROID + "name", "")
    if child.tag == "service" and component_name == ".PairCodeListener":
        application.remove(child)
    elif child.tag == "receiver" and component_name == ".PairCodeReceiver":
        application.remove(child)

if not any(permission.get(ANDROID + "name") == "android.permission.POST_NOTIFICATIONS"
           for permission in manifest_root.findall("uses-permission")):
    ET.SubElement(manifest_root, "uses-permission", {
        ANDROID + "name": "android.permission.POST_NOTIFICATIONS"
    })

receiver = ET.SubElement(application, "receiver", {
    ANDROID + "name": ".PairCodeReceiver",
    ANDROID + "exported": "false",
})
intent_filter = ET.SubElement(receiver, "intent-filter")
ET.SubElement(intent_filter, "action", {
    ANDROID + "name": "com.unlock.tool.SUBMIT_PAIR_CODE"
})
ET.indent(manifest_tree, space="    ")
manifest_tree.write(manifest, encoding="utf-8", xml_declaration=True)

receiver_src = r'''package com.unlock.tool;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.app.RemoteInput;

public final class PairCodeReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context context, Intent intent) {
        if (intent == null) return;
        CharSequence value = RemoteInput.getResultsFromIntent(intent) == null ? null :
                RemoteInput.getResultsFromIntent(intent).getCharSequence("pair_code");
        if (value == null) return;
        String code = value.toString().trim();
        if (!code.matches("[0-9]{6}")) return;
        context.getSharedPreferences("wireless_pair", Context.MODE_PRIVATE)
                .edit().putString("submitted_code", code).apply();
        android.app.NotificationManager nm = (android.app.NotificationManager)
                context.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm != null) nm.cancel(7106);
        Intent launch = new Intent(context, MainActivity.class);
        launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        context.startActivity(launch);
    }
}
'''
(root / "src/com/unlock/tool/PairCodeReceiver.java").write_text(receiver_src, encoding="utf-8")
listener = root / "src/com/unlock/tool/PairCodeListener.java"
if listener.exists(): listener.unlink()

# Remove permission controls/help text from both wireless pairing and About pages.
s = main.read_text(encoding="utf-8")
s = re.sub(r'\s*TextView pairStatus = uiText\("首次使用请先授予本应用通知读取权限。"\s*,\s*11, TXT_DIM, false\);.*?pairing.addView\(notificationSettings, notificationLp\);', '', s, flags=re.S)
old_permission_row = """        addMenuRow(appPermissions, "▧", "通知读取", "用于自动读取无线调试配对码", "›", false, false,
                v -> {
                    try { startActivity(new android.content.Intent("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS")); }
                    catch (Throwable t) { toast("无法打开通知读取设置"); }
                });
"""
# Remove only the obsolete notification-listener settings row. Keep the
# newer app-notification-permission shortcut, which is required for the
# RemoteInput pairing-code notification on Android 13 and later.
if old_permission_row in s:
    s = s.replace(old_permission_row, "", 1)
# Avoid duplicate pair consumption when onNewIntent and onResume both fire
# for the same RemoteInput handoff.
pair_field = "    private volatile boolean mAdbRefreshRunning;"
if s.count(pair_field) != 1:
    raise SystemExit("Could not locate pairing refresh state field")
s = s.replace(pair_field, pair_field + "\n    private volatile boolean mPairingInProgress;", 1)

consume_start = s.find("    private void consumeSubmittedPairCode() {")
consume_end = s.find("    private void refreshAdbShellConnection()", consume_start)
if consume_start < 0 or consume_end < 0:
    raise SystemExit("Could not locate consumeSubmittedPairCode block")
consume_old = s[consume_start:consume_end]
consume_new = """    private void consumeSubmittedPairCode() {
        android.content.SharedPreferences prefs = getSharedPreferences(PAIR_PREFS, MODE_PRIVATE);
        String code = prefs.getString(PAIR_CODE_KEY, null);
        if (code == null) {
            if (!mPairingInProgress) refreshAdbShellConnection();
            return;
        }
        if (mPairingInProgress) {
            say("配对流程仍在进行，暂不启动第二个配对任务");
            return;
        }
        prefs.edit().remove(PAIR_CODE_KEY).apply();
        if (!code.matches("[0-9]{6}")) { say("配对码格式不正确，请输入系统显示的六位数字"); return; }
        say("已收到配对码，正在发现无线调试配对端口");
        doPair(code);
    }

"""
s = s[:consume_start] + consume_new + s[consume_end:]

# All early returns in doPair must clear the in-progress flag.
pair_start = s.find("    private void doPair(final String code) {")
pair_end = s.find("    private String findMdnsEndpoint", pair_start)
if pair_start < 0 or pair_end < 0:
    raise SystemExit("Could not locate doPair block")
pair_block = s[pair_start:pair_end]
pair_block = pair_block.replace(
    "    private void doPair(final String code) {\n        mAdbShellReady = false;",
    "    private void doPair(final String code) {\n        if (mPairingInProgress) return;\n        mPairingInProgress = true;\n        mAdbShellReady = false;",
    1
)
pair_block = pair_block.replace(
    "        new Thread(() -> {\n            String mode =",
    "        new Thread(() -> {\n            try {\n            String mode =",
    1
)
pair_block = pair_block.replace(
    '        }, "wireless-pair").start();\n    }\n\n',
    '            } finally {\n                mPairingInProgress = false;\n            }\n        }, "wireless-pair").start();\n    }\n\n',
    1
)
if "mPairingInProgress = false;" not in pair_block:
    raise SystemExit("Could not add doPair cleanup finally block")
s = s[:pair_start] + pair_block + s[pair_end:]

main.write_text(s, encoding="utf-8")

# Guard against regressions.
combined = main.read_text(encoding="utf-8") + manifest.read_text(encoding="utf-8")
for forbidden in ("PairCodeListener", "NotificationListenerService", "ACTION_NOTIFICATION_LISTENER_SETTINGS", "授予通知读取权限", "通知读取权限"):
    if forbidden in combined:
        lines = [line.strip() for line in combined.splitlines() if forbidden in line]
        raise SystemExit("legacy notification-listener reference remains: " + forbidden + " :: " + " | ".join(lines[:8]))
if "RemoteInput.Builder" not in combined or not (root / "src/com/unlock/tool/PairCodeReceiver.java").exists():
    raise SystemExit("RemoteInput notification implementation missing")
check_root = ET.parse(manifest).getroot()
permission_names = [item.get(ANDROID + "name") for item in check_root.findall("uses-permission")]
app_node = check_root.find("application")
receiver_nodes = [item for item in app_node.findall("receiver")
                  if item.get(ANDROID + "name") == ".PairCodeReceiver"] if app_node is not None else []
if "android.permission.POST_NOTIFICATIONS" not in permission_names:
    raise SystemExit("POST_NOTIFICATIONS permission missing from final manifest")
if len(receiver_nodes) != 1 or receiver_nodes[0].get(ANDROID + "exported") != "false":
    raise SystemExit("PairCodeReceiver manifest registration is missing or ambiguous")
patched_main = main.read_text(encoding="utf-8")
if "private volatile boolean mPairingInProgress;" not in patched_main:
    raise SystemExit("Pairing concurrency guard is missing")
if "if (!mPairingInProgress) refreshAdbShellConnection();" not in patched_main:
    raise SystemExit("Pair reconnect guard is missing")
print("RemoteInput pairing notification patch applied; POST_NOTIFICATIONS verified.")
