#!/usr/bin/env python3
"""Apply a SukiSU Nova-inspired Material UI to the extracted Android source."""
from pathlib import Path

path = Path("app/src/com/unlock/tool/MainActivity.java")
if not path.is_file():
    raise SystemExit(f"MainActivity not found: {path}")
s = path.read_text(encoding="utf-8")

# Match the dark Material surface palette used by the supplied SukiSU Nova screenshots.
palette = {
    "private static final int BG       = 0xFF101116;": "private static final int BG       = 0xFF171A1F;",
    "private static final int CARD     = 0xFF1D2028;": "private static final int CARD     = 0xFF292C35;",
    "private static final int CARD2    = 0xFF292D38;": "private static final int CARD2    = 0xFF343B4B;",
    "private static final int TXT      = 0xFFE4E1EA;": "private static final int TXT      = 0xFFE7E9EF;",
    "private static final int TXT_DIM  = 0xFFB8B4C2;": "private static final int TXT_DIM  = 0xFFB4B9C5;",
    "private static final int ACCENT   = 0xFFD0BCFF;": "private static final int ACCENT   = 0xFFBECDF4;",
    "private static final int ACCENT2  = 0xFFB9C7FF;": "private static final int ACCENT2  = 0xFFD1DCF7;",
}
for old, new in palette.items():
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one palette match, got {count}: {old}")
    s = s.replace(old, new, 1)

field_old = "private TextView mLog, mStateLine, mChip;"
field_new = """private TextView mLog, mStateLine, mChip, mRootState;
    private View[] mPages;
    private LinearLayout[] mNavItems;
    private TextView[] mNavIcons, mNavLabels;
    private int mSelectedPage;"""
if s.count(field_old) != 1:
    raise SystemExit("Could not locate UI state fields")
s = s.replace(field_old, field_new, 1)

start = s.index("    private View buildUi() {")
end = s.index("    private LinearLayout card() {", start)

