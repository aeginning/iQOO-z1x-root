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
                    String out = runRootCommand(c);
                    if (out == null || out.trim().isEmpty()) {
                        say("Root 命令没有返回输出");
                    } else {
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


# Keep terminal output bounded and rotate the persistent log before it grows
# without limit. Serializing say() also prevents overlapping append writes.
say_signature = "    private void say(String s) {"
if s.count(say_signature) != 1:
    raise SystemExit("Could not locate say() for log hardening")
s = s.replace(say_signature, "    private synchronized void say(String s) {", 1)

log_anchor = """            if (mLogFile != null) {
                SimpleDateFormat f = new SimpleDateFormat("HH:mm:ss", Locale.US);"""
log_replacement = """            if (mLogFile != null) {
                if (mLogFile.length() > 1024L * 1024L) {
                    File rotated = new File(mLogFile.getParentFile(), "unlock.log.1");
                    if (rotated.exists() && !rotated.delete()) {
                        try (FileOutputStream truncate = new FileOutputStream(mLogFile, false)) { }
                    } else if (!mLogFile.renameTo(rotated)) {
                        try (FileOutputStream truncate = new FileOutputStream(mLogFile, false)) { }
                    }
                }
                SimpleDateFormat f = new SimpleDateFormat("HH:mm:ss", Locale.US);"""
if s.count(log_anchor) != 1:
    raise SystemExit("Could not locate log file append block")
s = s.replace(log_anchor, log_replacement, 1)

buffer_anchor = """            mBuf.append(s).append('\\n');
            if (mLog != null) mLog.setText(mBuf.toString());"""
buffer_replacement = """            mBuf.append(s).append('\\n');
            if (mBuf.length() > 128 * 1024) {
                int trimStart = mBuf.length() - 96 * 1024;
                int newline = mBuf.indexOf("\\n", trimStart);
                if (newline >= 0) mBuf.delete(0, newline + 1);
            }
            if (mLog != null) mLog.setText(mBuf.toString());"""
if s.count(buffer_anchor) != 1:
    raise SystemExit("Could not locate in-memory log buffer append")
s = s.replace(buffer_anchor, buffer_replacement, 1)


# The app UID is the identity SukiSU can prompt and allowlist. The older
# rootd queue remains the fallback for temporary-root variants with no su.
root_helpers = r"""    private String runRootDaemonCommand(String command) throws Exception {
        String requestId = Long.toHexString(android.os.SystemClock.elapsedRealtimeNanos());
        String completion = "__ROOT_CMD_DONE_" + requestId + "__";
        String script = command + "\n" + "printf '\\n" + completion + "\\n'\n";
        String enqueue = shOut("rm -f /data/local/tmp/rootout /data/local/tmp/rootcmd.run; printf '%s' "
                + shellQuote(script) + " > /data/local/tmp/rootcmd.sh; echo __ROOT_QUEUE_SUBMITTED__$?");
        if (enqueue == null || !enqueue.contains("__ROOT_QUEUE_SUBMITTED__0")) {
            throw new java.io.IOException("无法向临时 rootd 通道提交命令：" + enqueue);
        }
        String poll = "i=0; while [ $i -lt 25 ]; do "
                + "if grep -Fq " + shellQuote(completion)
                + " /data/local/tmp/rootout 2>/dev/null; then "
                + "cat /data/local/tmp/rootout; exit 0; fi; "
                + "i=$((i+1)); sleep 1; done; echo __ROOT_QUEUE_TIMEOUT__";
        String result = shOut(poll);
        if (result == null || !result.contains(completion)) {
            throw new java.io.IOException("临时 rootd 命令等待超时；未检测到本次完成标记：" + result);
        }
        return result.substring(0, result.indexOf(completion));
    }

    private String runRootCommand(String command) throws Exception {
        final Process process;
        try {
            process = new ProcessBuilder("su", "-c", command)
                    .redirectErrorStream(true).start();
        } catch (java.io.IOException noSuBinary) {
            say("当前系统没有可启动的 su 入口，尝试临时 rootd 命令通道");
            return runRootDaemonCommand(command);
        }

        enforceAdbTimeout(process, 60_000L, "Root Shell");
        StringBuilder output = new StringBuilder();
        try (java.io.BufferedReader reader = new java.io.BufferedReader(
                new java.io.InputStreamReader(process.getInputStream(), "UTF-8"))) {
            String line;
            while ((line = reader.readLine()) != null) {
                output.append(line).append('\n');
                say(line);
            }
        }
        int exitCode = process.waitFor();
        if (exitCode != 0) {
            output.insert(0, "[su exit code=" + exitCode + "]\n");
            say("SukiSU su 命令退出码：" + exitCode);
        }
        return output.toString();
    }
"""

root_anchor = "    private void runCmd() {"
if s.count(root_anchor) != 1:
    raise SystemExit("Could not locate runCmd for root command helpers")
s = s.replace(root_anchor, root_helpers + root_anchor, 1)

# Prevent concurrent terminal requests from overwriting the rootd command file.
if "private volatile boolean mCommandRunning;" not in s:
    run_anchor = "    private void runCmd() {"
    if s.count(run_anchor) != 1:
        raise SystemExit("Could not locate runCmd for concurrency guard")
    s = s.replace(run_anchor, "    private volatile boolean mCommandRunning;\n\n" + run_anchor, 1)
run_header = """    private void runCmd() {
        final String c = mCmd.getText().toString().trim();"""
run_header_new = """    private void runCmd() {
        if (mCommandRunning) { say("上一条命令仍在执行，请稍候"); return; }
        final String c = mCmd.getText().toString().trim();"""
if s.count(run_header) != 1:
    raise SystemExit("Could not locate runCmd header")
s = s.replace(run_header, run_header_new, 1)
run_start = """        final boolean useRoot = mRootSw != null && mRootSw.isChecked();
        new Thread(() -> {"""
run_start_new = """        final boolean useRoot = mRootSw != null && mRootSw.isChecked();
        mCommandRunning = true;
        if (mRunBtn != null) mRunBtn.setEnabled(false);
        new Thread(() -> {"""
if s.count(run_start) != 1:
    raise SystemExit("Could not locate runCmd worker start")
s = s.replace(run_start, run_start_new, 1)
run_end = """            } catch (Throwable t) { say("执行失败: " + t); }
        }, "cmd").start();"""
run_end_new = """            } catch (Throwable t) { say("执行失败: " + t); }
            finally {
                mCommandRunning = false;
                mUI.post(() -> { if (mRunBtn != null) mRunBtn.setEnabled(true); });
            }
        }, "cmd").start();"""
if s.count(run_end) != 1:
    raise SystemExit("Could not locate runCmd worker completion")
s = s.replace(run_end, run_end_new, 1)


# Drain Shizuku stdout and stderr concurrently. Sequential pipe reads can
# deadlock when the child fills stderr while the caller is waiting for stdout EOF.
stream_helper = r"""    private void readShizukuStream(ParcelFileDescriptor descriptor, StringBuilder output, boolean isError) {
        if (descriptor == null) return;
        try (java.io.BufferedReader reader = new java.io.BufferedReader(
                new java.io.InputStreamReader(
                        new ParcelFileDescriptor.AutoCloseInputStream(descriptor), "UTF-8"))) {
            String line;
            while ((line = reader.readLine()) != null) {
                output.append(line).append('\n');
                say(isError ? "! " + line : line);
            }
        } catch (Throwable t) {
            say("读取 Shizuku 输出失败：" + t);
        }
    }

"""
shout_anchor = "    private String shOut(String cmd) {"
if s.count(shout_anchor) != 1:
    raise SystemExit("Could not locate shOut for concurrent stream draining")
s = s.replace(shout_anchor, stream_helper + shout_anchor, 1)

stream_start_marker = "            inPfd = rp.getInputStream();"
stream_end_marker = '            if (rc != 0) say("(退出码 " + rc + ")");'
shout_start = s.find("    private String shOut(String cmd) {")
stream_start = s.find(stream_start_marker, shout_start)
stream_end = s.find(stream_end_marker, stream_start)
if shout_start < 0 or stream_start < 0 or stream_end < 0:
    raise SystemExit("Could not locate Shizuku stream block in shOut")
if s.find(stream_start_marker, stream_start + 1) >= 0:
    raise SystemExit("Ambiguous Shizuku stdout stream block")
streams_new = r"""            inPfd = rp.getInputStream();
            errPfd = rp.getErrorStream();
            final ParcelFileDescriptor stdoutDescriptor = inPfd;
            final ParcelFileDescriptor stderrDescriptor = errPfd;
            StringBuilder stdout = new StringBuilder();
            StringBuilder stderr = new StringBuilder();
            Thread stdoutReader = new Thread(
                    () -> readShizukuStream(stdoutDescriptor, stdout, false), "shizuku-stdout");
            Thread stderrReader = new Thread(
                    () -> readShizukuStream(stderrDescriptor, stderr, true), "shizuku-stderr");
            stdoutReader.start();
            stderrReader.start();
            int rc = rp.waitFor();
            stdoutReader.join();
            stderrReader.join();
            sb.append(stdout).append(stderr);
            if (rc != 0) say("(退出码 " + rc + ")");"""
s = s[:stream_start] + streams_new + s[stream_end + len(stream_end_marker):]



# Postconditions: stop rather than silently leaving a half-applied patch.
checks = (
    "if (koName == null) {",
    'String completion = "__ROOT_CMD_DONE_" + requestId + "__";',
    'enforceAdbTimeout(process, 45_000L, "ADB");',
    'enforceAdbTimeout(p, 45_000L, "本机 ADB");',
    "private synchronized void say(String s) {",
    "private volatile boolean mCommandRunning;",
    "private String runRootDaemonCommand(String command) throws Exception",
    "private String runRootCommand(String command) throws Exception",
    'if (mLogFile.length() > 1024L * 1024L)',
    "private void readShizukuStream(ParcelFileDescriptor descriptor, StringBuilder output, boolean isError)",
    r"output.append(line).append('\n');",
    'Thread stderrReader = new Thread(',
    "super.onResume();\n        refreshPermissionStatus();",
)
for check in checks:
    if check not in s:
        raise SystemExit("Runtime safety patch postcondition failed: " + check)
main.write_text(s, encoding="utf-8")
print("Runtime safety fixes applied: K40S routing, command freshness, ADB timeouts, lifecycle order.")
