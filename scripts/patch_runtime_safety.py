#!/usr/bin/env python3
"""Apply guarded lifecycle, kernel-routing, command, and process-safety fixes."""
from pathlib import Path

main = Path("app/src/com/unlock/tool/MainActivity.java")
if not main.is_file():
    raise SystemExit(f"MainActivity not found: {main}")
s = main.read_text(encoding="utf-8")

# Activity lifecycle calls must invoke the superclass first.
resume_old = """    @Override protected void onResume() {
        refreshPermissionStatus();
        super.onResume();"""
resume_new = """    @Override protected void onResume() {
        super.onResume();
        refreshPermissionStatus();"""
if s.count(resume_old) != 1:
    raise SystemExit(f"Expected one onResume ordering issue, found {s.count(resume_old)}")
s = s.replace(resume_old, resume_new, 1)

# K40S and K30 Pro intentionally have no matching .ko file; use their
# documented rootd channel rather than constructing a path ending in /null.
route_old = """            if (isLmi) {
                say("K30 Pro：暂无匹配 ko，本次只做临时 root（命令行通道）");
                sh("/data/local/tmp/k40/gl12v5 rootd");
            } else {
                say("加载模块: " + koName);
                sh("/data/local/tmp/k40/gl12v5 sukisu /data/local/tmp/k40/" + koName + " /data/local/tmp/k40/ksu-setup.sh");
            }"""
route_new = """            if (koName == null) {
                if (isLmi) {
                    say("K30 Pro：暂无匹配 ko，本次只做临时 root（命令行通道）");
                } else {
                    say("K40S：当前内核没有 CRC 匹配的 ko，使用 rootd 命令通道");
                }
                sh("/data/local/tmp/k40/gl12v5 rootd");
            } else {
                say("加载模块: " + koName);
                sh("/data/local/tmp/k40/gl12v5 sukisu /data/local/tmp/k40/" + koName + " /data/local/tmp/k40/ksu-setup.sh");
            }"""
if s.count(route_old) != 1:
    raise SystemExit(f"Expected one kernel route block, found {s.count(route_old)}")
s = s.replace(route_old, route_new, 1)

# Avoid chmod attempts against ksu-setup.sh on variants that do not ship it.
chmod_old = '            cmd.append("chmod 777 /data/local/tmp/k40/gl12v5 /data/local/tmp/k40/ksu-setup.sh; id");'
chmod_new = """            cmd.append("chmod 777 /data/local/tmp/k40/gl12v5");
            if (koName != null) {
                cmd.append(" /data/local/tmp/k40/").append(koName)
                   .append(" /data/local/tmp/k40/ksu-setup.sh");
            }
            cmd.append("; id");"""
if s.count(chmod_old) != 1:
    raise SystemExit(f"Expected one conditional chmod target, found {s.count(chmod_old)}")
s = s.replace(chmod_old, chmod_new, 1)

# A unique completion marker prevents stale rootout data from being reported
# as the current command's output. Never automatically execute a timed-out
# root command a second time because it may still be running in rootd.
root_old = '''                if (useRoot) {
                    /* 走 rootd 通道：rootcmd.sh -> rootout */
                    sh("printf '%s' " + shellQuote(c) + " > /data/local/tmp/rootcmd.sh");
                    Thread.sleep(1200);
                    String out = shOut("cat /data/local/tmp/rootout 2>/dev/null");
                    if (out == null || out.trim().isEmpty()) {
                        say("(root 通道无输出，可能 rootd 未运行或本轮是 sukisu 模式)");
                        say("回退到 shell 执行：");
                        sh(c);
                    } else {
                        for (String l : out.split("\\n")) if (!l.trim().isEmpty()) say("  " + l);
                    }
                } else {'''