new_method = r'''    private View buildUi() {
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(BG);

        LinearLayout home = new LinearLayout(this);
        home.setOrientation(LinearLayout.VERTICAL);
        home.setPadding(dp(16), dp(12), dp(16), dp(108));

        LinearLayout homeHeader = new LinearLayout(this);
        homeHeader.setGravity(Gravity.CENTER_VERTICAL);
        TextView store = uiText("▤", 25, TXT, true);
        store.setGravity(Gravity.CENTER);
        store.setBackground(round(CARD, 15));
        homeHeader.addView(store, new LinearLayout.LayoutParams(dp(44), dp(44)));
        store.setOnClickListener(v -> openOfficialRepository());

        TextView appTitle = uiText("临时 Root 工具", 27, TXT, false);
        LinearLayout.LayoutParams appTitleLp = new LinearLayout.LayoutParams(0, -2, 1f);
        appTitleLp.leftMargin = dp(14);
        homeHeader.addView(appTitle, appTitleLp);

        mChip = uiText("Shizuku", 11, ACCENT2, true);
        mChip.setGravity(Gravity.CENTER);
        mChip.setPadding(dp(12), dp(9), dp(12), dp(9));
        mChip.setBackground(round(0xFF29303C, 24));
        mChip.setOnClickListener(v -> onChipClick());
        homeHeader.addView(mChip);
        home.addView(homeHeader);

        FrameLayout hero = new FrameLayout(this);
        hero.setBackground(round(ACCENT, 28));
        LinearLayout heroContent = new LinearLayout(this);
        heroContent.setOrientation(LinearLayout.VERTICAL);
        heroContent.setPadding(dp(22), dp(20), dp(22), dp(20));
        LinearLayout tags = new LinearLayout(this);
        tags.setGravity(Gravity.CENTER_VERTICAL);
        tags.addView(statusTag("Built-in", 0xFF334969, 0xFFE0E9FF));
        TextView gapTag = new TextView(this);
        tags.addView(gapTag, new LinearLayout.LayoutParams(dp(8), 1));
        tags.addView(statusTag("临时 Root", 0xFF8F4146, 0xFFFFE1E2));
        heroContent.addView(tags);
        View heroSpace = new View(this);
        heroContent.addView(heroSpace, new LinearLayout.LayoutParams(1, 0, 1f));

        mStateLine = uiText("待启动", 31, 0xFF263B5A, true);
        mStateLine.setPadding(0, dp(28), 0, 0);
        heroContent.addView(mStateLine);
        TextView heroSub = uiText("内核：" + safeProperty("os.version"), 12, 0xFF344B6D, false);
        heroSub.setTypeface(Typeface.MONOSPACE);
        heroSub.setPadding(0, dp(5), 0, 0);
        heroContent.addView(heroSub);
        hero.addView(new View(this) {
            @Override protected void onDraw(android.graphics.Canvas canvas) {
                super.onDraw(canvas);
                android.graphics.Paint paint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                paint.setColor(0x38364C73);
                paint.setStyle(android.graphics.Paint.Style.STROKE);
                paint.setStrokeWidth(dp(1.5f));
                float cx = getWidth() - dp(34);
                float cy = dp(32);
                canvas.drawCircle(cx, cy, dp(112), paint);
                paint.setPathEffect(new android.graphics.DashPathEffect(new float[]{dp(4), dp(8)}, 0));
                canvas.drawCircle(cx, cy, dp(84), paint);
                paint.setPathEffect(null);
                canvas.drawCircle(cx, cy, dp(56), paint);
                paint.setStyle(android.graphics.Paint.Style.FILL);
                canvas.drawCircle(cx, cy, dp(18), paint);
            }
        }, new FrameLayout.LayoutParams(-1, -1));
        hero.addView(heroContent, new FrameLayout.LayoutParams(-1, dp(188)));
        home.addView(hero, cardLp());

        LinearLayout stats = new LinearLayout(this);
        stats.setOrientation(LinearLayout.HORIZONTAL);
        stats.addView(statTile("ADB", "无线调试通道"), new LinearLayout.LayoutParams(0, dp(88), 1f));
        View statGap = new View(this);
        stats.addView(statGap, new LinearLayout.LayoutParams(dp(8), 1));
        stats.addView(statTile("GL12", "临时提权框架"), new LinearLayout.LayoutParams(0, dp(88), 1f));
        home.addView(stats, cardLp());

        LinearLayout spec = card();
        spec.setPadding(dp(16), dp(4), dp(16), dp(4));
        addSpecRow(spec, "管理器版本", "临时 Root 工具");
        addSpecRow(spec, "内核版本", safeProperty("os.version"));
        addSpecRow(spec, "内核适配", "K40 / K40S / K30 Pro");
        addSpecRow(spec, "提权方式", "GL12 + Shizuku");
        addSpecRow(spec, "设备型号", android.os.Build.MODEL);
        addSpecRow(spec, "系统版本", "Android " + android.os.Build.VERSION.RELEASE);
        addSpecRow(spec, "系统指纹", android.os.Build.FINGERPRINT);
        home.addView(spec, cardLp());

        LinearLayout security = card();
        addSpecRow(security, "SELinux 状态", "可在 Shell 中查询");
        addSpecRow(security, "Seccomp 状态", "系统默认");
        home.addView(security, cardLp());

        LinearLayout support = new LinearLayout(this);
        support.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(support, "♥", "支持开发", "SukiSU Nova 保持开源，可前往官方仓库了解项目", "›", true, false,
                v -> openOfficialRepository());
        addMenuRow(support, "▤", "了解 SukiSU", "查看内核模块及管理器的官方说明", "›", false, true,
                v -> openOfficialRepository());
        home.addView(support, cardLp());

        LinearLayout rootPage = new LinearLayout(this);
        rootPage.setOrientation(LinearLayout.VERTICAL);
        rootPage.setPadding(dp(16), dp(12), dp(16), dp(108));
        addPageTitle(rootPage, "超级用户");

        LinearLayout rootCard = card();
        rootCard.addView(label("临时 Root"));
        mRootState = uiText("等待 Shizuku 授权", 15, TXT_DIM, false);
        mRootState.setPadding(0, dp(8), 0, dp(16));
        rootCard.addView(mRootState);
        mStart = new Button(this);
        mStart.setText(tr("开始提权"));
        mStart.setTextSize(15);
        mStart.setAllCaps(false);
        mStart.setTextColor(0xFF26344D);
        mStart.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        mStart.setBackground(round(ACCENT, 24));
        mStart.setOnClickListener(v -> {
            if (mRebootPending) { cancelReboot(); return; }
            onRun();
        });
        rootCard.addView(mStart, new LinearLayout.LayoutParams(-1, dp(52)));
        rootPage.addView(rootCard, cardLp());

        LinearLayout terminal = card();
        terminal.addView(label("Shell 终端"));
        TextView terminalHint = uiText("输入命令并选择执行权限。Root 模式默认关闭。", 12, TXT_DIM, false);
        terminalHint.setPadding(0, dp(5), 0, dp(12));
        terminal.addView(terminalHint);
        mCmd = new EditText(this);
        mCmd.setHint(tr("例如：id   /   getenforce   /   ls /data/adb"));
        mCmd.setTextSize(13);
        mCmd.setSingleLine(true);
        mCmd.setTextColor(TXT);
        mCmd.setHintTextColor(TXT_DIM);
        mCmd.setPadding(dp(14), dp(12), dp(14), dp(12));
        mCmd.setBackground(round(0xFF171A1F, 14));
        terminal.addView(mCmd, new LinearLayout.LayoutParams(-1, dp(50)));
        LinearLayout terminalActions = new LinearLayout(this);
        terminalActions.setGravity(Gravity.CENTER_VERTICAL);
        terminalActions.setPadding(0, dp(10), 0, 0);
        mRootSw = new android.widget.CheckBox(this);
        mRootSw.setText(tr("使用 Root 权限"));
        mRootSw.setTextSize(12);
        mRootSw.setTextColor(TXT_DIM);
        mRootSw.setChecked(false);
        mRootSw.setButtonTintList(android.content.res.ColorStateList.valueOf(ACCENT));
        terminalActions.addView(mRootSw, new LinearLayout.LayoutParams(0, -2, 1f));
        mRunBtn = smallBtn("执行命令");
        mRunBtn.setOnClickListener(v -> runCmd());
        terminalActions.addView(mRunBtn, new LinearLayout.LayoutParams(dp(112), dp(44)));
        terminal.addView(terminalActions);
        rootPage.addView(terminal, cardLp());

        LinearLayout modulePage = new LinearLayout(this);
        modulePage.setOrientation(LinearLayout.VERTICAL);
        modulePage.setPadding(dp(16), dp(12), dp(16), dp(108));
        addPageTitle(modulePage, "模块与工具");

        LinearLayout moduleCard = card();
        moduleCard.addView(label("内核模块"));
        TextView moduleDesc = uiText("SukiSU 兼容内核模块随工具内置。实际加载目标由当前内核版本自动判断。", 12, TXT_DIM, false);
        moduleDesc.setPadding(0, dp(6), 0, dp(12));
        moduleDesc.setLineSpacing(dp(2), 1f);
        moduleCard.addView(moduleDesc);
        addSpecRow(moduleCard, "模块文件", "kernelsu-thyme.ko");
        addSpecRow(moduleCard, "适配设备", "K40 / K40S / K30 Pro");
        addSpecRow(moduleCard, "配套脚本", "ksu-setup.sh");
        modulePage.addView(moduleCard, cardLp());

        LinearLayout pairing = card();
        pairing.addView(label("无线调试配对"));
        TextView pairDesc = uiText("在系统开发者选项中开启无线调试，再使用配对码建立 ADB 通道。", 12, TXT_DIM, false);
        pairDesc.setPadding(0, dp(5), 0, dp(8));
        pairDesc.setLineSpacing(dp(2), 1f);
        pairing.addView(pairDesc);

        String[] stepNames = {"检测 ADB 端口", "检测配对状态", "连接 ADB 服务", "验证连接状态", "检查现有服务"};
        mStepViews = new TextView[5];
        mStepDots = new TextView[5];
        for (int i = 0; i < stepNames.length; i++) {
            LinearLayout stepRow = new LinearLayout(this);
            stepRow.setGravity(Gravity.CENTER_VERTICAL);
            stepRow.setPadding(0, dp(7), 0, dp(7));
            TextView dot = uiText("○", 17, TXT_DIM, true);
            dot.setGravity(Gravity.CENTER);
            stepRow.addView(dot, new LinearLayout.LayoutParams(dp(28), -2));
            TextView stepName = uiText(stepNames[i], 13, TXT, false);
            stepRow.addView(stepName, new LinearLayout.LayoutParams(0, -2, 1f));
            TextView stepValue = uiText("待检测", 11, TXT_DIM, false);
            stepRow.addView(stepValue);
            pairing.addView(stepRow);
            mStepDots[i] = dot;
            mStepViews[i] = stepValue;
        }

        mPairPort = new EditText(this);
        mPairPort.setHint("配对端口");
        mPairPort.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        mPairCode = new EditText(this);
        mPairCode.setHint("6 位配对码");
        mPairCode.setInputType(android.text.InputType.TYPE_CLASS_NUMBER |
                android.text.InputType.TYPE_NUMBER_VARIATION_PASSWORD);
        EditText[] pairFields = {mPairPort, mPairCode};
        for (EditText field : pairFields) {
            field.setTextSize(14);
            field.setSingleLine(true);
            field.setTextColor(TXT);
            field.setHintTextColor(TXT_DIM);
            field.setPadding(dp(14), dp(12), dp(14), dp(12));
            field.setBackground(round(0xFF171A1F, 14));
            LinearLayout.LayoutParams fieldLp = new LinearLayout.LayoutParams(-1, dp(50));
            fieldLp.topMargin = dp(8);
            pairing.addView(field, fieldLp);
        }
        Button grab = smallBtn("从通知读取配对信息");
        grab.setOnClickListener(v -> grabPair());
        LinearLayout.LayoutParams grabLp = new LinearLayout.LayoutParams(-1, dp(44));
        grabLp.topMargin = dp(12);
        pairing.addView(grab, grabLp);
        Button pairButton = smallBtn("打开无线调试并开始配对");
        pairButton.setOnClickListener(v -> startPairFlow());
        LinearLayout.LayoutParams pairButtonLp = new LinearLayout.LayoutParams(-1, dp(48));
        pairButtonLp.topMargin = dp(8);
        pairing.addView(pairButton, pairButtonLp);
        modulePage.addView(pairing, cardLp());

        LinearLayout logs = card();
        logs.addView(label("运行日志"));
        TextView logSub = uiText("执行记录与诊断信息", 11, TXT_DIM, false);
        logSub.setPadding(0, dp(4), 0, dp(8));
        logs.addView(logSub);
        ScrollView logScroll = new ScrollView(this);
        mLog = new TextView(this);
        mLog.setTextSize(12);
        mLog.setTextColor(0xFFC3C7D0);
        mLog.setTypeface(Typeface.MONOSPACE);
        mLog.setTextIsSelectable(true);
        mLog.setPadding(dp(12), dp(12), dp(12), dp(12));
        mLog.setBackground(round(0xFF171A1F, 12));
        logScroll.addView(mLog);
        logs.addView(logScroll, new LinearLayout.LayoutParams(-1, dp(210)));
        LinearLayout logActions = new LinearLayout(this);
        logActions.setPadding(0, dp(10), 0, 0);
        mExport = smallBtn("复制日志");
        mExport.setOnClickListener(v -> copyLog());
        mExport.setOnLongClickListener(v -> { exportLog(); return true; });
        logActions.addView(mExport, new LinearLayout.LayoutParams(0, dp(44), 1f));
        View actionGap = new View(this);
        logActions.addView(actionGap, new LinearLayout.LayoutParams(dp(8), 1));
        mVerify = smallBtn("复制命令");
        mVerify.setOnClickListener(v -> copyCmd());
        mVerify.setOnLongClickListener(v -> { verify(); return true; });
        logActions.addView(mVerify, new LinearLayout.LayoutParams(0, dp(44), 1f));
        logs.addView(logActions);
        modulePage.addView(logs, cardLp());

        LinearLayout settings = new LinearLayout(this);
        settings.setOrientation(LinearLayout.VERTICAL);
        settings.setPadding(dp(16), dp(12), dp(16), dp(108));
        addPageTitle(settings, "设置");

        LinearLayout languagePrefs = new LinearLayout(this);
        languagePrefs.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(languagePrefs, "文", "语言 / Language",
                (isEnglish() ? "Current: English · Tap to change language" : "当前：简体中文 · 点击切换界面语言"),
                "›", true, true, v -> chooseLanguage());
        settings.addView(languagePrefs, cardLp());

        LinearLayout securityPrefs = new LinearLayout(this);
        securityPrefs.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(securityPrefs, "⬡", "Shizuku 授权", "管理提权所需的 Shizuku 运行与权限", "›", true, false,
                v -> onChipClick());
        addMenuRow(securityPrefs, "▧", "通知读取", "用于自动读取无线调试配对码", "›", false, false,
                v -> {
                    try { startActivity(new android.content.Intent("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS")); }
                    catch (Throwable t) { toast("无法打开通知读取设置"); }
                });
        addRootSwitchRow(securityPrefs);
        settings.addView(securityPrefs, cardLp());

        LinearLayout diagnostics = new LinearLayout(this);
        diagnostics.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(diagnostics, "▧", "复制运行日志", "复制运行记录用于问题诊断", "›", true, false,
                v -> copyLog());
        addMenuRow(diagnostics, "ⓘ", "兼容项目", "查看 SukiSU Nova 官方项目说明；本工具并非官方管理器", "›", false, true,
                v -> openOfficialRepository());

        settings.addView(diagnostics, cardLp());

        ScrollView[] pages = {
                createPage(home), createPage(rootPage),
                createPage(modulePage), createPage(settings)
        };
        mPages = pages;
        String[] navNames = {"主页", "超级用户", "模块", "设置"};
        String[] navGlyphs = {"⌂", "⬡", "✣", "⚙"};
        LinearLayout navigation = new LinearLayout(this);
        navigation.setOrientation(LinearLayout.HORIZONTAL);
        navigation.setGravity(Gravity.CENTER_VERTICAL);
        navigation.setPadding(dp(7), dp(6), dp(7), dp(6));
        navigation.setBackground(round(0xFF22262F, 38));
        mNavItems = new LinearLayout[4];
        mNavIcons = new TextView[4];
        mNavLabels = new TextView[4];
        for (int i = 0; i < 4; i++) {
            final int pageIndex = i;
            LinearLayout item = new LinearLayout(this);
            item.setGravity(Gravity.CENTER);
            item.setOrientation(LinearLayout.HORIZONTAL);
            item.setPadding(dp(5), 0, dp(5), 0);
            TextView icon = uiText(navGlyphs[i], 22, TXT_DIM, false);
            icon.setGravity(Gravity.CENTER);
            TextView caption = uiText(navNames[i], 10, BG, true);
            caption.setPadding(dp(3), 0, dp(2), 0);
            caption.setVisibility(i == 0 ? View.VISIBLE : View.GONE);
            item.addView(icon);
            item.addView(caption);
            item.setBackground(round(i == 0 ? ACCENT : 0x0022262F, 28));
            navigation.addView(item, new LinearLayout.LayoutParams(0, dp(50), 1f));
            mNavItems[i] = item;
            mNavIcons[i] = icon;
            mNavLabels[i] = caption;
            item.setOnClickListener(v -> selectPage(pageIndex));
        }

        for (int i = 0; i < pages.length; i++) {
            root.addView(pages[i], new FrameLayout.LayoutParams(-1, -1));
            pages[i].setVisibility(i == 0 ? View.VISIBLE : View.GONE);
        }
        FrameLayout.LayoutParams navLp = new FrameLayout.LayoutParams(-1, dp(62), Gravity.BOTTOM);
        navLp.leftMargin = dp(18);
        navLp.rightMargin = dp(18);
        navLp.bottomMargin = dp(10);
        root.addView(navigation, navLp);
        selectPage(0);
        return root;
    }

    private ScrollView createPage(LinearLayout content) {
        ScrollView page = new ScrollView(this);
        page.setFillViewport(false);
        page.setClipToPadding(false);
        page.setVerticalScrollBarEnabled(false);
        page.setBackgroundColor(BG);
        page.addView(content, new ScrollView.LayoutParams(-1, -2));
        return page;
    }

    private void selectPage(int index) {
        if (mPages == null || index < 0 || index >= mPages.length) return;
        mSelectedPage = index;
        for (int i = 0; i < mPages.length; i++) {
            mPages[i].setVisibility(i == index ? View.VISIBLE : View.GONE);
            mNavItems[i].setBackground(round(i == index ? ACCENT : 0x0022262F, 28));
            mNavIcons[i].setTextColor(i == index ? 0xFF273B5B : TXT_DIM);
            mNavLabels[i].setVisibility(i == index ? View.VISIBLE : View.GONE);
        }
    }

    private void addPageTitle(LinearLayout page, String title) {
        TextView heading = uiText(title, 29, TXT, false);
        heading.setPadding(0, dp(12), 0, dp(8));
        page.addView(heading);
    }

    private boolean isEnglish() {
        return getSharedPreferences("ui_preferences", MODE_PRIVATE).getBoolean("english", false);
    }

    private void chooseLanguage() {
        String[] choices = {"简体中文", "English"};
        new android.app.AlertDialog.Builder(this).setTitle("语言 / Language")
                .setSingleChoiceItems(choices, isEnglish() ? 1 : 0, (dialog, which) -> {
                    getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putBoolean("english", which == 1).apply();
                    dialog.dismiss();
                    recreate();
                }).setNegativeButton(isEnglish() ? "Cancel" : "取消", null).show();
    }

    private String tr(String value) {
        if (!isEnglish() || value == null) return value;
        switch (value) {
            case "临时 Root 工具": return "Temporary Root Tool";
            case "临时 Root": return "Temporary Root";
            case "待启动": return "Not started";
            case "无线调试通道": return "Wireless debugging";
            case "临时提权框架": return "Temporary privilege framework";
            case "管理器版本": return "Manager version";
            case "内核版本": return "Kernel version";
            case "内核适配": return "Kernel support";
            case "提权方式": return "Privilege method";
            case "设备型号": return "Device model";
            case "系统版本": return "Android version";
            case "系统指纹": return "Build fingerprint";
            case "SELinux 状态": return "SELinux status";
            case "可在 Shell 中查询": return "Check in Shell";
            case "系统默认": return "System default";
            case "支持开发": return "Support development";
            case "了解 SukiSU": return "About SukiSU";
            case "超级用户": return "Superuser";
            case "等待 Shizuku 授权": return "Waiting for Shizuku";
            case "开始提权": return "Start";
            case "Shell 终端": return "Shell terminal";
            case "输入命令并选择执行权限。Root 模式默认关闭。": return "Enter a command and choose permissions. Root mode is off by default.";
            case "使用 Root 权限": return "Run with Root";
            case "执行命令": return "Run command";
            case "模块与工具": return "Modules & tools";
            case "内核模块": return "Kernel module";
            case "无线调试配对": return "Wireless debugging pairing";
            case "运行日志": return "Runtime log";
            case "执行记录与诊断信息": return "Execution and diagnostic details";
            case "复制日志": return "Copy log";
            case "复制命令": return "Copy command";
            case "设置": return "Settings";
            case "语言 / Language": return "Language";
            case "当前：": return "Current: ";
            case "简体中文": return "Simplified Chinese";
            case "点击切换界面语言": return "Tap to change the interface language";
            case "Shizuku 授权": return "Shizuku permission";
            case "管理提权所需的 Shizuku 运行与权限": return "Manage Shizuku runtime and permissions";
            case "通知读取": return "Notification access";
            case "用于自动读取无线调试配对码": return "Read wireless debugging pairing codes";
            case "复制运行日志": return "Copy runtime log";
            case "复制运行记录用于问题诊断": return "Copy logs for troubleshooting";
            case "兼容项目": return "Compatibility";
            case "查看 SukiSU Nova 官方项目说明；本工具并非官方管理器": return "SukiSU Nova project information; this is not its official manager";
            case "默认关闭；需要时在终端页手动启用": return "Off by default; enable it on the terminal page";
            case "已启用 Root Shell 执行": return "Root Shell execution enabled";
            case "配对端口": return "Pairing port";
            case "6 位配对码": return "6-digit pairing code";
            case "从通知读取配对信息": return "Read pairing details from notifications";
            case "打开无线调试并开始配对": return "Open wireless debugging and pair";
            case "待检测": return "Pending";
            case "检测 ADB 端口": return "Detect ADB port";
            case "检测配对状态": return "Check pairing status";
            case "连接 ADB 服务": return "Connect to ADB service";
            case "验证连接状态": return "Verify connection";
            case "检查现有服务": return "Check existing services";
            case "模块文件": return "Module file";
            case "适配设备": return "Supported devices";
            case "配套脚本": return "Setup script";
            case "在系统开发者选项中开启无线调试，再使用配对码建立 ADB 通道。": return "Enable Wireless debugging in Developer options, then pair to establish an ADB connection.";
            case "内核：": return "Kernel: ";
            case "例如：id   /   getenforce   /   ls /data/adb": return "e.g. id   /   getenforce   /   ls /data/adb";
            case "取消": return "Cancel";
            default: return value;
        }
    }

    private TextView uiText(String value, float size, int color, boolean bold) {
        TextView text = new TextView(this);
        text.setText(tr(value));
        text.setTextSize(size);
        text.setTextColor(color);
        text.setGravity(Gravity.CENTER_VERTICAL);
        if (bold) text.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        return text;
    }

    private TextView statusTag(String value, int background, int foreground) {
        TextView tag = uiText(value, 10, foreground, false);
        tag.setPadding(dp(8), dp(5), dp(8), dp(5));
        tag.setBackground(round(background, 7));
        return tag;
    }

    private LinearLayout statTile(String value, String caption) {
        LinearLayout tile = new LinearLayout(this);
        tile.setOrientation(LinearLayout.VERTICAL);
        tile.setGravity(Gravity.CENTER_VERTICAL);
        tile.setPadding(dp(14), dp(10), dp(14), dp(10));
        tile.setBackground(round(CARD, 22));
        TextView valueText = uiText(value, 25, TXT, true);
        TextView captionText = uiText(caption, 11, TXT_DIM, false);
        captionText.setPadding(0, dp(2), 0, 0);
        tile.addView(valueText);
        tile.addView(captionText);
        return tile;
    }

    private void addSpecRow(LinearLayout parent, String title, String value) {
        if (parent.getChildCount() > 0) {
            View divider = new View(this);
            divider.setBackgroundColor(0xFF3A3D46);
            parent.addView(divider, new LinearLayout.LayoutParams(-1, dp(1)));
        }
        LinearLayout row = new LinearLayout(this);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(0, dp(13), 0, dp(13));
        TextView key = uiText(title, 13, TXT_DIM, false);
        row.addView(key, new LinearLayout.LayoutParams(0, -2, 0.9f));
        TextView val = uiText(value == null ? "未知" : value, 12, TXT, false);
        val.setGravity(Gravity.RIGHT | Gravity.CENTER_VERTICAL);
        val.setTypeface(Typeface.MONOSPACE);
        val.setMaxLines(3);
        row.addView(val, new LinearLayout.LayoutParams(0, -2, 1.35f));
        parent.addView(row, new LinearLayout.LayoutParams(-1, -2));
    }

    private void addMenuRow(LinearLayout group, String glyph, String title, String summary,
                            String trailing, boolean first, boolean last,
                            View.OnClickListener listener) {
        LinearLayout row = new LinearLayout(this);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(dp(14), dp(12), dp(14), dp(12));
        row.setBackground(roundedCorners(CARD, first ? 23 : 6, last ? 23 : 6));
        TextView icon = uiText(glyph, 20, ACCENT2, true);
        icon.setGravity(Gravity.CENTER);
        icon.setBackground(round(CARD2, 14));
        row.addView(icon, new LinearLayout.LayoutParams(dp(44), dp(44)));

        LinearLayout words = new LinearLayout(this);
        words.setOrientation(LinearLayout.VERTICAL);
        words.setPadding(dp(12), 0, dp(6), 0);
        TextView headline = uiText(title, 16, TXT, false);
        words.addView(headline);
        if (summary != null && !summary.isEmpty()) {
            TextView supporting = uiText(summary, 12, TXT_DIM, false);
            supporting.setGravity(Gravity.TOP);
            supporting.setLineSpacing(dp(2), 1f);
            supporting.setMaxLines(3);
            words.addView(supporting, new LinearLayout.LayoutParams(-1, -2));
        }
        row.addView(words, new LinearLayout.LayoutParams(0, -2, 1f));
        if (trailing != null && !trailing.isEmpty()) {
            TextView end = uiText(trailing, trailing.equals("›") ? 23 : 12, trailing.equals("›") ? TXT_DIM : ACCENT2, false);
            end.setGravity(Gravity.CENTER);
            row.addView(end);
        }
        LinearLayout.LayoutParams rowLp = new LinearLayout.LayoutParams(-1, -2);
        if (!first) rowLp.topMargin = dp(2);
        group.addView(row, rowLp);
        if (listener != null) {
            row.setClickable(true);
            row.setOnClickListener(listener);
        }
    }

    private void addRootSwitchRow(LinearLayout group) {
        LinearLayout row = new LinearLayout(this);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(dp(14), dp(12), dp(14), dp(12));
        row.setBackground(roundedCorners(CARD, 23, 23));
        TextView icon = uiText("⌘", 20, ACCENT2, true);
        icon.setGravity(Gravity.CENTER);
        icon.setBackground(round(CARD2, 14));
        row.addView(icon, new LinearLayout.LayoutParams(dp(44), dp(44)));
        LinearLayout words = new LinearLayout(this);
        words.setOrientation(LinearLayout.VERTICAL);
        words.setPadding(dp(12), 0, dp(6), 0);
        words.addView(uiText("Shell Root 权限", 16, TXT, false));
        TextView summary = uiText("默认关闭；需要时在终端页手动启用", 12, TXT_DIM, false);
        words.addView(summary);
        row.addView(words, new LinearLayout.LayoutParams(0, -2, 1f));
        android.widget.Switch toggle = new android.widget.Switch(this);
        toggle.setChecked(mRootSw != null && mRootSw.isChecked());
        toggle.setOnCheckedChangeListener((button, checked) -> {
            if (mRootSw != null) mRootSw.setChecked(checked);
            summary.setText(checked ? "已启用 Root Shell 执行" : "默认关闭；需要时手动启用");
        });
        row.addView(toggle);
        row.setOnClickListener(v -> toggle.setChecked(!toggle.isChecked()));
        group.addView(row, new LinearLayout.LayoutParams(-1, -2));
    }

    private GradientDrawable roundedCorners(int color, float top, float bottom) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(color);
        drawable.setCornerRadii(new float[]{dp(top), dp(top), dp(top), dp(top),
                dp(bottom), dp(bottom), dp(bottom), dp(bottom)});
        return drawable;
    }

    private String safeProperty(String key) {
        try {
            String value = System.getProperty(key);
            return value == null || value.isEmpty() ? "未知" : value;
        } catch (Throwable ignored) {
            return "未知";
        }
    }

    private void openOfficialRepository() {
        try {
            startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW,
                    android.net.Uri.parse("https://github.com/SukiSU-Nova/SukiSU-Nova")));
        } catch (Throwable t) {
            toast("无法打开官方仓库");
        }
    }

'''
helpers = ""
s = s[:start] + new_method + helpers + s[end:]

state_old = """            mStateLine.setText(s);
            mStateLine.setTextColor(color);"""
state_new = """            mStateLine.setText(s);
            mStateLine.setTextColor(color);
            if (mRootState != null) {
                mRootState.setText(s);
                mRootState.setTextColor(color);
            }"""
if s.count(state_old) != 1:
    raise SystemExit("Could not locate setState body")
s = s.replace(state_old, state_new, 1)

if s.count("private View buildUi()") != 1 or s.count("private LinearLayout card()") != 1:
    raise SystemExit("UI method boundary check failed")
if s.count("private void selectPage(int index)") != 1:
    raise SystemExit("Navigation method was not inserted")
if s.count("mRootSw.setChecked(false);") != 1:
    raise SystemExit("Root-default safety check failed")
if s.count("{") != s.count("}"):
    raise SystemExit("Java brace balance check failed")
path.write_text(s, encoding="utf-8")
print("SukiSU-inspired UI applied with unsupported settings omitted. APK build intentionally not run.")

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
