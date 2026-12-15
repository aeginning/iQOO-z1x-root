#!/usr/bin/env python3
"""Apply a SukiSU Nova-inspired Material UI to the extracted Android source."""
from pathlib import Path

path = Path("app/src/com/unlock/tool/MainActivity.java")
if not path.is_file():
    raise SystemExit(f"MainActivity not found: {path}")
s = path.read_text(encoding="utf-8")

# Match the dark Material surface palette used by the supplied SukiSU Nova screenshots.
palette = {
    "private static final int BG       = 0xFF101116;": "private static int BG       = 0xFF171A1F;",
    "private static final int CARD     = 0xFF1D2028;": "private static int CARD     = 0xFF292C35;",
    "private static final int CARD2    = 0xFF292D38;": "private static int CARD2    = 0xFF343B4B;",
    "private static final int TXT      = 0xFFE4E1EA;": "private static int TXT      = 0xFFE7E9EF;",
    "private static final int TXT_DIM  = 0xFFB8B4C2;": "private static int TXT_DIM  = 0xFFB4B9C5;",
    "private static final int ACCENT   = 0xFFD0BCFF;": "private static int ACCENT   = 0xFFBECDF4;",
    "private static final int ACCENT2  = 0xFFB9C7FF;": "private static int ACCENT2  = 0xFFD1DCF7;",
}
for old, new in palette.items():
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one palette match, got {count}: {old}")
    s = s.replace(old, new, 1)

# Make Android Back close the nested theme editor and clear its persisted open state.
back_anchor = """    @Override protected void onResume() {"""
back_method = """    @Override public void onBackPressed() {
        if (mThemePage != null && mThemePage.getVisibility() == View.VISIBLE) {
            closeThemePage();
            return;
        }
        super.onBackPressed();
    }

"""
if s.count(back_anchor) != 1:
    raise SystemExit("Could not locate onResume for back navigation fix")
s = s.replace(back_anchor, back_method + back_anchor, 1)

on_create_old = "        super.onCreate(b);\n        try {"
if s.count(on_create_old) != 1:
    raise SystemExit("Could not locate onCreate for appearance initialization")
s = s.replace(on_create_old, "        super.onCreate(b);\n        loadAppearancePrefs();\n        try {", 1)

