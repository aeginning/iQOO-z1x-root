#!/usr/bin/env python3
"""Replace the legacy screen with a four-section control-console UI."""
from pathlib import Path

path = Path("app/src/com/unlock/tool/MainActivity.java")
if not path.is_file():
    raise SystemExit(f"MainActivity not found: {path}")
s = path.read_text(encoding="utf-8")

start = s.index("    private View buildUi() {")
end = s.index("    private LinearLayout card() {", start)

new_method = r'''    private View buildUi() {
        ScrollView page = new ScrollView(this);
        page.setFillViewport(true);
        page.setClipToPadding(false);
        page.setBackgroundColor(BG);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(22), dp(18), dp(28));
        root.setBackgroundColor(BG);

        LinearLayout header = new LinearLayout(this);
        header.setGravity(Gravity.CENTER_VERTICAL);
        header.setOrientation(LinearLayout.HORIZONTAL);

        LinearLayout brand = new LinearLayout(this);
        brand.setOrientation(LinearLayout.VERTICAL);
        TextView eyebrow = new TextView(this);
        eyebrow.setText("DEVICE CONTROL  /  Z1X");
        eyebrow.setTextSize(10);
        eyebrow.setLetterSpacing(0.12f);
        eyebrow.setTextColor(ACCENT2);
        TextView title = new TextView(this);
        title.setText("解锁控制台");
        title.setTextSize(27);
        title.setTextColor(TXT);
        title.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        TextView subtitle = new TextView(this);
        subtitle.setText("临时 Root · 无需解锁 Bootloader");
        subtitle.setTextSize(12);
        subtitle.setTextColor(TXT_DIM);
        brand.addView(eyebrow);
        brand.addView(title);
        brand.addView(subtitle);
        header.addView(brand, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        mChip = new TextView(this);
        mChip.setText("检查中");
        mChip.setTextSize(11);
        mChip.setTextColor(ACCENT);
        mChip.setGravity(Gravity.CENTER);
        mChip.setPadding(dp(12), dp(9), dp(12), dp(9));
        mChip.setBackground(round(0xFF302B3D, 20));
        mChip.setOnClickListener(v -> onChipClick());
        header.addView(mChip);
        root.addView(header);

        LinearLayout nav = new LinearLayout(this);
        nav.setOrientation(LinearLayout.HORIZONTAL);
        nav.setPadding(0, dp(22), 0, dp(4));
        nav.setGravity(Gravity.CENTER_VERTICAL);

        String[] tabNames = {"概览", "无线调试", "终端", "日志"};
        LinearLayout[] sections = new LinearLayout[4];
        TextView[] tabs = new TextView[4];

        LinearLayout overview = new LinearLayout(this);
        overview.setOrientation(LinearLayout.VERTICAL);
        sections[0] = overview;

        LinearLayout hero = card();
        hero.setBackground(round(0xFF252536, 24));
        TextView heroTag = new TextView(this);
        heroTag.setText("ROOT MANAGER");
        heroTag.setTextSize(10);
        heroTag.setLetterSpacing(0.14f);
        heroTag.setTextColor(ACCENT2);
        TextView manager = new TextView(this);
        manager.setText("SukiSU Nova");
        manager.setTextSize(22);
        manager.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        manager.setTextColor(TXT);
        TextView managerNote = new TextView(this);
        managerNote.setText("当前工程仅适配 SukiSU Nova 管理器");
        managerNote.setTextSize(12);
        managerNote.setTextColor(TXT_DIM);
        managerNote.setPadding(0, dp(4), 0, 0);
        hero.addView(heroTag);
        hero.addView(manager, new LinearLayout.LayoutParams(-1, -2));
        hero.addView(managerNote);
        overview.addView(hero, cardLp());

        LinearLayout state = card();
        TextView stateLabel = label("设备状态");
        stateLabel.setTextSize(13);
        mStateLine = new TextView(this);
        mStateLine.setText("正在检查运行环境…");
        mStateLine.setTextSize(17);
        mStateLine.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        mStateLine.setTextColor(TXT);
        mStateLine.setPadding(0, dp(8), 0, 0);
        TextView deviceInfo = new TextView(this);
        deviceInfo.setText(android.os.Build.MODEL + "   ·   Android " + android.os.Build.VERSION.RELEASE);
        deviceInfo.setTextSize(11);
        deviceInfo.setTextColor(TXT_DIM);
        deviceInfo.setPadding(0, dp(5), 0, 0);
        state.addView(stateLabel);
        state.addView(mStateLine);
        state.addView(deviceInfo);
        overview.addView(state, cardLp());

        LinearLayout warning = card();
        warning.setBackground(round(0xFF302326, 20));
        TextView warningTitle = label("兼容性限制");
        warningTitle.setTextColor(WARN);
        TextView warningBody = new TextView(this);
        warningBody.setText("内核模块为 4.19 专用 kernelsu-thyme.ko，仅 SukiSU Nova 可识别。KernelSU 官方版、Magisk、APatch 不适用。");
        warningBody.setTextSize(12);
        warningBody.setTextColor(TXT_DIM);
        warningBody.setLineSpacing(dp(3), 1f);
        warningBody.setPadding(0, dp(7), 0, 0);
        warning.addView(warningTitle);
        warning.addView(warningBody);
        overview.addView(warning, cardLp());

        mStart = new Button(this);
        mStart.setText("开始提权");
        mStart.setTextSize(16);
        mStart.setAllCaps(false);
        mStart.setTextColor(0xFF241D32);
        mStart.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        mStart.setBackground(round(ACCENT, 18));
        mStart.setOnClickListener(v -> {
            if (mRebootPending) { cancelReboot(); return; }
            onRun();
        });
        LinearLayout.LayoutParams startLp = new LinearLayout.LayoutParams(-1, dp(54));
        startLp.setMargins(0, dp(16), 0, dp(4));
        overview.addView(mStart, startLp);

        LinearLayout pair = new LinearLayout(this);
        pair.setOrientation(LinearLayout.VERTICAL);
        sections[1] = pair;
        LinearLayout pairIntro = card();
        pairIntro.addView(label("无线调试连接"));
        TextView pairDesc = new TextView(this);
        pairDesc.setText("先在系统开发者选项中开启无线调试，再输入配对信息。");
        pairDesc.setTextSize(12);
        pairDesc.setTextColor(TXT_DIM);
        pairDesc.setPadding(0, dp(5), 0, dp(10));
        pairIntro.addView(pairDesc);

        TextView[] stepTv = new TextView[5];
        String[] stepTitles = {"检测 ADB 端口", "检测配对状态", "连接 ADB 服务", "验证连接状态", "检查现有服务"};
        mStepDots = new TextView[5];
        for (int i = 0; i < 5; i++) {
            LinearLayout line = new LinearLayout(this);
            line.setGravity(Gravity.CENTER_VERTICAL);
            line.setPadding(0, dp(7), 0, dp(7));
            TextView dot = new TextView(this);
            dot.setText("•");
            dot.setTextSize(18);
            dot.setTextColor(TXT_DIM);
            dot.setGravity(Gravity.CENTER);
            line.addView(dot, new LinearLayout.LayoutParams(dp(28), -2));
            TextView name = new TextView(this);
            name.setText(stepTitles[i]);
            name.setTextSize(13);
            name.setTextColor(TXT);
            line.addView(name, new LinearLayout.LayoutParams(0, -2, 1f));
            stepTv[i] = new TextView(this);
            stepTv[i].setText("等待");
            stepTv[i].setTextSize(11);
            stepTv[i].setTextColor(TXT_DIM);
            line.addView(stepTv[i]);
            pairIntro.addView(line);
            mStepDots[i] = dot;
        }
        mStepViews = stepTv;
        pair.addView(pairIntro, cardLp());

        LinearLayout pairing = card();
        pairing.addView(label("配对信息"));
        mPairPort = new EditText(this);
        mPairPort.setHint("配对端口");
        mPairPort.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        mPairCode = new EditText(this);
        mPairCode.setHint("6 位配对码");
        mPairCode.setInputType(android.text.InputType.TYPE_CLASS_NUMBER | android.text.InputType.TYPE_NUMBER_VARIATION_PASSWORD);
        EditText[] fields = {mPairPort, mPairCode};
        for (EditText field : fields) {
            field.setTextSize(14);
            field.setTextColor(TXT);
            field.setHintTextColor(TXT_DIM);
            field.setSingleLine(true);
            field.setPadding(dp(14), dp(12), dp(14), dp(12));
            field.setBackground(round(0xFF12141A, 14));
            LinearLayout.LayoutParams fieldLp = new LinearLayout.LayoutParams(-1, dp(50));
            fieldLp.topMargin = dp(10);
            pairing.addView(field, fieldLp);
        }
        Button grab = smallBtn("从通知读取配对信息");
        grab.setOnClickListener(v -> grabPair());
        LinearLayout.LayoutParams grabLp = new LinearLayout.LayoutParams(-1, dp(46));
        grabLp.topMargin = dp(12);
        pairing.addView(grab, grabLp);
        Button pairButton = smallBtn("打开无线调试并开始配对");
        pairButton.setOnClickListener(v -> startPairFlow());
        LinearLayout.LayoutParams pairButtonLp = new LinearLayout.LayoutParams(-1, dp(50));
        pairButtonLp.topMargin = dp(8);
        pairing.addView(pairButton, pairButtonLp);
        pair.addView(pairing, cardLp());

        LinearLayout terminal = new LinearLayout(this);
        terminal.setOrientation(LinearLayout.VERTICAL);
        sections[2] = terminal;
        LinearLayout terminalCard = card();
        terminalCard.addView(label("Shell 终端"));
        TextView terminalDesc = new TextView(this);
        terminalDesc.setText("输入命令并选择执行权限。Root 模式默认关闭。");
        terminalDesc.setTextSize(12);
        terminalDesc.setTextColor(TXT_DIM);
        terminalDesc.setPadding(0, dp(5), 0, dp(10));
        terminalCard.addView(terminalDesc);
        mCmd = new EditText(this);
        mCmd.setHint("例如：id   /   getenforce   /   ls /data/adb");
        mCmd.setTextSize(13);
        mCmd.setSingleLine(true);
        mCmd.setTextColor(TXT);
        mCmd.setHintTextColor(TXT_DIM);
        mCmd.setPadding(dp(14), dp(13), dp(14), dp(13));
        mCmd.setBackground(round(0xFF12141A, 14));
        terminalCard.addView(mCmd);
        LinearLayout terminalActions = new LinearLayout(this);
        terminalActions.setGravity(Gravity.CENTER_VERTICAL);
        terminalActions.setPadding(0, dp(12), 0, 0);
        mRootSw = new android.widget.CheckBox(this);
        mRootSw.setText("使用 Root 权限");
        mRootSw.setTextSize(12);
        mRootSw.setTextColor(TXT_DIM);
        mRootSw.setChecked(false);
        terminalActions.addView(mRootSw, new LinearLayout.LayoutParams(0, -2, 1f));
        mRunBtn = smallBtn("执行命令");
        mRunBtn.setOnClickListener(v -> runCmd());
        terminalActions.addView(mRunBtn, new LinearLayout.LayoutParams(dp(116), dp(44)));
        terminalCard.addView(terminalActions);
        terminal.addView(terminalCard, cardLp());

        LinearLayout logs = new LinearLayout(this);
        logs.setOrientation(LinearLayout.VERTICAL);
        sections[3] = logs;
        LinearLayout logCard = card();
        logCard.addView(label("运行日志"));
        TextView logHint = new TextView(this);
        logHint.setText("执行记录与诊断信息");
        logHint.setTextSize(11);
        logHint.setTextColor(TXT_DIM);
        logHint.setPadding(0, dp(4), 0, dp(8));
        logCard.addView(logHint);
        ScrollView logScroll = new ScrollView(this);
        mLog = new TextView(this);
        mLog.setTextSize(12);
        mLog.setTextColor(0xFFB9B9C0);
        mLog.setTypeface(Typeface.MONOSPACE);
        mLog.setTextIsSelectable(true);
        mLog.setPadding(dp(12), dp(12), dp(12), dp(12));
        mLog.setBackground(round(0xFF12141A, 12));
        logScroll.addView(mLog);
        logCard.addView(logScroll, new LinearLayout.LayoutParams(-1, dp(300)));
        logs.addView(logCard, cardLp());

        LinearLayout logActions = new LinearLayout(this);
        logActions.setOrientation(LinearLayout.HORIZONTAL);
        mExport = smallBtn("复制日志");
        mExport.setOnClickListener(v -> copyLog());
        mExport.setOnLongClickListener(v -> { exportLog(); return true; });
        logActions.addView(mExport, new LinearLayout.LayoutParams(0, dp(46), 1f));
        View actionGap = new View(this);
        logActions.addView(actionGap, new LinearLayout.LayoutParams(dp(10), 1));
        mVerify = smallBtn("复制命令");
        mVerify.setOnClickListener(v -> copyCmd());
        mVerify.setOnLongClickListener(v -> { verify(); return true; });
        logActions.addView(mVerify, new LinearLayout.LayoutParams(0, dp(46), 1f));
        logs.addView(logActions, cardLp());

        for (int i = 0; i < 4; i++) {
            final int index = i;
            TextView tab = new TextView(this);
            tab.setText(tabNames[i]);
            tab.setTextSize(11);
            tab.setGravity(Gravity.CENTER);
            tab.setTextColor(i == 0 ? BG : TXT_DIM);
            tab.setPadding(dp(7), dp(11), dp(7), dp(11));
            tab.setBackground(round(i == 0 ? ACCENT : CARD, 14));
            LinearLayout.LayoutParams tabLp = new LinearLayout.LayoutParams(0, dp(42), 1f);
            if (i > 0) tabLp.leftMargin = dp(6);
            nav.addView(tab, tabLp);
            tabs[i] = tab;
            tab.setOnClickListener(v -> {
                for (int j = 0; j < 4; j++) {
                    sections[j].setVisibility(j == index ? View.VISIBLE : View.GONE);
                    tabs[j].setTextColor(j == index ? BG : TXT_DIM);
                    tabs[j].setBackground(round(j == index ? ACCENT : CARD, 14));
                }
            });
        }

        root.addView(nav);
        for (int i = 0; i < 4; i++) {
            root.addView(sections[i], new LinearLayout.LayoutParams(-1, -2));
            sections[i].setVisibility(i == 0 ? View.VISIBLE : View.GONE);
        }
        page.addView(root, new ScrollView.LayoutParams(-1, -2));
        return page;
    }

'''
s = s[:start] + new_method + s[end:]