root_new = '''                if (useRoot) {
                    String requestId = Long.toHexString(android.os.SystemClock.elapsedRealtimeNanos());
                    String completion = "__ROOT_CMD_DONE_" + requestId + "__";
                    String script = c + "\\nprintf '\\\\n" + completion + "\\\\n'\\n";
                    sh("rm -f /data/local/tmp/rootout /data/local/tmp/rootcmd.run; printf '%s' "
                            + shellQuote(script) + " > /data/local/tmp/rootcmd.sh");
                    String out = "";
                    boolean completed = false;
                    for (int attempt = 0; attempt < 100; attempt++) {
                        Thread.sleep(200);
                        out = shOut("cat /data/local/tmp/rootout 2>/dev/null");
                        if (out != null && out.contains(completion)) {
                            completed = true;
                            break;
                        }
                    }
                    if (!completed) {
                        say("Root 命令等待超时：未收到本次执行完成标记；为避免重复执行，没有自动重跑命令。请检查 rootd 状态和日志。");
                    } else {
                        out = out.substring(0, out.indexOf(completion));
                        for (String l : out.split("\\n")) if (!l.trim().isEmpty()) say("  " + l);
                    }
                } else {'''
if s.count(root_old) != 1:
    raise SystemExit(f"Expected one root command block, found {s.count(root_old)}")
s = s.replace(root_old, root_new, 1)

# ADB child processes can otherwise leave the pairing UI in a permanent
# "working" state. Use exitValue polling so this remains compatible with
# minSdk 24 (Process.waitFor(timeout, ...) is not available on every target).
adb_anchor = "    private String adbExec(String... args) {"
adb_timeout_helper = """    private void enforceAdbTimeout(final Process process, final long timeoutMillis, final String taskName) {
        Thread watchdog = new Thread(() -> {
            long deadline = android.os.SystemClock.elapsedRealtime() + timeoutMillis;
            while (android.os.SystemClock.elapsedRealtime() < deadline) {
                try {
                    process.exitValue();
                    return;
                } catch (IllegalThreadStateException stillRunning) {
                    try { Thread.sleep(250L); }
                    catch (InterruptedException interrupted) {
                        Thread.currentThread().interrupt();
                        return;
                    }
                }
            }
            try {
                process.exitValue();
            } catch (IllegalThreadStateException stillRunning) {
                say(taskName + " 执行超时，正在终止 ADB 进程");
                process.destroy();
            }
        }, "adb-timeout");
        watchdog.setDaemon(true);
        watchdog.start();
    }

"""
if s.count(adb_anchor) != 1:
    raise SystemExit("Could not locate adbExec for process timeout helper")
s = s.replace(adb_anchor, adb_timeout_helper + adb_anchor, 1)
adb_start = """            Process process = builder.start();
            try (java.io.BufferedReader reader"""
if s.count(adb_start) != 1:
    raise SystemExit("Could not locate adbExec process start")
s = s.replace(adb_start, """            Process process = builder.start();
            enforceAdbTimeout(process, 45_000L, "ADB");
            try (java.io.BufferedReader reader""", 1)
local_start = """            Process p = builder.start();
            java.io.BufferedReader r"""
if s.count(local_start) != 1:
    raise SystemExit("Could not locate localAdbOut process start")
s = s.replace(local_start, """            Process p = builder.start();
            enforceAdbTimeout(p, 45_000L, "本机 ADB");
            java.io.BufferedReader r""", 1)

# Postconditions: stop rather than silently leaving a half-applied patch.
checks = (
    "if (koName == null) {",
    'String completion = "__ROOT_CMD_DONE_" + requestId + "__";',
    "enforceAdbTimeout(process, 45_000L, \\"ADB\\");",
    "enforceAdbTimeout(p, 45_000L, \\"本机 ADB\\");",
    "super.onResume();\\n        refreshPermissionStatus();",
)
for check in checks:
    if check not in s:
        raise SystemExit("Runtime safety patch postcondition failed: " + check)
main.write_text(s, encoding="utf-8")
print("Runtime safety fixes applied: K40S routing, command freshness, ADB timeouts, lifecycle order.")