field_old = "private TextView mLog, mStateLine, mChip;"
field_new = """private TextView mLog, mStateLine, mChip, mRootState;
    private View[] mPages;
    private LinearLayout[] mNavItems;
    private TextView[] mNavIcons, mNavLabels;
    private int mSelectedPage;
    private View mThemePage;
    private LinearLayout mNavigation, mThemeContentHost;
    private LinearLayout[] mThemeCategoryTiles;
    private int mThemeMode, mThemeColor, mPaletteStyle, mBackgroundStyle;
    private int mTextSizeChoice, mCardShapeChoice, mCardSpacingChoice, mThemeCategory;
    private float mTextScale = 1f, mCardRadius = 24f, mCardSpacing = 14f;
    private boolean mFloatingNavigation = true, mShowAllNavLabels;
    private boolean mCompactTopBar, mHaptics = true, mHighContrast;"""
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
        addPageTitle(settings, "关于应用");

        LinearLayout aboutHeader = card();
        aboutHeader.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout appIdentity = new LinearLayout(this);
        appIdentity.setGravity(Gravity.CENTER_VERTICAL);
        TextView appMark = uiText("◈", 30, ACCENT2, true);
        appMark.setGravity(Gravity.CENTER);
        appMark.setBackground(round(CARD2, 18));
        appIdentity.addView(appMark, new LinearLayout.LayoutParams(dp(58), dp(58)));
        LinearLayout identityText = new LinearLayout(this);
        identityText.setOrientation(LinearLayout.VERTICAL);
        identityText.setPadding(dp(14), 0, 0, 0);
        identityText.addView(uiText("临时 Root 工具", 20, TXT, true));
        identityText.addView(uiText("设备提权与无线调试辅助", 12, TXT_DIM, false));
        appIdentity.addView(identityText, new LinearLayout.LayoutParams(0, -2, 1f));
        aboutHeader.addView(appIdentity);
        settings.addView(aboutHeader, cardLp());

        LinearLayout appearancePrefs = new LinearLayout(this);
        appearancePrefs.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(appearancePrefs, "文", "语言 / Language",
                (isEnglish() ? "Current: English · Tap to change language" : "当前：简体中文 · 点击切换界面语言"),
                "›", true, false, v -> chooseLanguage());
        addMenuRow(appearancePrefs, "◉", "主题设置", "颜色、背景、卡片与导航外观", "›", false, true,
                v -> openThemePage());
        settings.addView(appearancePrefs, cardLp());

        LinearLayout appPermissions = new LinearLayout(this);
        appPermissions.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(appPermissions, "⬡", "Shizuku 授权", "管理提权所需的 Shizuku 运行与权限", "›", true, false,
                v -> onChipClick());
        addMenuRow(appPermissions, "▧", "通知读取", "用于自动读取无线调试配对码", "›", false, false,
                v -> {
                    try { startActivity(new android.content.Intent("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS")); }
                    catch (Throwable t) { toast("无法打开通知读取设置"); }
                });
        addRootSwitchRow(appPermissions);
        settings.addView(appPermissions, cardLp());

        LinearLayout appInfo = card();
        appInfo.setPadding(dp(16), dp(4), dp(16), dp(4));
        addSpecRow(appInfo, "应用版本", appVersionName());
        addSpecRow(appInfo, "系统版本", "Android " + android.os.Build.VERSION.RELEASE);
        addSpecRow(appInfo, "应用性质", "独立工具，非 SukiSU Nova 官方管理器");
        settings.addView(appInfo, cardLp());

        LinearLayout diagnostics = new LinearLayout(this);
        diagnostics.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(diagnostics, "▧", "复制运行日志", "复制运行记录用于问题诊断", "›", true, false,
                v -> copyLog());
        addMenuRow(diagnostics, "ⓘ", "上游项目", "查看 SukiSU Nova 官方源码与项目说明", "›", false, true,
                v -> openOfficialRepository());
        settings.addView(diagnostics, cardLp());

        ScrollView[] pages = {
                createPage(home), createPage(rootPage),
                createPage(modulePage), createPage(settings)
        };
        mPages = pages;
        String[] navNames = {"主页", "超级用户", "模块", "关于应用"};
        String[] navGlyphs = {"⌂", "⬡", "✣", "⚙"};
        LinearLayout navigation = new LinearLayout(this);
        navigation.setOrientation(LinearLayout.HORIZONTAL);
        navigation.setGravity(Gravity.CENTER_VERTICAL);
        navigation.setPadding(dp(7), dp(6), dp(7), dp(6));
        navigation.setBackground(round(mFloatingNavigation ? CARD : CARD2, mFloatingNavigation ? 38 : 18));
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
            item.setOnClickListener(v -> {
                if (mHaptics) item.performHapticFeedback(android.view.HapticFeedbackConstants.VIRTUAL_KEY);
                selectPage(pageIndex);
            });
        }

        for (int i = 0; i < pages.length; i++) {
            root.addView(pages[i], new FrameLayout.LayoutParams(-1, -1));
            pages[i].setVisibility(i == 0 ? View.VISIBLE : View.GONE);
        }
        FrameLayout.LayoutParams navLp = new FrameLayout.LayoutParams(-1, dp(62), Gravity.BOTTOM);
        if (mFloatingNavigation) {
            navLp.leftMargin = dp(18);
            navLp.rightMargin = dp(18);
            navLp.bottomMargin = dp(10);
        }
        mNavigation = navigation;
        root.addView(navigation, navLp);
        mThemePage = createThemePage();
        mThemePage.setVisibility(View.GONE);
        root.addView(mThemePage, new FrameLayout.LayoutParams(-1, -1));
        selectPage(getSharedPreferences("ui_preferences", MODE_PRIVATE).getInt("active_page", 0));
        if (getSharedPreferences("ui_preferences", MODE_PRIVATE).getBoolean("theme_open", false)) {
            openThemePage();
        }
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
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putInt("active_page", index).apply();
        if (mThemePage != null) mThemePage.setVisibility(View.GONE);
        if (mNavigation != null) mNavigation.setVisibility(View.VISIBLE);
        for (int i = 0; i < mPages.length; i++) {
            mPages[i].setVisibility(i == index ? View.VISIBLE : View.GONE);
            mNavItems[i].setBackground(round(i == index ? ACCENT : 0x0022262F, 28));
            mNavIcons[i].setTextColor(i == index ? 0xFF273B5B : TXT_DIM);
            mNavLabels[i].setVisibility(mShowAllNavLabels || i == index ? View.VISIBLE : View.GONE);
        }
    }

    private void addPageTitle(LinearLayout page, String title) {
        TextView heading = uiText(title, mCompactTopBar ? 24 : 29, TXT, false);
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
            case "关于应用": return "About app";
            case "主题设置": return "Theme settings";
            case "颜色、背景、卡片与导航外观": return "Colors, background, cards and navigation";
            case "设备提权与无线调试辅助": return "Device privilege and wireless debugging utility";
            case "应用版本": return "App version";
            case "应用性质": return "App type";
            case "独立工具，非 SukiSU Nova 官方管理器": return "Independent utility, not the official SukiSU Nova manager";
            case "上游项目": return "Upstream project";
            case "无线调试连接端口（非配对端口）": return "Wireless debugging connect port (not pairing port)";
            case "使用已填写信息进行配对": return "Pair using entered details";
            case "配对后连接 ADB": return "Connect ADB after pairing";
            case "查看 SukiSU Nova 官方源码与项目说明": return "View the official SukiSU Nova source and project information";
            case "颜色": return "Color";
            case "背景": return "Background";
            case "图标文字": return "Icon & text";
            case "首页卡片": return "Home cards";
            case "顶部栏": return "Top bar";
            case "底栏导航": return "Bottom navigation";
            case "交互手势": return "Gestures";
            case "界面细节": return "Interface details";
            case "主题包": return "Theme packs";
            case "预览 · Material 3 Expressive": return "Preview · Material 3 Expressive";
            case "跟随系统": return "System";
            case "浅色": return "Light";
            case "深色": return "Dark";
            case "纯黑": return "AMOLED";
            case "冰蓝": return "Ice blue";
            case "暖杏": return "Warm apricot";
            case "玫瑰": return "Rose";
            case "薰衣草": return "Lavender";
            case "色彩风格": return "Palette style";
            case "色彩标准": return "Color spec";
            case "背景样式": return "Background style";
            case "标准": return "Standard";
            case "柔和": return "Soft";
            case "高对比": return "High contrast";
            case "字体大小": return "Text size";
            case "紧凑": return "Compact";
            case "宽松": return "Large";
            case "卡片圆角": return "Card corners";
            case "卡片间距": return "Card spacing";
            case "顶部标题": return "Top title";
            case "悬浮": return "Floating";
            case "贴底": return "Attached";
            case "导航标签": return "Navigation labels";
            case "仅显示选中项": return "Selected only";
            case "始终显示": return "Always show";
            case "触觉反馈": return "Haptic feedback";
            case "开启": return "On";
            case "关闭": return "Off";
            case "强调对比度": return "Boost contrast";
            case "查看官方主题项目": return "View upstream theme project";
            case "应用内暂未集成主题包导入；可查看上游项目了解主题系统。": return "Theme package import is not integrated here; visit the upstream project for its theme system.";
            case "颜色模式": return "Color mode";
            case "主题色": return "Accent color";
            case "主题色会同步更新预览及应用界面。": return "The accent color updates the preview and app interface.";
            case "选择颜色模式和强调色，预览会即时反映当前选择。": return "Choose a color mode and accent; the preview reflects your selection.";
            case "背景选项只调整本工具的界面底色，不会修改系统壁纸。": return "These options change this app's surfaces, not the system wallpaper.";
            case "调整文字比例，改变应用内主要文字的显示大小。": return "Adjust the scale of the main text throughout the app.";
            case "控制首页及列表卡片的圆角与分组间距。": return "Adjust card corner radius and group spacing.";
            case "选择页面标题的显示密度。": return "Choose the page title density.";
            case "设置底部导航的停靠样式和标签显示方式。": return "Choose the bottom navigation layout and label behavior.";
            case "触摸导航项目时提供系统触觉反馈。": return "Use system haptics when navigation items are touched.";
            case "设置界面对比度并可恢复默认外观。": return "Adjust interface contrast or restore the default appearance.";
            case "本工具没有内置第三方主题包商店。": return "This utility does not include a third-party theme store.";
            case "重置主题": return "Reset theme";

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
        text.setTextSize(size * mTextScale);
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
helpers = r'''    private interface ThemeSelectionListener { void onSelect(int index); }

    private void loadAppearancePrefs() {
        android.content.SharedPreferences p = getSharedPreferences("ui_preferences", MODE_PRIVATE);
        mThemeMode = p.getInt("theme_mode", 0);
        mThemeColor = p.getInt("theme_color", 0);
        mPaletteStyle = p.getInt("palette_style", 0);
        mBackgroundStyle = p.getInt("background_style", 0);
        mTextSizeChoice = p.getInt("text_size", 1);
        mCardShapeChoice = p.getInt("card_shape", 1);
        mCardSpacingChoice = p.getInt("card_spacing", 1);
        mFloatingNavigation = p.getBoolean("floating_navigation", true);
        mShowAllNavLabels = p.getBoolean("show_all_nav_labels", false);
        mCompactTopBar = p.getBoolean("compact_top_bar", false);
        mHaptics = p.getBoolean("haptics", true);
        mHighContrast = p.getBoolean("high_contrast", false);
        mThemeCategory = p.getInt("theme_category", 0);
        mTextScale = mTextSizeChoice == 0 ? 0.92f : (mTextSizeChoice == 2 ? 1.10f : 1.0f);
        mCardRadius = mCardShapeChoice == 0 ? 16f : (mCardShapeChoice == 2 ? 30f : 24f);
        mCardSpacing = mCardSpacingChoice == 0 ? 10f : (mCardSpacingChoice == 2 ? 19f : 14f);
        applyThemeColors();
    }

    private void applyThemeColors() {
        boolean systemDark = (getResources().getConfiguration().uiMode &
                android.content.res.Configuration.UI_MODE_NIGHT_MASK) ==
                android.content.res.Configuration.UI_MODE_NIGHT_YES;
        boolean dark = mThemeMode == 2 || mThemeMode == 3 || (mThemeMode == 0 && systemDark);
        boolean amoled = mThemeMode == 3;
        int[] pale = {0xFFBECDF4, 0xFFF4C9AA, 0xFFF3B9CD, 0xFFE0C5F2};
        int[] strong = {0xFF405C91, 0xFF875033, 0xFF963B61, 0xFF70508F};
        int[] darkPale = {0xFFD0DCFF, 0xFFFFD5B8, 0xFFFFC8D9, 0xFFEBD2FF};
        int[] expressive = {0xFF8FCBFF, 0xFFFFAD78, 0xFFFF8FB8, 0xFFC69BFF};
        int[] expressiveDark = {0xFFB6DFFF, 0xFFFFC49D, 0xFFFFB5D0, 0xFFD8BCFF};
        int accentIndex = Math.max(0, Math.min(3, mThemeColor));
        if (mPaletteStyle == 1) {
            ACCENT = dark ? 0xFFD5D7DE : 0xFFD9DCE4;
            ACCENT2 = dark ? 0xFFE5E7ED : 0xFF515663;
        } else if (mPaletteStyle == 2) {
            ACCENT = dark ? darkPale[accentIndex] : pale[accentIndex];
            ACCENT2 = strong[accentIndex];
        } else if (mPaletteStyle == 3) {
            ACCENT = dark ? expressiveDark[accentIndex] : expressive[accentIndex];
            ACCENT2 = dark ? expressive[accentIndex] : strong[accentIndex];
        } else {
            ACCENT = dark ? darkPale[accentIndex] : pale[accentIndex];
            ACCENT2 = dark ? pale[accentIndex] : strong[accentIndex];
        }

        if (dark) {
            BG = amoled ? 0xFF000000 : (mBackgroundStyle == 1 ? 0xFF1D2028 : 0xFF171A1F);
            CARD = mBackgroundStyle == 2 ? 0xFF20242C : (mBackgroundStyle == 1 ? 0xFF303541 : 0xFF292C35);
            CARD2 = mBackgroundStyle == 2 ? 0xFF303845 : (mBackgroundStyle == 1 ? 0xFF3A4353 : 0xFF343B4B);
            TXT = 0xFFE7E9EF;
            TXT_DIM = mHighContrast ? 0xFFD6DAE4 : 0xFFB4B9C5;
        } else {
            BG = mBackgroundStyle == 1 ? 0xFFFAF8FC : 0xFFF2F3F8;
            CARD = mBackgroundStyle == 2 ? 0xFFFFFFFF : (mBackgroundStyle == 1 ? 0xFFF0EEF5 : 0xFFFFFFFF);
            CARD2 = mBackgroundStyle == 2 ? 0xFFE0E4ED : 0xFFE6E9F1;
            TXT = 0xFF1B1D24;
            TXT_DIM = mHighContrast ? 0xFF454A57 : 0xFF626775;
        }
    }

    private String appVersionName() {
        try {
            android.content.pm.PackageInfo info = getPackageManager().getPackageInfo(getPackageName(), 0);
            return info.versionName == null ? "未知" : info.versionName;
        } catch (Throwable ignored) {
            return "未知";
        }
    }

    private void openThemePage() {
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putBoolean("theme_open", true).apply();
        if (mPages != null) for (View page : mPages) page.setVisibility(View.GONE);
        if (mNavigation != null) mNavigation.setVisibility(View.GONE);
        if (mThemePage != null) mThemePage.setVisibility(View.VISIBLE);
    }

    private void closeThemePage() {
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putBoolean("theme_open", false).apply();
        if (mThemePage != null) mThemePage.setVisibility(View.GONE);
        selectPage(3);
    }

    private void saveThemeInt(String key, int value) {
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putInt(key, value).apply();
        recreate();
    }

    private void saveThemeBoolean(String key, boolean value) {
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putBoolean(key, value).apply();
        recreate();
    }

    private int themeSwatchColor(int index) {
        int[] colors = {0xFFBECDF4, 0xFFF4C9AA, 0xFFF3B9CD, 0xFFE0C5F2};
        return colors[Math.max(0, Math.min(3, index))];
    }

    private View createThemePage() {
        FrameLayout page = new FrameLayout(this);
        page.setBackgroundColor(BG);

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(false);
        scroll.setVerticalScrollBarEnabled(false);
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(16), dp(12), dp(16), dp(28));

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = uiText("‹", 34, TXT, false);
        back.setGravity(Gravity.CENTER);
        back.setBackground(round(CARD, 24));
        top.addView(back, new LinearLayout.LayoutParams(dp(48), dp(48)));
        back.setOnClickListener(v -> closeThemePage());
        TextView title = uiText("主题设置", 26, TXT, false);
        LinearLayout.LayoutParams titleLp = new LinearLayout.LayoutParams(0, -2, 1f);
        titleLp.leftMargin = dp(14);
        top.addView(title, titleLp);
        content.addView(top);

        LinearLayout preview = new LinearLayout(this);
        preview.setGravity(Gravity.CENTER_VERTICAL);
        preview.setPadding(dp(14), dp(14), dp(14), dp(14));
        preview.setBackground(round(CARD, 26));
        LinearLayout phone = new LinearLayout(this);
        phone.setOrientation(LinearLayout.VERTICAL);
        phone.setPadding(dp(7), dp(8), dp(7), dp(8));
        phone.setBackground(round(CARD, 18));
        TextView miniTitle = uiText("Root Tool", 8, TXT, true);
        phone.addView(miniTitle);
        TextView miniHero = uiText("Ready", 10, TXT, true);
        miniHero.setGravity(Gravity.CENTER);
        miniHero.setBackground(round(ACCENT, 9));
        LinearLayout.LayoutParams miniHeroLp = new LinearLayout.LayoutParams(-1, dp(42));
        miniHeroLp.topMargin = dp(6);
        phone.addView(miniHero, miniHeroLp);
        LinearLayout miniRows = new LinearLayout(this);
        miniRows.setOrientation(LinearLayout.VERTICAL);
        for (int i = 0; i < 3; i++) {
            View miniRow = new View(this);
            miniRow.setBackground(round(CARD2, 5));
            LinearLayout.LayoutParams miniRowLp = new LinearLayout.LayoutParams(-1, dp(12));
            miniRowLp.topMargin = dp(5);
            miniRows.addView(miniRow, miniRowLp);
        }
        phone.addView(miniRows);
        preview.addView(phone, new LinearLayout.LayoutParams(dp(92), dp(146)));

        LinearLayout previewText = new LinearLayout(this);
        previewText.setOrientation(LinearLayout.VERTICAL);
        previewText.setPadding(dp(15), 0, 0, 0);
        previewText.addView(uiText("预览 · Material 3 Expressive", 15, TXT, true));
        previewText.addView(uiText((mThemeMode == 0 ? "跟随系统" : mThemeMode == 1 ? "浅色" : mThemeMode == 2 ? "深色" : "纯黑") +
                " · " + new String[]{"TonalSpot", "Neutral", "Vibrant", "Expressive"}[Math.max(0, Math.min(3, mPaletteStyle))],
                12, TXT_DIM, false));
        LinearLayout swatches = new LinearLayout(this);
        swatches.setGravity(Gravity.CENTER_VERTICAL);
        for (int i = 0; i < 4; i++) {
            View dot = new View(this);
            dot.setBackground(round(themeSwatchColor(i), 20));
            LinearLayout.LayoutParams dotLp = new LinearLayout.LayoutParams(dp(18), dp(18));
            dotLp.rightMargin = dp(7);
            swatches.addView(dot, dotLp);
        }
        LinearLayout.LayoutParams swatchLp = new LinearLayout.LayoutParams(-1, dp(28));
        swatchLp.topMargin = dp(5);
        previewText.addView(swatches, swatchLp);
        TextView note = uiText("预览设置会应用到当前工具界面。", 11, TXT_DIM, false);
        note.setPadding(0, dp(5), 0, 0);
        note.setLineSpacing(dp(2), 1f);
        previewText.addView(note);
        preview.addView(previewText, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout.LayoutParams previewLp = new LinearLayout.LayoutParams(-1, -2);
        previewLp.topMargin = dp(16);
        content.addView(preview, previewLp);

        String[] names = {"颜色", "背景", "图标文字", "首页卡片", "顶部栏", "底栏导航", "交互手势", "界面细节", "主题包"};
        String[] glyphs = {"◉", "▧", "Aa", "⌂", "▤", "▬", "↔", "▣", "◌"};
        LinearLayout grid = new LinearLayout(this);
        grid.setOrientation(LinearLayout.VERTICAL);
        grid.setPadding(dp(8), dp(8), dp(8), dp(8));
        grid.setBackground(round(CARD, 24));
        mThemeCategoryTiles = new LinearLayout[9];
        for (int rowIndex = 0; rowIndex < 3; rowIndex++) {
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            for (int col = 0; col < 3; col++) {
                final int index = rowIndex * 3 + col;
                LinearLayout tile = new LinearLayout(this);
                tile.setOrientation(LinearLayout.VERTICAL);
                tile.setGravity(Gravity.CENTER);
                tile.setPadding(dp(3), dp(8), dp(3), dp(8));
                tile.setBackground(round(index == mThemeCategory ? ACCENT : CARD2, 17));
                TextView glyph = uiText(glyphs[index], 21, index == mThemeCategory ? 0xFF273B5B : TXT, true);
                glyph.setGravity(Gravity.CENTER);
                TextView caption = uiText(names[index], 11, index == mThemeCategory ? 0xFF273B5B : TXT, false);
                caption.setGravity(Gravity.CENTER);
                tile.addView(glyph);
                tile.addView(caption);
                LinearLayout.LayoutParams tileLp = new LinearLayout.LayoutParams(0, dp(76), 1f);
                tileLp.setMargins(dp(3), dp(3), dp(3), dp(3));
                row.addView(tile, tileLp);
                mThemeCategoryTiles[index] = tile;
                tile.setOnClickListener(v -> selectThemeCategory(index));
            }
            grid.addView(row);
        }
        LinearLayout.LayoutParams gridLp = new LinearLayout.LayoutParams(-1, -2);
        gridLp.topMargin = dp(12);
        content.addView(grid, gridLp);

        mThemeContentHost = new LinearLayout(this);
        mThemeContentHost.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams detailLp = new LinearLayout.LayoutParams(-1, -2);
        detailLp.topMargin = dp(12);
        content.addView(mThemeContentHost, detailLp);

        scroll.addView(content, new ScrollView.LayoutParams(-1, -2));
        page.addView(scroll, new FrameLayout.LayoutParams(-1, -1));
        selectThemeCategory(getSharedPreferences("ui_preferences", MODE_PRIVATE).getInt("theme_category", 0));
        return page;
    }

    private void selectThemeCategory(int index) {
        if (mThemeCategoryTiles == null || mThemeContentHost == null) return;
        mThemeCategory = Math.max(0, Math.min(8, index));
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putInt("theme_category", mThemeCategory).apply();
        String[] names = {"颜色", "背景", "图标文字", "首页卡片", "顶部栏", "底栏导航", "交互手势", "界面细节", "主题包"};
        String[] glyphs = {"◉", "▧", "Aa", "⌂", "▤", "▬", "↔", "▣", "◌"};
        for (int i = 0; i < mThemeCategoryTiles.length; i++) {
            boolean selected = i == mThemeCategory;
            mThemeCategoryTiles[i].setBackground(round(selected ? ACCENT : CARD2, 17));
            TextView icon = (TextView) mThemeCategoryTiles[i].getChildAt(0);
            TextView text = (TextView) mThemeCategoryTiles[i].getChildAt(1);
            icon.setText(glyphs[i]);
            icon.setTextColor(selected ? 0xFF273B5B : TXT);
            text.setText(tr(names[i]));
            text.setTextColor(selected ? 0xFF273B5B : TXT);
        }
        mThemeContentHost.removeAllViews();
        mThemeContentHost.addView(createThemeCategoryContent(mThemeCategory),
                new LinearLayout.LayoutParams(-1, -2));
    }

    private View createThemeCategoryContent(int category) {
        LinearLayout panel = card();
        switch (category) {
            case 0:
                addThemeChoiceGroup(panel, "颜色模式",
                        new String[]{"跟随系统", "浅色", "深色", "纯黑"}, mThemeMode,
                        index -> saveThemeInt("theme_mode", index));
                addThemeChoiceGroup(panel, "主题色",
                        new String[]{"冰蓝", "暖杏", "玫瑰", "薰衣草"}, mThemeColor,
                        index -> saveThemeInt("theme_color", index));
                addThemeChoiceGroup(panel, "色彩风格",
                        new String[]{"TonalSpot", "Neutral", "Vibrant", "Expressive"}, mPaletteStyle,
                        index -> saveThemeInt("palette_style", index));
                panel.addView(uiText("色彩标准 · SPEC_2025", 12, TXT_DIM, false));
                break;
            case 1:
                addThemeChoiceGroup(panel, "背景样式",
                        new String[]{"标准", "柔和", "高对比"}, mBackgroundStyle,
                        index -> saveThemeInt("background_style", index));
                panel.addView(uiText("背景选项只调整本工具的界面底色，不会修改系统壁纸。", 12, TXT_DIM, false));
                break;
            case 2:
                addThemeChoiceGroup(panel, "字体大小",
                        new String[]{"紧凑", "标准", "宽松"}, mTextSizeChoice,
                        index -> saveThemeInt("text_size", index));
                panel.addView(uiText("调整文字比例，改变应用内主要文字的显示大小。", 12, TXT_DIM, false));
                break;
            case 3:
                addThemeChoiceGroup(panel, "卡片圆角",
                        new String[]{"紧凑", "标准", "圆润"}, mCardShapeChoice,
                        index -> saveThemeInt("card_shape", index));
                addThemeChoiceGroup(panel, "卡片间距",
                        new String[]{"紧凑", "标准", "宽松"}, mCardSpacingChoice,
                        index -> saveThemeInt("card_spacing", index));
                panel.addView(uiText("控制首页及列表卡片的圆角与分组间距。", 12, TXT_DIM, false));
                break;
            case 4:
                addThemeChoiceGroup(panel, "顶部标题",
                        new String[]{"标准", "紧凑"}, mCompactTopBar ? 1 : 0,
                        index -> saveThemeBoolean("compact_top_bar", index == 1));
                panel.addView(uiText("选择页面标题的显示密度。", 12, TXT_DIM, false));
                break;
            case 5:
                addThemeChoiceGroup(panel, "导航样式",
                        new String[]{"悬浮", "贴底"}, mFloatingNavigation ? 0 : 1,
                        index -> saveThemeBoolean("floating_navigation", index == 0));
                addThemeChoiceGroup(panel, "导航标签",
                        new String[]{"仅显示选中项", "始终显示"}, mShowAllNavLabels ? 1 : 0,
                        index -> saveThemeBoolean("show_all_nav_labels", index == 1));
                panel.addView(uiText("设置底部导航的停靠样式和标签显示方式。", 12, TXT_DIM, false));
                break;
            case 6:
                addThemeSwitchRow(panel, "触觉反馈",
                        "触摸导航项目时提供系统触觉反馈。", mHaptics, "haptics");
                break;
            case 7:
                addThemeSwitchRow(panel, "强调对比度",
                        "设置界面对比度并可恢复默认外观。", mHighContrast, "high_contrast");
                Button reset = smallBtn("重置主题");
                reset.setOnClickListener(v -> {
                    getSharedPreferences("ui_preferences", MODE_PRIVATE).edit()
                            .remove("theme_mode").remove("theme_color").remove("palette_style")
                            .remove("background_style").remove("text_size").remove("card_shape")
                            .remove("card_spacing").remove("floating_navigation").remove("show_all_nav_labels")
                            .remove("compact_top_bar").remove("haptics").remove("high_contrast")
                            .putBoolean("theme_open", true).apply();
                    recreate();
                });
                LinearLayout.LayoutParams resetLp = new LinearLayout.LayoutParams(-1, dp(46));
                resetLp.topMargin = dp(12);
                panel.addView(reset, resetLp);
                break;
            case 8:
                panel.addView(uiText("本工具没有内置第三方主题包商店。", 14, TXT, true));
                TextView desc = uiText("应用内暂未集成主题包导入；可查看上游项目了解主题系统。", 12, TXT_DIM, false);
                desc.setPadding(0, dp(7), 0, dp(12));
                panel.addView(desc);
                Button upstream = smallBtn("查看官方主题项目");
                upstream.setOnClickListener(v -> openOfficialRepository());
                panel.addView(upstream, new LinearLayout.LayoutParams(-1, dp(46)));
                break;
        }
        return panel;
    }

    private void addThemeChoiceGroup(LinearLayout parent, String title, String[] options,
                                     int selected, ThemeSelectionListener listener) {
        TextView heading = uiText(title, 13, TXT_DIM, true);
        LinearLayout.LayoutParams headingLp = new LinearLayout.LayoutParams(-1, -2);
        headingLp.topMargin = dp(10);
        headingLp.bottomMargin = dp(7);
        parent.addView(heading, headingLp);
        LinearLayout row = new LinearLayout(this);
        row.setGravity(Gravity.CENTER_VERTICAL);
        for (int i = 0; i < options.length; i++) {
            final int index = i;
            TextView option = uiText(options[i], options.length > 3 ? 10 : 11,
                    i == selected ? 0xFF273B5B : TXT, i == selected);
            option.setGravity(Gravity.CENTER);
            option.setPadding(dp(3), dp(8), dp(3), dp(8));
            option.setBackground(round(i == selected ? ACCENT : CARD2, 15));
            LinearLayout.LayoutParams optionLp = new LinearLayout.LayoutParams(0, dp(44), 1f);
            optionLp.setMargins(dp(2), 0, dp(2), 0);
            row.addView(option, optionLp);
            option.setOnClickListener(v -> listener.onSelect(index));
        }
        LinearLayout.LayoutParams rowLp = new LinearLayout.LayoutParams(-1, -2);
        rowLp.bottomMargin = dp(7);
        parent.addView(row, rowLp);
    }

    private void addThemeSwitchRow(LinearLayout parent, String title, String summary,
                                   boolean checked, String preferenceKey) {
        LinearLayout row = new LinearLayout(this);
        row.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout words = new LinearLayout(this);
        words.setOrientation(LinearLayout.VERTICAL);
        words.addView(uiText(title, 15, TXT, true));
        TextView hint = uiText(summary, 12, TXT_DIM, false);
        hint.setPadding(0, dp(3), 0, 0);
        words.addView(hint);
        row.addView(words, new LinearLayout.LayoutParams(0, -2, 1f));
        android.widget.Switch toggle = new android.widget.Switch(this);
        toggle.setChecked(checked);
        toggle.setOnCheckedChangeListener((button, value) -> saveThemeBoolean(preferenceKey, value));
        row.addView(toggle);
        parent.addView(row, new LinearLayout.LayoutParams(-1, -2));
    }

'''
s = s[:start] + new_method + helpers + s[end:]

# Fix pairing input handling, avoid a hard-coded ADB connect port, and quote
# commands safely when writing them to the temporary root-command channel.
source_field_old = "private EditText mCmd, mPairPort, mPairCode;"
source_field_new = "private EditText mCmd, mPairPort, mPairCode, mConnectPort;"
if s.count(source_field_old) != 1:
    raise SystemExit("Could not locate pairing input fields")
s = s.replace(source_field_old, source_field_new, 1)

pair_ui_old = """        mPairCode.setInputType(android.text.InputType.TYPE_CLASS_NUMBER |
                android.text.InputType.TYPE_NUMBER_VARIATION_PASSWORD);
        EditText[] pairFields = {mPairPort, mPairCode};"""
pair_ui_new = """        mPairCode.setInputType(android.text.InputType.TYPE_CLASS_NUMBER |
                android.text.InputType.TYPE_NUMBER_VARIATION_PASSWORD);
        mConnectPort = new EditText(this);
        mConnectPort.setHint(tr("无线调试连接端口（非配对端口）"));
        mConnectPort.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        EditText[] pairFields = {mPairPort, mPairCode, mConnectPort};"""
if s.count(pair_ui_old) != 1:
    raise SystemExit("Could not locate wireless pairing input block")
s = s.replace(pair_ui_old, pair_ui_new, 1)

pair_method_old = """    private void doPair() {
        final String port = mPairPort.getText().toString().trim();
        final String code = mPairCode.getText().toString().trim();
        if (port.isEmpty() || code.isEmpty()) { say("请填配对端口和 6 位码"); return; }
        mPairSucceeded = false;
        say("— 无线配对 —");
        new Thread(() -> {
            ensureAdb();
            step(0, true, "端口 " + port);
            String out = shOut("/data/local/tmp/adb pair 127.0.0.1:" + port + " " + code);
            boolean paired = out != null && (out.contains("Successfully paired") || out.contains("已成功配对"));
            step(1, paired, paired ? "已配对" : "配对失败");
            if (!paired) { say("配对输出：" + out); return; }

            String conn = shOut("/data/local/tmp/adb connect 127.0.0.1:5555");
            boolean connected = conn != null && (conn.contains("connected") || conn.contains("already"));
            step(2, connected, connected ? "连接成功" : "连接失败");

            String id = shOut("/data/local/tmp/adb -s 127.0.0.1:5555 shell id");
            boolean ok2 = id != null && id.contains("uid=");
            step(3, ok2, ok2 ? "验证通过" : "验证失败");
            if (ok2) say("adb shell: " + id.trim());

            String ps = shOut("ps -A 2>/dev/null | grep -c -E 'shizuku|stellar'");
            step(4, true, "已完成");
            say("adb 通道可用后，可改用无线调试直接执行命令");
        }, "pair").start();
    }"""
pair_method_new = """    private void doPair() {
        final String port = mPairPort.getText().toString().trim();
        final String code = mPairCode.getText().toString().trim();
        final String connectPort = mConnectPort.getText().toString().trim();
        if (!port.matches("[0-9]{1,5}") || Integer.parseInt(port) < 1 || Integer.parseInt(port) > 65535) {
            toast("配对端口必须是 1–65535 的数字"); return;
        }
        if (!code.matches("[0-9]{6}")) {
            toast("配对码必须为 6 位数字"); return;
        }
        if (!connectPort.isEmpty() &&
                (!connectPort.matches("[0-9]{1,5}") || Integer.parseInt(connectPort) < 1 || Integer.parseInt(connectPort) > 65535)) {
            toast("连接端口必须是 1–65535 的数字"); return;
        }
        say("— 无线配对 —");
        new Thread(() -> {
            if (!ensureAdb()) { say("ADB 未能正确部署，已停止配对"); return; }
            step(0, true, "配对端口 " + port);
            String out = shOut("/data/local/tmp/adb pair 127.0.0.1:" + port + " " + code);
            boolean paired = out != null && (out.contains("Successfully paired") || out.contains("已成功配对"));
            step(1, paired, paired ? "已配对" : "配对失败");
            if (!paired) { say("配对输出：" + out); return; }
            say("无线调试配对成功");
            if (connectPort.isEmpty()) {
                say("请在系统无线调试主页面查看“IP 地址和端口”，填入连接端口后再次执行配对连接。配对端口与连接端口通常不同。");
                return;
            }
            String conn = shOut("/data/local/tmp/adb connect 127.0.0.1:" + connectPort);
            boolean connected = conn != null && (conn.contains("connected") || conn.contains("already"));
            step(2, connected, connected ? "连接成功" : "连接失败");
            if (!connected) { say("ADB connect 输出：" + conn); return; }
            String id = shOut("/data/local/tmp/adb -s 127.0.0.1:" + connectPort + " shell id");
            boolean ok2 = id != null && id.contains("uid=");
            step(3, ok2, ok2 ? "验证通过" : "验证失败");
            if (ok2) say("adb shell: " + id.trim());
            step(4, ok2, ok2 ? "已完成" : "未验证");
            say(ok2 ? "无线调试连接已验证" : "已连接但 shell 验证未通过");
        }, "pair").start();
    }"""
pair_method_start = s.find("    private void doPair() {")
pair_method_end = s.find("    private void runCmd() {", pair_method_start)
if pair_method_start < 0 or pair_method_end < 0:
    raise SystemExit("Could not locate doPair method boundaries")
s = s[:pair_method_start] + pair_method_new + "\n\n" + s[pair_method_end:]

adb_old = """    private void ensureAdb() {
        if (mAdbReady) return;
        File ext = extDir();
        if (ext == null) { say("无目录"); return; }
        File f = new File(ext, "adb");
        try { if (!f.exists()) copyAsset("adb", f); } catch (Throwable t) { say("释放 adb 失败: " + t); return; }
        sh("cp '" + f.getAbsolutePath() + "' /data/local/tmp/adb && chmod 755 /data/local/tmp/adb && /data/local/tmp/adb version");
        mAdbReady = true;
    }"""
adb_new = """    private boolean ensureAdb() {
        if (mAdbReady) return true;
        File ext = extDir();
        if (ext == null) { say("无目录"); return false; }
        File f = new File(ext, "adb");
        try { if (!f.exists()) copyAsset("adb", f); } catch (Throwable t) { say("释放 adb 失败: " + t); return false; }
        String result = shOut("cp '" + f.getAbsolutePath() + "' /data/local/tmp/adb && chmod 755 /data/local/tmp/adb && /data/local/tmp/adb version");
        mAdbReady = result != null && result.contains("Android Debug Bridge version");
        if (!mAdbReady) say("ADB 部署或启动失败: " + result);
        return mAdbReady;
    }"""
if s.count(adb_old) != 1:
    raise SystemExit("Could not locate ensureAdb implementation")
s = s.replace(adb_old, adb_new, 1)

quote_anchor = """    private void runCmd() {"""
quote_method = """    private String shellQuote(String value) {
        if (value == null) return "''";
        return "'" + value.replace("'", "'\\\\''") + "'";
    }

"""
if s.count(quote_anchor) != 1:
    raise SystemExit("Could not locate runCmd for shell quoting helper")
s = s.replace(quote_anchor, quote_method + quote_anchor, 1)
s = s.replace(
    """        say("$ " + c);
        new Thread(() -> {
            try {
                if (mRootSw.isChecked()) {""",
    """        say("$ " + c);
        final boolean useRoot = mRootSw != null && mRootSw.isChecked();
        new Thread(() -> {
            try {
                if (useRoot) {""",
    1
)
s = s.replace(
    """                    sh("printf '%s' \\"" + c.replace("\\"", "\\\\\\"") + "\\" > /data/local/tmp/rootcmd.sh");""",
    """                    sh("printf '%s' " + shellQuote(c) + " > /data/local/tmp/rootcmd.sh");""",
    1
)

# Ensure the shell-quote transformation is actually applied to the pristine source.
root_cmd_line = None
source_lines = s.splitlines()
for line_index, line in enumerate(source_lines):
    if "rootcmd.sh" in line and "printf" in line:
        root_cmd_line = line_index
        break
if root_cmd_line is None:
    raise SystemExit("Could not locate root command writer")
source_lines[root_cmd_line] = """                    sh("printf '%s' " + shellQuote(c) + " > /data/local/tmp/rootcmd.sh");"""
s = "\n".join(source_lines) + "\n"
if "final boolean useRoot = mRootSw != null && mRootSw.isChecked();" not in s:
    raise SystemExit("Root checkbox state is not captured on the UI thread")

# Pairing codes are credentials for a short-lived ADB pairing session; do not persist them in logs.
s = s.replace(
    'say("通知抓取: 端口=" + p + " 配对码=" + c',
    'say("通知抓取: 端口=" + p + " 配对码=" + (c == null ? "无" : "已隐藏")',
    1
)
s = s.replace(
    'say("自动抓取: 端口=" + port + " 码=" + code);',
    'say("自动抓取: 端口=" + port + " 配对码已隐藏");',
    1
)

# A failed exploit must never reboot the device automatically without confirmation.
reboot_old = """    private void scheduleReboot(String why) {
        if (mRebootPending) return;
        mRebootPending = true;
        mCd = 10;
        say("失败原因: " + why);
        say("10 秒后自动重启（点下方按钮可取消）");
        tickReboot();
    }"""
reboot_new = """    private void scheduleReboot(String why) {
        say("失败原因: " + why);
        mUI.post(() -> new android.app.AlertDialog.Builder(this)
                .setTitle("操作未成功")
                .setMessage(why + "\\n\\n利用过程可能影响内核状态。是否现在重启设备？")
                .setPositiveButton("立即重启", (dialog, which) -> {
                    setState("正在重启", WARN);
                    new Thread(() -> sh("svc power reboot || reboot"), "reboot").start();
                })
                .setNegativeButton("暂不重启", (dialog, which) -> {
                    setState("操作失败 · 未重启", WARN);
                    say("用户选择暂不重启；请先检查日志和设备状态");
                })
                .setCancelable(false)
                .show());
    }"""
if s.count(reboot_old) != 1:
    raise SystemExit("Could not locate automatic reboot implementation")
s = s.replace(reboot_old, reboot_new, 1)

# Track successful pairing separately from the later ADB connect phase.
const_pair_field_old = "private boolean mPairPending = false;"
const_pair_field_new = "private boolean mPairPending = false;\n    private volatile boolean mPairSucceeded;"
if s.count(const_pair_field_old) != 1:
    raise SystemExit("Could not locate pairing state field")
s = s.replace(const_pair_field_old, const_pair_field_new, 1)

pair_button_anchor = """        pairing.addView(pairButton, pairButtonLp);
        modulePage.addView(pairing, cardLp());"""
pair_button_replacement = """        pairing.addView(pairButton, pairButtonLp);
        Button pairNowButton = smallBtn("使用已填写信息进行配对");
        pairNowButton.setOnClickListener(v -> doPair());
        LinearLayout.LayoutParams pairNowLp = new LinearLayout.LayoutParams(-1, dp(46));
        pairNowLp.topMargin = dp(8);
        pairing.addView(pairNowButton, pairNowLp);
        Button connectButton = smallBtn("配对后连接 ADB");
        connectButton.setOnClickListener(v -> connectAdb());
        LinearLayout.LayoutParams connectButtonLp = new LinearLayout.LayoutParams(-1, dp(46));
        connectButtonLp.topMargin = dp(8);
        pairing.addView(connectButton, connectButtonLp);
        modulePage.addView(pairing, cardLp());"""
if s.count(pair_button_anchor) != 1:
    raise SystemExit("Could not locate pairing button insertion point")
s = s.replace(pair_button_anchor, pair_button_replacement, 1)

# The successful pairing state is retained so a separate connection step does not
# attempt to reuse an already-consumed six-digit pairing code.
s = s.replace(
    'say("请在系统无线调试主页面查看“IP 地址和端口”，填入连接端口后再次执行配对连接。配对端口与连接端口通常不同。");',
    'mPairSucceeded = true;\n                say("请在系统无线调试主页面查看“IP 地址和端口”，填入连接端口后点击“配对后连接 ADB”。配对端口与连接端口通常不同。");',
    1
)
s = s.replace(
    'String conn = shOut("/data/local/tmp/adb connect 127.0.0.1:" + connectPort);\n            boolean connected = conn != null && (conn.contains("connected") || conn.contains("already"));\n            step(2, connected, connected ? "连接成功" : "连接失败");\n            if (!connected) { say("ADB connect 输出：" + conn); return; }\n            String id = shOut("/data/local/tmp/adb -s 127.0.0.1:" + connectPort + " shell id");\n            boolean ok2 = id != null && id.contains("uid=");\n            step(3, ok2, ok2 ? "验证通过" : "验证失败");\n            if (ok2) say("adb shell: " + id.trim());\n            step(4, ok2, ok2 ? "已完成" : "未验证");\n            say(ok2 ? "无线调试连接已验证" : "已连接但 shell 验证未通过");',
    'mPairSucceeded = true;\n            connectAdbToPort(connectPort);',
    1
)

connect_method = """    private void connectAdb() {
        final String port = mConnectPort.getText().toString().trim();
        if (!mPairSucceeded) { toast("请先完成无线调试配对"); return; }
        if (!port.matches("[0-9]{1,5}") || Integer.parseInt(port) < 1 || Integer.parseInt(port) > 65535) {
            toast("请输入无线调试主页面显示的连接端口"); return;
        }
        new Thread(() -> connectAdbToPort(port), "adb-connect").start();
    }

    private void connectAdbToPort(String port) {
        if (!ensureAdb()) { say("ADB 未能正确部署，无法连接"); return; }
        String conn = shOut("/data/local/tmp/adb connect 127.0.0.1:" + port);
        boolean connected = conn != null && (conn.contains("connected") || conn.contains("already"));
        step(2, connected, connected ? "连接成功" : "连接失败");
        if (!connected) { say("ADB connect 输出：" + conn); return; }
        String id = shOut("/data/local/tmp/adb -s 127.0.0.1:" + port + " shell id");
        boolean verified = id != null && id.contains("uid=");
        step(3, verified, verified ? "验证通过" : "验证失败");
        if (verified) say("adb shell: " + id.trim());
        step(4, verified, verified ? "已完成" : "未验证");
        say(verified ? "无线调试连接已验证" : "已连接但 shell 验证未通过");
    }

"""
run_cmd_anchor = """    private String shellQuote(String value) {"""
if s.count(run_cmd_anchor) != 1:
    raise SystemExit("Could not locate shellQuote insertion point")
s = s.replace(run_cmd_anchor, connect_method + run_cmd_anchor, 1)

# Do not include notification body in logs; it may contain the pairing code.
grab_log_old = """        say("通知抓取: 端口=" + p + " 配对码=" + c
            + (PairCodeListener.lastText != null ? " | " + PairCodeListener.lastText : ""));"""
grab_log_new = """        say("通知抓取: 端口=" + p + " 配对码=" + (c == null ? "无" : "已隐藏"));"""
if s.count(grab_log_old) == 1:
    s = s.replace(grab_log_old, grab_log_new, 1)

# Restrict notification parsing to actual wireless-debugging pairing notices.
listener_path = Path("app/src/com/unlock/tool/PairCodeListener.java")
if listener_path.is_file():
    listener = listener_path.read_text(encoding="utf-8")
    old_filter = """            boolean looksPairing = all.contains("配对") || all.contains("pair")
                    || pkg.contains("settings") || pkg.contains("android");"""
    new_filter = """            String lower = all.toLowerCase(java.util.Locale.ROOT);
            boolean looksPairing = lower.contains("配对") || lower.contains("pair")
                    || lower.contains("wireless debugging") || lower.contains("无线调试");
            if (!looksPairing || !(pkg.startsWith("com.android.") || pkg.equals("android"))) return;"""
    if listener.count(old_filter) != 1:
        raise SystemExit("Could not locate broad notification pairing filter")
    listener = listener.replace(old_filter, new_filter, 1)
    listener = listener.replace(
        '            lastText = all.trim();',
        '            lastText = "无线调试配对通知";',
        1
    )
    listener_path.write_text(listener, encoding="utf-8")
    pair_start_old = """    private void startPairFlow() {
        mPairPending = true;"""
    pair_start_new = """    private void startPairFlow() {
        mPairPending = true;
        PairCodeListener.lastCode = null;
        PairCodeListener.lastPort = null;"""
    if s.count(pair_start_old) != 1:
        raise SystemExit("Could not locate startPairFlow to clear stale pairing data")
    s = s.replace(pair_start_old, pair_start_new, 1)
else:
    raise SystemExit("PairCodeListener.java not found after source extraction")

# Apply dynamic spacing and typography settings to the original helper methods.
helper_changes = [
    ("        l.setPadding(dp(18), dp(17), dp(18), dp(17));\n        l.setBackground(round(CARD, 24));",
     "        l.setPadding(dp(mCardSpacingChoice == 0 ? 14 : mCardSpacingChoice == 2 ? 22 : 18), dp(mCardSpacingChoice == 0 ? 13 : mCardSpacingChoice == 2 ? 21 : 17), dp(mCardSpacingChoice == 0 ? 14 : mCardSpacingChoice == 2 ? 22 : 18), dp(mCardSpacingChoice == 0 ? 13 : mCardSpacingChoice == 2 ? 21 : 17));\n        l.setBackground(round(CARD, mCardRadius));"),
    ("        p.setMargins(0, dp(14), 0, 0);", "        p.setMargins(0, dp(mCardSpacing), 0, 0);"),
    ("        v.setText(s);\n        v.setTextSize(16);", "        v.setText(tr(s));\n        v.setTextSize(16 * mTextScale);"),
    ("        b.setText(s);", "        b.setText(tr(s));"),
    ("        b.setTextSize(13);", "        b.setTextSize(13 * mTextScale);")
]
for old, new in helper_changes:
    if s.count(old) != 1:
        raise SystemExit("Could not locate helper setting target: " + old[:45])
    s = s.replace(old, new, 1)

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