# The new interface uses a conservative default for privileged shell execution.
if s.count("mRootSw.setChecked(false);") != 1:
    raise SystemExit("Root-default safety check failed")
if s.count("private View buildUi()") != 1 or s.count("private LinearLayout card()") != 1:
    raise SystemExit("UI method boundary check failed")
if s.count("{") != s.count("}"):
    raise SystemExit("Java brace balance check failed")
path.write_text(s, encoding="utf-8")
print("Full UI replacement applied; build intentionally not run.")

# Keep dependency downloads resilient for a future manually-triggered build.
build_path = Path("build.sh")
if build_path.is_file():
    build = build_path.read_text(encoding="utf-8")
    build = build.replace(
        "https://repo.maven.apache.org/maven2/",
        "https://maven.aliyun.com/repository/central/",
    )
    build = build.replace(
        "https://dl.google.com/dl/android/maven2/",
        "https://maven.aliyun.com/repository/google/",
    )
    build = build.replace(
        "curl --fail --location --retry 3 \\",
        "curl --fail --location --retry 5 --retry-all-errors --retry-delay 2 "
        "--user-agent 'Mozilla/5.0 Android-CI' \\",
    )
    build_path.write_text(build, encoding="utf-8")
    print("Future-build mirror and retry settings applied.")
else:
    raise SystemExit("build.sh not found after source extraction")
