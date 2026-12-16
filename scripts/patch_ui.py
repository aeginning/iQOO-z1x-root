#!/usr/bin/env python3
import re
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

# Make Android Back close the nested theme editor and refresh permissions on resume.
back_method = """    @Override public void onBackPressed() {
        if (mThemePage != null && mThemePage.getVisibility() == View.VISIBLE) {
            closeThemePage();
            return;
        }
        super.onBackPressed();
    }

"""
if s.count("    @Override public void onBackPressed()") == 0:
    resume_match = re.search(r"(?m)^    @Override\s+protected void onResume\(\)\s*\{", s)
    if resume_match:
        s = s[:resume_match.start()] + back_method + s[resume_match.start():]
    else:
        class_end = s.rfind("\n}")
        if class_end < 0:
            raise SystemExit("Could not locate MainActivity class end for back navigation fix")
        s = s[:class_end] + "\n\n" + back_method + s[class_end:]
if "refreshPermissionStatus();" not in s:
    resume_match = re.search(r"(?m)^    @Override\s+protected void onResume\(\)\s*\{", s)
    if resume_match:
        insert_at = resume_match.end()
        s = s[:insert_at] + "\n        refreshPermissionStatus();" + s[insert_at:]
    else:
        class_end = s.rfind("\n}")
        if class_end < 0:
            raise SystemExit("Could not locate MainActivity class end for permission refresh")
        s = s[:class_end] + "\n    @Override protected void onResume() {\n        super.onResume();\n        refreshPermissionStatus();\n    }\n" + s[class_end:]

on_create_old = "        super.onCreate(b);\n        try {"
if s.count(on_create_old) != 1:
    raise SystemExit("Could not locate onCreate for appearance initialization")
s = s.replace(on_create_old, "        super.onCreate(b);\n        loadAppearancePrefs();\n        try {", 1)

# Show the temporary-root safety notice on every fresh app entry.
notice_method = r'''    private void showRiskNotice() {
        boolean english = isEnglish();
        String intro = english
                ? "Temporary Root can grant system-level access and may affect system integrity, startup behavior, and personal data. This is a high-risk operation; there is no universal one-tap rollback."
                : "临时 Root 会让应用或命令获得高于普通应用的系统权限，可能影响系统完整性、启动流程和个人数据。这属于高风险操作，不存在适用于所有设备的一键回退保证。";
        String[][] sections = english
                ? new String[][] {
                    {"Device and data", "Failure or incompatibility may cause data loss, crashes, boot problems, or affect updates and warranty."},
                    {"Security and privacy", "Elevated apps or commands may access sensitive data. Avoid banking and payment apps; never use untrusted files."},
                    {"Before use", "Back up data, prepare a recovery method, and use only a device you own or are authorized to test. Temporary Root may leave changes behind; compatibility and success are not guaranteed."}
                }
                : new String[][] {
                    {"设备与数据", "操作失败或机型不兼容可能导致数据丢失、系统崩溃或无法启动，也可能影响系统更新与保修。"},
                    {"安全与隐私", "提权后的应用或命令可能读取敏感数据。操作期间避免使用网银、支付应用，不要运行来源不明的文件。"},
                    {"使用前确认", "请先备份数据并准备恢复方案，仅在自有或明确授权的设备上使用。临时 Root 可能留下修改痕迹，且不保证兼容或成功。"}
                };

        android.widget.LinearLayout body = new android.widget.LinearLayout(this);
        body.setOrientation(android.widget.LinearLayout.VERTICAL);
        body.setPadding(dp(16), dp(12), dp(16), dp(14));
        body.setGravity(android.view.Gravity.CENTER_HORIZONTAL);

        android.widget.TextView riskLabel = new android.widget.TextView(this);
        riskLabel.setText(english ? "HIGH-RISK OPERATION" : "高风险操作");
        riskLabel.setTextSize(12.5f * mTextScale);
        riskLabel.setTextColor(ACCENT2);
        riskLabel.setTypeface(null, android.graphics.Typeface.BOLD);
        riskLabel.setIncludeFontPadding(false);
        riskLabel.setGravity(android.view.Gravity.CENTER);
        body.addView(riskLabel, new android.widget.LinearLayout.LayoutParams(-1, -2));

        android.widget.TextView introView = new android.widget.TextView(this);
        introView.setText(intro);
        introView.setTextSize(14f * mTextScale);
        introView.setTextColor(TXT);
        introView.setLineSpacing(dp(4), mLineSpacingScale);
        introView.setIncludeFontPadding(false);
        introView.setGravity(android.view.Gravity.CENTER);
        android.widget.LinearLayout.LayoutParams introParams =
                new android.widget.LinearLayout.LayoutParams(-1, -2);
        introParams.topMargin = dp(7);
        body.addView(introView, introParams);

        for (int i = 0; i < sections.length; i++) {
            android.widget.TextView heading = new android.widget.TextView(this);
            heading.setText(sections[i][0]);
            heading.setTextSize(14f * mTextScale);
            heading.setTextColor(ACCENT2);
            heading.setTypeface(null, android.graphics.Typeface.BOLD);
            heading.setIncludeFontPadding(false);
            heading.setGravity(android.view.Gravity.CENTER);
            android.widget.LinearLayout.LayoutParams headingParams =
                    new android.widget.LinearLayout.LayoutParams(-1, -2);
            headingParams.topMargin = dp(i == 0 ? 15 : 13);
            body.addView(heading, headingParams);

            android.widget.TextView detail = new android.widget.TextView(this);
            detail.setText(sections[i][1]);
            detail.setTextSize(13.5f * mTextScale);
            detail.setTextColor(TXT_DIM);
            detail.setLineSpacing(dp(4), mLineSpacingScale);
            detail.setIncludeFontPadding(false);
            detail.setGravity(android.view.Gravity.CENTER);
            android.widget.LinearLayout.LayoutParams detailParams =
                    new android.widget.LinearLayout.LayoutParams(-1, -2);
            detailParams.topMargin = dp(4);
            body.addView(detail, detailParams);
        }

        android.widget.TextView acknowledgmentTitle = new android.widget.TextView(this);
        acknowledgmentTitle.setText(english ? "Before you continue" : "继续前请确认");
        acknowledgmentTitle.setTextSize(14f * mTextScale);
        acknowledgmentTitle.setTextColor(ACCENT2);
        acknowledgmentTitle.setTypeface(null, android.graphics.Typeface.BOLD);
        acknowledgmentTitle.setIncludeFontPadding(false);
        acknowledgmentTitle.setGravity(android.view.Gravity.CENTER);
        android.widget.LinearLayout.LayoutParams acknowledgmentTitleParams =
                new android.widget.LinearLayout.LayoutParams(-1, -2);
        acknowledgmentTitleParams.topMargin = dp(12);
        body.addView(acknowledgmentTitle, acknowledgmentTitleParams);

        android.widget.TextView acknowledgment = new android.widget.TextView(this);
        acknowledgment.setText(english
                ? "I have read and understood these risks, have backed up important data and prepared a recovery method, and will use this app only on a device I own or am authorized to test."
                : "我已阅读并理解以上风险，已备份重要数据并准备恢复方案，且只会在自有或已获授权的设备上使用本应用。");
        acknowledgment.setTextSize(13.5f * mTextScale);
        acknowledgment.setTextColor(TXT);
        acknowledgment.setLineSpacing(dp(4), mLineSpacingScale);
        acknowledgment.setIncludeFontPadding(false);
        acknowledgment.setGravity(android.view.Gravity.CENTER);
        android.widget.LinearLayout.LayoutParams acknowledgmentParams =
                new android.widget.LinearLayout.LayoutParams(-1, -2);
        acknowledgmentParams.topMargin = dp(5);
        body.addView(acknowledgment, acknowledgmentParams);

        android.widget.ScrollView scroll = new android.widget.ScrollView(this);
        scroll.setFillViewport(false);
        scroll.setSmoothScrollingEnabled(true);
        scroll.setVerticalScrollBarEnabled(true);
        scroll.setScrollbarFadingEnabled(false);
        scroll.setClipToPadding(false);
        scroll.setBackground(round(CARD, 18));
        scroll.addView(body, new android.widget.ScrollView.LayoutParams(-1, -2));

        int screenHeight = getResources().getDisplayMetrics().heightPixels;
        int availableHeight = Math.max(dp(120), screenHeight - dp(240));
        int noticeHeight = Math.min(dp(340), availableHeight);
        scroll.setLayoutParams(new android.view.ViewGroup.LayoutParams(-1, noticeHeight));

        android.app.AlertDialog dialog = new android.app.AlertDialog.Builder(this)
                .setTitle(english ? "Temporary Root Risk Notice" : "临时 Root 风险告知")
                .setView(scroll)
                .setPositiveButton(english ? "I understand; continue" : "我已了解风险，继续", (d, which) -> { })
                .setNegativeButton(english ? "Exit app" : "退出应用", (d, which) -> finish())
                .setCancelable(false)
                .create();
        dialog.setOnShowListener(ignored -> {
            android.view.Window window = dialog.getWindow();
            if (window != null) {
                int screenWidth = getResources().getDisplayMetrics().widthPixels;
                int dialogWidth = Math.max(dp(1), Math.min(dp(440), screenWidth - dp(48)));
                window.setLayout(dialogWidth, android.view.ViewGroup.LayoutParams.WRAP_CONTENT);
            }
            int titleId = getResources().getIdentifier("alertTitle", "id", "android");
            android.widget.TextView title = titleId == 0 ? null : dialog.findViewById(titleId);
            if (title != null) title.setGravity(android.view.Gravity.CENTER);
            android.widget.Button positive = dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE);
            android.widget.Button negative = dialog.getButton(android.app.AlertDialog.BUTTON_NEGATIVE);
            if (positive != null) {
                positive.setTextColor(ACCENT);
                positive.setTypeface(null, android.graphics.Typeface.BOLD);
            }
            if (negative != null) negative.setTextColor(TXT_DIM);
        });
        dialog.show();
    }

'''

elevation_method = r'''    private void showElevationConfirmation(Runnable onConfirm) {
        android.widget.TextView body = new android.widget.TextView(this);
        body.setText(isEnglish()
                ? "Privilege escalation is about to start. It may cause data loss, system instability, boot loops, malfunction, or an unrecoverable device. Temporary privilege escalation does not guarantee that no changes remain. Confirm that important data is backed up and that you are using a device you own or are explicitly authorized to use.\n\nRead this notice and wait 3 seconds. Press Confirm again afterward to start."
                : "即将开始提权。提权可能造成数据丢失、系统不稳定、无限重启、功能异常或设备无法恢复；临时提权也不保证无残留。请确认已备份重要数据，并仅在自有或明确授权的设备上操作。\n\n请完整阅读并等待 3 秒，之后再次按下“确定”才会开始提权。");
        body.setTextSize(14 * mTextScale);
        body.setTextColor(TXT);
        body.setLineSpacing(dp(Math.round(5 * mLineSpacingScale)), mLineSpacingScale);
        body.setGravity(android.view.Gravity.TOP | android.view.Gravity.START);
        body.setPadding(dp(18), dp(12), dp(18), dp(12));
        android.widget.ScrollView scroll = new android.widget.ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setVerticalScrollBarEnabled(true);
        scroll.setBackgroundColor(CARD);
        scroll.addView(body, new android.widget.ScrollView.LayoutParams(-1, -2));
        int screenHeight = getResources().getDisplayMetrics().heightPixels;
        int confirmationHeight = Math.min(dp(320), Math.max(dp(120), screenHeight - dp(240)));
        scroll.setLayoutParams(new android.view.ViewGroup.LayoutParams(-1, confirmationHeight));
        android.app.AlertDialog dialog = new android.app.AlertDialog.Builder(this)
                .setTitle(isEnglish() ? "Pre-escalation Risk Confirmation" : "提权前风险确认")
                .setView(scroll)
                .setPositiveButton(isEnglish() ? "Confirm" : "确定", null)
                .setNegativeButton(isEnglish() ? "Cancel" : "取消", (d, which) -> { })
                .setCancelable(false)
                .create();
        dialog.setOnShowListener(ignored -> {
            android.widget.Button confirm = dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE);
            confirm.setEnabled(false);
            confirm.setText(isEnglish() ? "Read for 3 seconds" : "请阅读 3 秒");
            final int[] remaining = {3};
            android.os.Handler handler = new android.os.Handler(android.os.Looper.getMainLooper());
            Runnable countdown = new Runnable() {
                @Override public void run() {
                    if (!dialog.isShowing()) return;
                    remaining[0]--;
                    if (remaining[0] <= 0) {
                        confirm.setText(isEnglish() ? "Confirm" : "确定");
                        confirm.setEnabled(true);
                    } else {
                        confirm.setText(isEnglish() ? "Read for " + remaining[0] + "s" : "请阅读 " + remaining[0] + " 秒");
                        handler.postDelayed(this, 1000);
                    }
                }
            };
            dialog.setOnDismissListener(d -> handler.removeCallbacks(countdown));
            handler.postDelayed(countdown, 1000);
            confirm.setOnClickListener(v -> {
                dialog.dismiss();
                if (onConfirm != null) onConfirm.run();
            });
        });
        dialog.show();
    }

'''
notice_anchor = "    private View buildUi() {"
if s.count(notice_anchor) != 1:
    raise SystemExit("Could not locate buildUi for risk notice method")
s = s.replace(notice_anchor, notice_method + elevation_method + notice_anchor, 1)
create_match = re.search(r"(?m)^(\s*)setContentView\([^;]+;\s*$", s)
if create_match is None:
    raise SystemExit("Could not locate setContentView to display risk notice")
create_line = create_match.group(0)
if not re.search(r"(?m)^\s*showRiskNotice\(\);\s*$", s):
    s = s.replace(create_line, create_line + "\n" + create_match.group(1) + "showRiskNotice();", 1)

field_new = """private TextView mLog, mStateLine, mChip, mRootState, mShizukuStatusValue, mWirelessStatusValue, mHomePermissionHint, mSchemeShizukuOption, mSchemeAdbOption;\n    private LinearLayout mSchemePanel;\n    private int mExecutionScheme;\n    private volatile boolean mAdbShellReady;\n    private volatile String mAdbEndpoint = "";\n    private File mAdbBinary;
    private View[] mPages;
    private LinearLayout[] mNavItems;
    private TextView[] mNavIcons, mNavLabels;
    private int mSelectedPage;
    private View mThemePage;
    private LinearLayout mNavigation, mThemeContentHost;
    private LinearLayout[] mThemeCategoryTiles;
    private int mThemeMode, mThemeColor, mPaletteStyle, mBackgroundStyle, mIconSizeChoice, mCustomAccentColor;
    private int mTextSizeChoice, mCardShapeChoice, mCardSpacingChoice, mLineSpacingChoice, mPageInsetChoice, mThemeCategory;
    private float mTextScale = 1f, mIconScale = 1f, mCardRadius = 24f, mCardSpacing = 14f, mLineSpacingScale = 1f, mPageInset = 16f;
    private boolean mFloatingNavigation = true, mShowAllNavLabels;
    private boolean mCompactTopBar, mHaptics = true, mHighContrast;
    private int mMotionLevel;"""
# Replace the TextView declaration that owns the original log view. Do not
# assume the other fields are present or declared in a particular order.
field_match = re.search(r"(?m)^\s*private\s+TextView\s+[^;]*\bmLog\b[^;]*;", s)
if field_match is None:
    field_match = re.search(r"(?m)^\s*TextView\s+[^;]*\bmLog\b[^;]*;", s)
if field_match is None:
    raise SystemExit("Could not locate the TextView declaration containing mLog")
s = s[:field_match.start()] + "    " + field_new + s[field_match.end():]

start = s.index("    private View buildUi() {")
end = s.index("    private LinearLayout card() {", start)

new_method = r'''    private View buildUi() {
        FrameLayout root = new FrameLayout(this) {
            @Override public boolean dispatchTouchEvent(android.view.MotionEvent event) {
                if (event.getAction() == android.view.MotionEvent.ACTION_DOWN
                        && mSchemePanel != null && mSchemePanel.getVisibility() == View.VISIBLE) {
                    android.graphics.Rect trigger = new android.graphics.Rect();
                    android.graphics.Rect panel = new android.graphics.Rect();
                    mRootState.getGlobalVisibleRect(trigger);
                    mSchemePanel.getGlobalVisibleRect(panel);
                    int x = (int) event.getRawX(), y = (int) event.getRawY();
                    if (!trigger.contains(x, y) && !panel.contains(x, y)) hideExecutionSchemePicker();
                }
                return super.dispatchTouchEvent(event);
            }
        };
        root.setBackgroundColor(BG);

        LinearLayout home = new LinearLayout(this);
        home.setOrientation(LinearLayout.VERTICAL);
        home.setPadding(dp(mPageInset), dp(12), dp(mPageInset), dp(mFloatingNavigation ? 108 : 76));

        LinearLayout homeHeader = new LinearLayout(this);
        homeHeader.setGravity(Gravity.CENTER_VERTICAL);
        TextView store = uiText("▤", 25 * mIconScale, TXT, true);
        store.setGravity(Gravity.CENTER);
        store.setBackground(round(CARD, 15));
        homeHeader.addView(store, new LinearLayout.LayoutParams(dp(44), dp(44)));
        store.setOnClickListener(v -> showAboutDialog());

        TextView appTitle = uiText("临时 Root 工具", 25, TXT, false);
        appTitle.setSingleLine(true);
        appTitle.setEllipsize(android.text.TextUtils.TruncateAt.END);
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
        heroContent.setPadding(dp(22), dp(16), dp(22), dp(16));
        LinearLayout tags = new LinearLayout(this);
        tags.setGravity(Gravity.CENTER_VERTICAL);
        tags.addView(statusTag("Built-in", 0xFF334969, 0xFFE0E9FF));
        TextView gapTag = new TextView(this);
        tags.addView(gapTag, new LinearLayout.LayoutParams(dp(8), 1));
        tags.addView(statusTag("临时 Root", 0xFF8F4146, 0xFFFFE1E2));
        heroContent.addView(tags);
        View heroSpace = new View(this);
        heroContent.addView(heroSpace, new LinearLayout.LayoutParams(1, 0, 1f));

        mStateLine = uiText("待启动", 24, 0xFF263B5A, true);
        mStateLine.setMaxLines(2);
        mStateLine.setEllipsize(android.text.TextUtils.TruncateAt.END);
        mStateLine.setPadding(0, dp(12), 0, 0);
        heroContent.addView(mStateLine);
        mHomePermissionHint = uiText("正在识别授权状态…", 12, 0xFF344B6D, false);
        TextView heroSub = uiText("内核：" + safeProperty("os.version"), 12, 0xFF344B6D, false);
        heroSub.setTypeface(Typeface.MONOSPACE);
        heroSub.setPadding(0, dp(5), 0, 0);
        heroContent.addView(heroSub);
        mHomePermissionHint.setPadding(0, dp(5), 0, 0);
        heroContent.addView(mHomePermissionHint);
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
        hero.addView(heroContent, new FrameLayout.LayoutParams(-1, dp(204)));
        home.addView(hero, cardLp());

        LinearLayout stats = new LinearLayout(this);
        stats.setOrientation(LinearLayout.HORIZONTAL);
        stats.addView(statTile("ADB", "Shizuku 授权"), new LinearLayout.LayoutParams(0, dp(88), 1f));
        View statGap = new View(this);
        stats.addView(statGap, new LinearLayout.LayoutParams(dp(8), 1));
        stats.addView(statTile("ADB", "无线调试授权"), new LinearLayout.LayoutParams(0, dp(88), 1f));
        home.addView(stats, cardLp());

        LinearLayout spec = card();
        spec.setPadding(dp(16), dp(4), dp(16), dp(4));
        addSpecRow(spec, "内核版本", safeProperty("os.version"));
        addSpecRow(spec, "适配的型号", "K40 / K40S / K30 Pro");
        addSpecRow(spec, "提权方式", "GL12 + Shizuku");
        addSpecRow(spec, "设备型号", currentDeviceModel());
        addSpecRow(spec, "系统版本", "Android " + android.os.Build.VERSION.RELEASE);
        addSpecRow(spec, "系统指纹", android.os.Build.FINGERPRINT);
        home.addView(spec, cardLp());

        LinearLayout rootPage = new LinearLayout(this);
        rootPage.setOrientation(LinearLayout.VERTICAL);
        rootPage.setPadding(dp(mPageInset), dp(12), dp(mPageInset), dp(mFloatingNavigation ? 108 : 76));
        addPageTitle(rootPage, "终端");

        LinearLayout rootCard = card();
        rootCard.addView(label("临时 Root"));
        mRootState = uiText("更改方案", 14, ACCENT2, true);
        mRootState.setPadding(0, dp(8), 0, dp(16));
        mRootState.setText("当前方案：Shizuku 授权 · 更改方案 ▾");
        mRootState.setOnClickListener(v -> toggleExecutionSchemePicker());
        mRootState.setClickable(true);
        rootCard.addView(mRootState);
        mSchemePanel = new LinearLayout(this);
        mSchemePanel.setOrientation(LinearLayout.VERTICAL);
        mSchemePanel.setPadding(dp(8), dp(6), dp(8), dp(6));
        mSchemePanel.setBackground(round(CARD2, 16));
        mSchemeShizukuOption = executionSchemeOption("Shizuku 授权");
        mSchemeAdbOption = executionSchemeOption("无线调试授权");
        mSchemePanel.addView(mSchemeShizukuOption);
        mSchemePanel.addView(mSchemeAdbOption);
        mSchemePanel.setVisibility(View.GONE);
        LinearLayout.LayoutParams schemePanelLp = new LinearLayout.LayoutParams(-1, -2);
        schemePanelLp.topMargin = dp(6);
        rootCard.addView(mSchemePanel, schemePanelLp);
        mSchemeShizukuOption.setOnClickListener(v -> selectExecutionScheme(0));
        mSchemeAdbOption.setOnClickListener(v -> selectExecutionScheme(1));
        refreshExecutionSchemePicker();
        mStart = new Button(this);
        mStart.setText(tr("开始提权"));
        mStart.setTextSize(15 * mTextScale);
        mStart.setAllCaps(false);
        mStart.setTextColor(0xFF26344D);
        mStart.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        mStart.setBackground(round(ACCENT, 24));
        mStart.setOnClickListener(v -> {
            if (mRebootPending) { cancelReboot(); return; }
            showElevationConfirmation(() -> onRun());
        });
        rootCard.addView(mStart, new LinearLayout.LayoutParams(-1, dp(52)));
        rootPage.addView(rootCard, cardLp());

        LinearLayout terminal = card();
        terminal.addView(label("Shell 终端"));
        TextView terminalHint = uiText("输入命令并选择执行权限。Root 模式默认关闭。", 12, TXT_DIM, false);
        terminalHint.setPadding(0, dp(5), 0, dp(12));
        terminal.addView(terminalHint);

        LinearLayout rootMode = new LinearLayout(this);
        rootMode.setGravity(Gravity.CENTER_VERTICAL);
        rootMode.setPadding(dp(12), dp(8), dp(10), dp(8));
        rootMode.setBackground(round(CARD2, 16));
        LinearLayout rootModeText = new LinearLayout(this);
        rootModeText.setOrientation(LinearLayout.VERTICAL);
        rootModeText.addView(uiText("Root Shell 执行", 14, TXT, true));
        TextView rootModeHint = uiText(
                getSharedPreferences("ui_preferences", MODE_PRIVATE).getBoolean("root_shell_enabled", false)
                        ? "Root Shell 已启用；执行命令将尝试使用 Root 权限。"
                        : "默认关闭；仅在确有需要且设备已具备 Root 时启用。",
                11, TXT_DIM, false);
        rootModeHint.setPadding(0, dp(3), 0, 0);
        rootModeText.addView(rootModeHint);
        rootMode.addView(rootModeText, new LinearLayout.LayoutParams(0, -2, 1f));
        mRootSw = new android.widget.CheckBox(this);
        mRootSw.setText("");
        mRootSw.setButtonTintList(android.content.res.ColorStateList.valueOf(ACCENT2));
        mRootSw.setChecked(getSharedPreferences("ui_preferences", MODE_PRIVATE)
                .getBoolean("root_shell_enabled", false));
        mRootSw.setContentDescription(tr("使用 Root 权限"));
        mRootSw.setOnCheckedChangeListener((button, checked) -> {
            getSharedPreferences("ui_preferences", MODE_PRIVATE).edit()
                    .putBoolean("root_shell_enabled", checked).apply();
            rootModeHint.setText(tr(checked
                    ? "Root Shell 已启用；执行命令将尝试使用 Root 权限。"
                    : "默认关闭；仅在确有需要且设备已具备 Root 时启用。"));
            if (mHaptics) button.performHapticFeedback(android.view.HapticFeedbackConstants.VIRTUAL_KEY);
        });
        rootMode.addView(mRootSw, new LinearLayout.LayoutParams(-2, -2));
        rootMode.setOnClickListener(v -> mRootSw.setChecked(!mRootSw.isChecked()));
        LinearLayout.LayoutParams rootModeLp = new LinearLayout.LayoutParams(-1, -2);
        rootModeLp.bottomMargin = dp(10);
        terminal.addView(rootMode, rootModeLp);

        mCmd = new EditText(this);
        mCmd.setHint(tr("例如：id   /   getenforce   /   ls /data/adb"));
        mCmd.setTextSize(13 * mTextScale);
        mCmd.setSingleLine(true);
        mCmd.setTextColor(TXT);
        mCmd.setHintTextColor(TXT_DIM);
        mCmd.setPadding(dp(14), dp(12), dp(14), dp(12));
        mCmd.setBackground(round(0xFF171A1F, 14));
        terminal.addView(mCmd, new LinearLayout.LayoutParams(-1, dp(50)));
        mRunBtn = smallBtn("执行命令");
        mRunBtn.setOnClickListener(v -> runCmd());
        LinearLayout.LayoutParams runButtonLp = new LinearLayout.LayoutParams(-1, dp(46));
        runButtonLp.topMargin = dp(10);
        terminal.addView(mRunBtn, runButtonLp);
        rootPage.addView(terminal, cardLp());

        LinearLayout modulePage = new LinearLayout(this);
        modulePage.setOrientation(LinearLayout.VERTICAL);
        modulePage.setPadding(dp(mPageInset), dp(12), dp(mPageInset), dp(mFloatingNavigation ? 108 : 76));
        addPageTitle(modulePage, "无线调试");

        LinearLayout wirelessIntro = card();
        wirelessIntro.addView(label("通过无线调试启动"));
        TextView wirelessDesc = uiText("通过无线调试启动适用于 Android 11 或以上版本。此方式无需连接电脑。由于系统限制，每次重新启动后都需要再次进行启动步骤。", 12, TXT_DIM, false);
        wirelessDesc.setPadding(0, dp(6), 0, dp(12));
        wirelessDesc.setLineSpacing(dp(Math.round(3 * mLineSpacingScale)), mLineSpacingScale);
        wirelessIntro.addView(wirelessDesc);
        modulePage.addView(wirelessIntro, cardLp());

        LinearLayout enableCard = card();
        enableCard.addView(label("启用无线调试"));
        TextView enableDesc = uiText("在网络上搜索如何为您的机型启用“开发者选项”\n\n启用“开发者选项”和“USB 调试”\n\n进入“无线调试”\n\n启用“无线调试”", 13, TXT, false);
        enableDesc.setPadding(0, dp(8), 0, dp(12));
        enableDesc.setLineSpacing(dp(Math.round(4 * mLineSpacingScale)), mLineSpacingScale);
        enableCard.addView(enableDesc);
        Button openDeveloper = smallBtn("打开开发者选项");
        openDeveloper.setOnClickListener(v -> {
            try { startActivity(new android.content.Intent("android.settings.APPLICATION_DEVELOPMENT_SETTINGS")); }
            catch (Throwable t) { try { startActivity(new android.content.Intent(android.provider.Settings.ACTION_SETTINGS)); } catch (Throwable ignored) { toast("无法打开系统设置"); } }
        });
        enableCard.addView(openDeveloper, new LinearLayout.LayoutParams(-1, dp(46)));
        modulePage.addView(enableCard, cardLp());

        LinearLayout pairing = card();
        pairing.addView(label("配对（仅需一次）"));
        TextView pairDesc = uiText("在本应用内开始配对。启用无线调试后，点按“无线调试”中的“使用配对码配对设备”。本应用会显示可输入六位配对码的通知；请在通知中手动输入系统显示的配对码。", 13, TXT, false);
        pairDesc.setPadding(0, dp(7), 0, dp(12));
        pairDesc.setLineSpacing(dp(Math.round(4 * mLineSpacingScale)), mLineSpacingScale);
        pairing.addView(pairDesc);
        Button pairButton = smallBtn("开始配对");
        pairButton.setOnClickListener(v -> startPairFlow());
        pairing.addView(pairButton, new LinearLayout.LayoutParams(-1, dp(48)));
        TextView pairStatus = uiText("请允许本应用发送通知；配对码需要在本应用弹出的通知中手动输入。", 11, TXT_DIM, false);
        pairStatus.setPadding(0, dp(9), 0, 0);
        pairing.addView(pairStatus);
        Button notificationSettings = smallBtn("通知权限设置");
        notificationSettings.setOnClickListener(v -> {
            try {
                android.content.Intent intent = new android.content.Intent("android.settings.APP_NOTIFICATION_SETTINGS");
                intent.putExtra("android.provider.extra.APP_PACKAGE", getPackageName());
                intent.putExtra("app_package", getPackageName());
                intent.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
                startActivity(intent);
            } catch (Throwable t) {
                try { startActivity(new android.content.Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        android.net.Uri.parse("package:" + getPackageName()))); }
                catch (Throwable ignored) { toast("无法打开本应用通知设置"); }
            }
        });
        LinearLayout.LayoutParams notificationLp = new LinearLayout.LayoutParams(-1, dp(44));
        notificationLp.topMargin = dp(8);
        pairing.addView(notificationSettings, notificationLp);
        modulePage.addView(pairing, cardLp());

        // Keep an in-memory log buffer for diagnostic copy actions without a
        // separate tools/log panel on the wireless-debugging page.
        mLog = new TextView(this);
        mLog.setTextSize(12 * mTextScale);
        mLog.setTextColor(0xFFC3C7D0);
        mLog.setTypeface(Typeface.MONOSPACE);
        mLog.setTextIsSelectable(true);

        LinearLayout settings = new LinearLayout(this);
        settings.setOrientation(LinearLayout.VERTICAL);
        settings.setPadding(dp(mPageInset), dp(12), dp(mPageInset), dp(mFloatingNavigation ? 108 : 76));
        addPageTitle(settings, "关于应用");

        LinearLayout aboutHeader = card();
        aboutHeader.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout appIdentity = new LinearLayout(this);
        appIdentity.setGravity(Gravity.CENTER_VERTICAL);
        TextView appMark = uiText("◈", 30 * mIconScale, ACCENT2, true);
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
        addMenuRow(appPermissions, "▧", "通知权限", "用于显示无线调试配对码输入通知", "›", false, false,
                v -> {
                    try {
                        android.content.Intent intent = new android.content.Intent("android.settings.APP_NOTIFICATION_SETTINGS");
                        intent.putExtra("android.provider.extra.APP_PACKAGE", getPackageName());
                        intent.putExtra("app_package", getPackageName());
                        startActivity(intent);
                    } catch (Throwable t) {
                        try { startActivity(new android.content.Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                                android.net.Uri.parse("package:" + getPackageName()))); }
                        catch (Throwable ignored) { toast("无法打开通知权限设置"); }
                    }
                });
        settings.addView(appPermissions, cardLp());

        LinearLayout appInfo = card();
        appInfo.setPadding(dp(16), dp(4), dp(16), dp(4));
        addSpecRow(appInfo, "应用版本", appVersionName());
        addSpecRow(appInfo, "系统版本", "Android " + android.os.Build.VERSION.RELEASE);
        settings.addView(appInfo, cardLp());

        LinearLayout diagnostics = new LinearLayout(this);
        diagnostics.setOrientation(LinearLayout.VERTICAL);
        addMenuRow(diagnostics, "▧", "复制运行日志", "复制运行记录用于问题诊断", "›", true, false,
                v -> copyLog());
        addMenuRow(diagnostics, "ⓘ", "关于本应用", "查看作者信息与项目链接", "›", false, true,
                v -> showAboutDialog());
        settings.addView(diagnostics, cardLp());

        ScrollView[] pages = {
                createPage(home), createPage(rootPage),
                createPage(modulePage), createPage(settings)
        };
        mPages = pages;
        String[] navNames = {"主页", "终端", "无线调试", "关于应用"};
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
            TextView icon = uiText(navGlyphs[i], 22 * mIconScale, TXT_DIM, false);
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

    private void animatePageIn(View page) {
        if (page == null) return;
        page.animate().cancel();
        page.setVisibility(View.VISIBLE);
        if (mMotionLevel >= 2) {
            page.setAlpha(1f);
            page.setScaleX(1f);
            page.setScaleY(1f);
            page.setTranslationY(0f);
            return;
        }
        boolean reduced = mMotionLevel == 1;
        page.setAlpha(reduced ? 0.88f : 0f);
        page.setScaleX(1f);
        page.setScaleY(1f);
        page.setTranslationY(reduced ? dp(4) : dp(18));
        page.animate().alpha(1f).translationY(0f)
                .setDuration(reduced ? 110 : 280)
                .setInterpolator(new android.view.animation.DecelerateInterpolator(reduced ? 1f : 1.7f))
                .start();
    }

    private void animatePageOut(final View page, final int pageIndex) {
        if (page == null) return;
        page.animate().cancel();
        if (mMotionLevel >= 2) {
            if (mSelectedPage != pageIndex) page.setVisibility(View.GONE);
            page.setAlpha(1f);
            page.setScaleX(1f);
            page.setScaleY(1f);
            page.setTranslationY(0f);
            return;
        }
        boolean reduced = mMotionLevel == 1;
        page.animate().alpha(0f).translationY(reduced ? 0f : -dp(5))
                .setDuration(reduced ? 80 : 120)
                .setInterpolator(new android.view.animation.AccelerateInterpolator())
                .withEndAction(() -> {
                    if (mSelectedPage != pageIndex) {
                        page.setVisibility(View.GONE);
                        page.setAlpha(1f);
                        page.setScaleX(1f);
                        page.setScaleY(1f);
                        page.setTranslationY(0f);
                    }
                }).start();
    }

    private void selectPage(int index) {
        if (mPages == null || index < 0 || index >= mPages.length) return;
        boolean alreadyVisible = mPages[index].getVisibility() == View.VISIBLE;
        mSelectedPage = index;
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putInt("active_page", index).apply();
        if (mThemePage != null) {
            mThemePage.animate().cancel();
            mThemePage.setVisibility(View.GONE);
            mThemePage.setAlpha(1f);
            mThemePage.setScaleX(1f);
            mThemePage.setScaleY(1f);
            mThemePage.setTranslationY(0f);
        }
        if (mNavigation != null) mNavigation.setVisibility(View.VISIBLE);
        for (int i = 0; i < mPages.length; i++) {
            if (i != index) {
                if (mPages[i].getVisibility() == View.VISIBLE) {
                    animatePageOut(mPages[i], i);
                } else {
                    mPages[i].animate().cancel();
                    mPages[i].setAlpha(1f);
                    mPages[i].setScaleX(1f);
                    mPages[i].setScaleY(1f);
                    mPages[i].setTranslationY(0f);
                }
            }
            mNavItems[i].animate().cancel();
            mNavItems[i].setBackground(round(i == index ? ACCENT : 0x0022262F, 28));
            if (mMotionLevel == 0) {
                mNavItems[i].animate().scaleX(i == index ? 1.04f : 1f)
                        .scaleY(i == index ? 1.04f : 1f)
                        .translationY(i == index ? -dp(2) : 0f)
                        .setDuration(210)
                        .setInterpolator(new android.view.animation.OvershootInterpolator(1.15f))
                        .start();
            } else {
                mNavItems[i].setScaleX(1f);
                mNavItems[i].setScaleY(1f);
                mNavItems[i].setTranslationY(0f);
            }
            mNavIcons[i].setTextColor(i == index ? 0xFF273B5B : TXT_DIM);
            mNavLabels[i].setVisibility(mShowAllNavLabels || i == index ? View.VISIBLE : View.GONE);
            mNavLabels[i].setTextColor(i == index ? 0xFF273B5B : TXT_DIM);
            mNavItems[i].setSelected(i == index);
            mNavItems[i].setContentDescription(mNavLabels[i].getText());
        }
        // A page can remain VISIBLE after its outgoing animation has faded it to alpha 0.
        // Re-enter it when selection returns during or after that transition.
        if (!alreadyVisible || mPages[index].getAlpha() < 0.99f
                || Math.abs(mPages[index].getTranslationY()) > 1f) {
            animatePageIn(mPages[index]);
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
        openLanguagePage();
    }

    private void openLanguagePage() {
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putBoolean("theme_open", true).apply();
        if (mPages != null) for (int i = 0; i < mPages.length; i++) {
            if (mPages[i].getVisibility() == View.VISIBLE) animatePageOut(mPages[i], i);
        }
        if (mNavigation != null) mNavigation.setVisibility(View.GONE);
        if (mThemePage != null) {
            android.view.ViewParent parent = mThemePage.getParent();
            if (parent instanceof android.view.ViewGroup) {
                ((android.view.ViewGroup) parent).removeView(mThemePage);
            }
        }
        mThemePage = createLanguagePage();
        attachNestedPage(mThemePage);
        animatePageIn(mThemePage);
    }

    private View createLanguagePage() {
        FrameLayout page = new FrameLayout(this);
        page.setBackgroundColor(BG);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(false);
        scroll.setVerticalScrollBarEnabled(false);
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(mPageInset), dp(12), dp(mPageInset), dp(28));

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = uiText("‹", 34 * mIconScale, TXT, false);
        back.setGravity(Gravity.CENTER);
        back.setBackground(round(CARD, 24));
        top.addView(back, new LinearLayout.LayoutParams(dp(48), dp(48)));
        back.setOnClickListener(v -> closeThemePage());
        TextView title = uiText("语言设置", 26, TXT, false);
        LinearLayout.LayoutParams titleLp = new LinearLayout.LayoutParams(0, -2, 1f);
        titleLp.leftMargin = dp(14);
        top.addView(title, titleLp);
        content.addView(top);

        TextView subtitle = uiText("选择应用界面使用的语言", 13, TXT_DIM, false);
        subtitle.setPadding(dp(4), dp(14), dp(4), dp(12));
        content.addView(subtitle);

        LinearLayout options = new LinearLayout(this);
        options.setOrientation(LinearLayout.VERTICAL);
        options.setPadding(dp(14), dp(8), dp(14), dp(8));
        options.setBackground(round(CARD, 24));

        boolean english = isEnglish();
        String[] names = {"简体中文", "English"};
        String[] descriptions = {"使用简体中文显示应用界面", "Display the app interface in English"};
        for (int i = 0; i < names.length; i++) {
            final int selected = i;
            boolean active = (i == 1) == english;
            LinearLayout option = new LinearLayout(this);
            option.setGravity(Gravity.CENTER_VERTICAL);
            option.setPadding(dp(12), dp(12), dp(12), dp(12));
            option.setBackground(round(active ? CARD2 : CARD, 16));
            LinearLayout textGroup = new LinearLayout(this);
            textGroup.setOrientation(LinearLayout.VERTICAL);
            textGroup.addView(uiText(names[i], 16, TXT, true));
            TextView description = uiText(descriptions[i], 12, TXT_DIM, false);
            description.setPadding(0, dp(4), 0, 0);
            textGroup.addView(description);
            option.addView(textGroup, new LinearLayout.LayoutParams(0, -2, 1f));
            TextView mark = uiText(active ? "✓" : "○", 22, active ? ACCENT : TXT_DIM, true);
            mark.setGravity(Gravity.CENTER);
            option.addView(mark, new LinearLayout.LayoutParams(dp(36), dp(36)));
            LinearLayout.LayoutParams optionLp = new LinearLayout.LayoutParams(-1, -2);
            optionLp.topMargin = dp(5);
            optionLp.bottomMargin = dp(5);
            options.addView(option, optionLp);
            option.setOnClickListener(v -> {
                getSharedPreferences("ui_preferences", MODE_PRIVATE).edit()
                        .putBoolean("english", selected == 1)
                        .putBoolean("theme_open", false).apply();
                recreate();
            });
        }
        content.addView(options);
        scroll.addView(content, new ScrollView.LayoutParams(-1, -2));
        page.addView(scroll, new FrameLayout.LayoutParams(-1, -1));
        return page;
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
            case "适配的型号": return "Compatible models";
            case "终端": return "Terminal";
            case "无线调试": return "Wireless debugging";
            case "系统版本": return "Android version";
            case "系统指纹": return "Build fingerprint";
            case "可在 Shell 中查询": return "Check in Shell";
            case "系统默认": return "System default";
            case "超级用户": return "Terminal";
            case "等待 Shizuku 授权": return "Waiting for Shizuku";
            case "开始提权": return "Start";
            case "Shell 终端": return "Shell terminal";
            case "输入命令并选择执行权限。Root 模式默认关闭。": return "Enter a command and choose permissions. Root mode is off by default.";
            case "使用 Root 权限": return "Run with Root";
            case "执行命令": return "Run command";
            case "模块与工具": return "Wireless debugging";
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
            case "上游项目": return "Upstream project";
            case "使用已填写信息进行配对": return "Pair using entered details";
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
            case "动态效果": return "Motion effects";
            case "完整": return "Full";
            case "简化": return "Reduced";
            case "动态效果会在页面切换时显示。": return "Motion effects are shown during page transitions.";
            case "简化会缩短页面过渡并移除缩放和弹跳；关闭会立即切换页面。": return "Reduced shortens transitions and removes scaling and bounce; off switches pages immediately.";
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
            case "文字与图标": return "Text & icons";
            case "交互反馈": return "Interaction feedback";
            case "图标大小": return "Icon size";
            case "调整导航、页面和菜单图标的大小。": return "Adjust navigation, page and menu icon sizes.";
            case "自定义强调色会覆盖预设主题色；选择预设色可恢复。": return "A custom accent overrides the preset. Select a preset to restore it.";
            case "调整自定义强调色": return "Customize accent color";
            case "色相": return "Hue";
            case "饱和度": return "Saturation";
            case "亮度": return "Brightness";
            case "自定义强调色": return "Custom accent";
            case "应用": return "Apply";
            case "恢复预设": return "Restore preset";
            case "较小": return "Small";
            case "较大": return "Large";
            case "更小": return "Smaller";
            case "更大": return "Larger";
            case "最大": return "Largest";
            case "极紧凑": return "Extra compact";
            case "极宽松": return "Extra spacious";
            case "特大": return "Extra large";
            case "超大": return "Maximum";
            case "文字行距": return "Line spacing";
            case "独立控制说明文字和列表摘要的行间距；提供五档比例。" : return "Adjust paragraph and list-summary spacing independently.";
            case "页面左右边距": return "Page side margins";
            case "窄边距": return "Narrow";
            case "宽边距": return "Wide";
            case "调整首页、终端、无线调试、关于及主题设置页面的内容左右留白。": return "Adjust horizontal content margins on all main pages.";
            case "从较小到超大调整全局文字比例，包含标题、说明、按钮及终端日志。": return "Scale titles, descriptions, buttons and terminal logs from small to maximum.";
            case "通知权限设置": return "Notification settings";
            case "请允许本应用发送通知；配对码需要在本应用弹出的通知中手动输入。": return "Allow notifications, then enter the six-digit pairing code in this app's notification.";
            case "在本应用内开始配对。启用无线调试后，点按“无线调试”中的“使用配对码配对设备”。本应用会显示可输入六位配对码的通知；请在通知中手动输入系统显示的配对码。": return "Start pairing here. Enable Wireless debugging, choose “Pair device with pairing code”, then enter the six-digit code in this app's notification.";
            case "当前：简体中文 · 点击切换界面语言": return "Current: Simplified Chinese · Tap to change language";
            case "Shizuku 已运行并获授权": return "Shizuku running · Authorized";
            case "Shizuku 运行中 · 尚未授权": return "Shizuku running · Not authorized";
            case "Shizuku 未运行": return "Shizuku not running";
            case "Shizuku 服务运行且应用授权已获得": return "Shizuku is running and this app is authorized";
            case "Shizuku 服务已运行，但应用尚未获得授权": return "Shizuku is running, but this app is not authorized";
            case "Shizuku 未运行；无线调试 ADB Shell 已连接（uid=shell，尚非 Root）": return "Shizuku is stopped; wireless ADB Shell is connected (uid=shell, not Root)";
            case "Shizuku 未运行；无线调试配对不等于 Shell 已连接": return "Shizuku is stopped; pairing does not mean a Shell connection is ready";
            case "🟢 已授权": return "🟢 Authorized";
            case "🟠 运行中·未授权": return "🟠 Running · Not authorized";
            case "🔴 未运行": return "🔴 Not running";
            case "🟢 ADB Shell 可用": return "🟢 ADB Shell ready";
            case "🔴 尚无 Shell 通道": return "🔴 No Shell connection";
            case "Root Shell 执行": return "Run commands as Root";
            case "开始配对": return "Start pairing";
            case "打开开发者选项": return "Open developer options";
            case "Root Shell 已启用；执行命令将尝试使用 Root 权限。": return "Root Shell is enabled; commands will attempt Root execution.";
            case "默认关闭；仅在确有需要且设备已具备 Root 时启用。": return "Off by default. Enable only when needed and the device has Root access.";
            case "当前方案：": return "Current scheme: ";
            case "更改方案 ▴": return "Change scheme ▴";
            case " · 更改方案 ▾": return " · Change scheme ▾";
            case "无线调试 Shell（非 Root）": return "Wireless debugging Shell (not Root)";
            case " · 可用": return " · Ready";
            case " · 未授权": return " · Not authorized";
            case "无线调试 Shell · 可用（uid=shell，非 Root）": return "Wireless debugging Shell ready (uid=shell, not Root)";
            case "无线调试 Shell · 未建立": return "Wireless debugging Shell not connected";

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

    private void refreshPermissionStatus() {
        boolean shizukuRunning = false;
        boolean shizukuGranted = false;
        try { shizukuRunning = rikka.shizuku.Shizuku.pingBinder(); } catch (Throwable ignored) {}
        try { shizukuGranted = rikka.shizuku.Shizuku.checkSelfPermission() == android.content.pm.PackageManager.PERMISSION_GRANTED; } catch (Throwable ignored) {}
        boolean wirelessEnabled = mAdbShellReady;
        String shizukuStatus = shizukuGranted
                ? "Shizuku 已运行并获授权"
                : (shizukuRunning ? "Shizuku 运行中 · 尚未授权" : "Shizuku 未运行");
        int shizukuStatusColor = shizukuGranted ? 0xFF9BE6B0
                : (shizukuRunning ? 0xFFFFC36B : 0xFFFF9A9A);
        if (mChip != null) {
            mChip.setText(tr(shizukuStatus));
            mChip.setTextColor(shizukuStatusColor);
        }
        if (mStateLine != null) {
            mStateLine.setText(tr(shizukuStatus));
            mStateLine.setTextColor(shizukuGranted ? 0xFF245B3A
                    : (shizukuRunning ? 0xFF76551F : 0xFF8A3030));
        }
        String permissionHint = shizukuGranted
                ? "Shizuku 服务运行且应用授权已获得"
                : (shizukuRunning ? "Shizuku 服务已运行，但应用尚未获得授权"
                : (wirelessEnabled ? "Shizuku 未运行；无线调试 ADB Shell 已连接（uid=shell，尚非 Root）"
                : "Shizuku 未运行；无线调试配对不等于 Shell 已连接"));
        if (mHomePermissionHint != null) mHomePermissionHint.setText(tr(permissionHint));
        if (mShizukuStatusValue != null) {
            mShizukuStatusValue.setText(tr(shizukuGranted ? "🟢 已授权"
                    : (shizukuRunning ? "🟠 运行中·未授权" : "🔴 未运行")));
            mShizukuStatusValue.setTextColor(shizukuGranted ? 0xFF78D99A
                    : (shizukuRunning ? 0xFFFFC36B : 0xFFFF7777));
        }
        if (mWirelessStatusValue != null) {
            mWirelessStatusValue.setText(tr(wirelessEnabled ? "🟢 ADB Shell 可用" : "🔴 尚无 Shell 通道"));
            mWirelessStatusValue.setTextColor(wirelessEnabled ? 0xFF78D99A : 0xFFFF7777);
        }
        refreshExecutionSchemePicker();
    }

    private LinearLayout statTile(String value, String caption) {
        LinearLayout tile = new LinearLayout(this);
        tile.setOrientation(LinearLayout.VERTICAL);
        tile.setGravity(Gravity.CENTER_VERTICAL);
        tile.setPadding(dp(14), dp(10), dp(14), dp(10));
        tile.setBackground(round(CARD, 22));
        TextView valueText = uiText(value, 14, TXT, true);
        valueText.setMaxLines(2);
        valueText.setEllipsize(android.text.TextUtils.TruncateAt.END);
        if ("Shizuku 授权".equals(caption)) mShizukuStatusValue = valueText;
        if ("无线调试授权".equals(caption)) mWirelessStatusValue = valueText;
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
        TextView icon = uiText(glyph, 20 * mIconScale, ACCENT2, true);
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
            supporting.setLineSpacing(dp(Math.round(2 * mLineSpacingScale)), mLineSpacingScale);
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

    private GradientDrawable roundedCorners(int color, float top, float bottom) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(color);
        drawable.setCornerRadii(new float[]{dp(top), dp(top), dp(top), dp(top),
                dp(bottom), dp(bottom), dp(bottom), dp(bottom)});
        return drawable;
    }

    private String currentDeviceModel() {
        String[] keys = {"ro.vivo.market.name", "ro.product.marketname",
                "ro.product.odm.model", "ro.product.system.model", "ro.product.model"};
        for (String key : keys) {
            String value = readDeviceProperty(key);
            if (value != null && !value.trim().isEmpty()
                    && !"unknown".equalsIgnoreCase(value.trim())
                    && !value.trim().equalsIgnoreCase(android.os.Build.DEVICE)) {
                return value.trim();
            }
        }
        String model = android.os.Build.MODEL;
        if (model != null && !model.trim().isEmpty()) return model.trim();
        return android.os.Build.DEVICE == null ? "未知" : android.os.Build.DEVICE;
    }

    private String readDeviceProperty(String key) {
        java.lang.Process process = null;
        try {
            process = Runtime.getRuntime().exec(new String[]{"getprop", key});
            java.io.BufferedReader reader = new java.io.BufferedReader(
                    new java.io.InputStreamReader(process.getInputStream()));
            String value = reader.readLine();
            reader.close();
            process.destroy();
            return value;
        } catch (Throwable ignored) {
            if (process != null) process.destroy();
            return null;
        }
    }

    private String safeProperty(String key) {
        try {
            String value = System.getProperty(key);
            return value == null || value.isEmpty() ? "未知" : value;
        } catch (Throwable ignored) {
            return "未知";
        }
    }

    private void showAboutDialog() {
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(20), dp(8), dp(20), dp(8));
        addAboutLink(content, "原作者QQ：259471515 点击我即可跳转",
                "mqqapi://card/show_pslcard?src_type=internal&version=1&card_type=user&uin=259471515");
        addAboutLink(content, "本应用分支作者QQ：3645817306 点击我即可跳转",
                "mqqapi://card/show_pslcard?src_type=internal&version=1&card_type=user&uin=3645817306");
        addAboutLink(content, "本项目的 GitHub 仓库：点击我即可跳转",
                "https://github.com/aeginning/iQOO-z1x-root");
        addAboutLink(content, "UI 借鉴 GitHub 仓库：点击我即可跳转",
                "https://github.com/SukiSU-Nova/SukiSU-Nova");
        new android.app.AlertDialog.Builder(this)
                .setTitle("关于本应用")
                .setView(content)
                .setPositiveButton("关闭", null)
                .show();
    }

    private void addAboutLink(LinearLayout parent, String text, String uri) {
        TextView link = uiText(text, 14, ACCENT2, false);
        link.setPadding(0, dp(12), 0, dp(12));
        link.setOnClickListener(v -> openAboutUri(uri));
        parent.addView(link, new LinearLayout.LayoutParams(-1, -2));
        View divider = new View(this);
        divider.setBackgroundColor(CARD2);
        parent.addView(divider, new LinearLayout.LayoutParams(-1, dp(1)));
    }

    private void openAboutUri(String value) {
        try {
            startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW,
                    android.net.Uri.parse(value)));
        } catch (Throwable t) {
            toast(value.startsWith("mqqapi:") ? "未安装 QQ 或无法打开 QQ 个人资料" : "无法打开链接");
        }
    }

'''
helpers = r'''    private TextView executionSchemeOption(String title) {
        TextView option = uiText(title, 13, TXT_DIM, true);
        option.setPadding(dp(12), dp(12), dp(12), dp(12));
        option.setBackground(round(0x00292D38, 12));
        return option;
    }

    private void toggleExecutionSchemePicker() {
        if (mSchemePanel == null) return;
        if (mSchemePanel.getVisibility() == View.VISIBLE) hideExecutionSchemePicker();
        else {
            refreshExecutionSchemePicker();
            mSchemePanel.setVisibility(View.VISIBLE);
            mRootState.setText(tr("更改方案 ▴"));
        }
    }

    private void hideExecutionSchemePicker() {
        if (mSchemePanel != null) mSchemePanel.setVisibility(View.GONE);
        updateExecutionSchemeLabel();
    }

    private void updateExecutionSchemeLabel() {
        if (mRootState == null) return;
        String name = mExecutionScheme == 0 ? "Shizuku 授权" : "无线调试 Shell（非 Root）";
        mRootState.setText(tr("当前方案：") + tr(name) + tr(" · 更改方案 ▾"));
        if (mSchemeShizukuOption != null) mSchemeShizukuOption.setBackground(
                round(mExecutionScheme == 0 ? 0xFF454052 : 0x00292D38, 12));
        if (mSchemeAdbOption != null) mSchemeAdbOption.setBackground(
                round(mExecutionScheme == 1 ? 0xFF454052 : 0x00292D38, 12));
    }

    private void refreshExecutionSchemePicker() {
        boolean shizukuReady = false;
        try {
            shizukuReady = rikka.shizuku.Shizuku.pingBinder()
                    && rikka.shizuku.Shizuku.checkSelfPermission()
                    == android.content.pm.PackageManager.PERMISSION_GRANTED;
        } catch (Throwable ignored) {}
        if (mSchemeShizukuOption != null) {
            mSchemeShizukuOption.setEnabled(shizukuReady);
            mSchemeShizukuOption.setAlpha(shizukuReady ? 1f : 0.38f);
            mSchemeShizukuOption.setText(tr("Shizuku 授权") + (shizukuReady ? tr(" · 可用") : tr(" · 未授权")));
        }
        if (mSchemeAdbOption != null) {
            mSchemeAdbOption.setEnabled(mAdbShellReady);
            mSchemeAdbOption.setAlpha(mAdbShellReady ? 1f : 0.38f);
            mSchemeAdbOption.setText(tr(mAdbShellReady ? "无线调试 Shell · 可用（uid=shell，非 Root）" : "无线调试 Shell · 未建立"));
        }
        updateExecutionSchemeLabel();
    }

    private void selectExecutionScheme(int scheme) {
        boolean available = scheme == 0
                ? (rikka.shizuku.Shizuku.pingBinder()
                    && rikka.shizuku.Shizuku.checkSelfPermission()
                    == android.content.pm.PackageManager.PERMISSION_GRANTED)
                : mAdbShellReady;
        if (!available) return;
        mExecutionScheme = scheme;
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit()
                .putInt("execution_scheme", scheme).apply();
        hideExecutionSchemePicker();
        say("执行方案已切换为：" + (scheme == 0 ? "Shizuku 授权" : "无线调试 Shell（非 Root）"));
    }

    private boolean ensureLocalAdb() {
        try {
            if (mAdbBinary != null && mAdbBinary.exists() && mAdbBinary.canExecute()) return true;
            File binary = new File(getFilesDir(), "adb");
            if (!binary.exists()) {
                try (InputStream in = getAssets().open("adb");
                     OutputStream out = new FileOutputStream(binary)) {
                    byte[] buffer = new byte[65536];
                    int count;
                    while ((count = in.read(buffer)) > 0) out.write(buffer, 0, count);
                }
            }
            binary.setReadable(true, true);
            binary.setExecutable(true, true);
            mAdbBinary = binary;
            return binary.canExecute();
        } catch (Throwable t) {
            say("准备无线调试客户端失败：" + t);
            return false;
        }
    }

    private boolean isShellUid(String identity) {
        return identity != null && java.util.regex.Pattern
                .compile("(?m)(?:^|\\s)uid=2000(?:\\(|\\s|$)")
                .matcher(identity).find();
    }

    private String adbExec(String... args) {
        StringBuilder output = new StringBuilder();
        try {
            if (!ensureLocalAdb()) return "ADB 客户端不可执行";
            java.util.ArrayList<String> command = new java.util.ArrayList<>();
            command.add(mAdbBinary.getAbsolutePath());
            java.util.Collections.addAll(command, args);
            ProcessBuilder builder = new ProcessBuilder(command).redirectErrorStream(true);
            configureAdbEnvironment(builder);
            Process process = builder.start();
            try (java.io.BufferedReader reader = new java.io.BufferedReader(
                    new java.io.InputStreamReader(process.getInputStream(), "UTF-8"))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    output.append(line).append('\n');
                    say(line);
                }
            }
            int code = process.waitFor();
            output.append("__ADB_EXIT_CODE__:").append(code).append('\n');
            if (code != 0) say("ADB 退出码：" + code);
        } catch (Throwable t) {
            output.append("ADB 执行失败：").append(t);
            say(output.toString());
        }
        return output.toString();
    }

    private interface ThemeSelectionListener { void onSelect(int index); }

    private void loadAppearancePrefs() {
        android.content.SharedPreferences p = getSharedPreferences("ui_preferences", MODE_PRIVATE);
        int savedExecutionScheme = p.getInt("execution_scheme", 0);
        mExecutionScheme = savedExecutionScheme == 1 ? 1 : 0;
        mThemeMode = p.getInt("theme_mode", 0);
        mThemeColor = p.getInt("theme_color", 0);
        mPaletteStyle = p.getInt("palette_style", 0);
        mBackgroundStyle = p.getInt("background_style", 0);
        int savedTextSize = p.getInt("text_size", 1);
        if (!p.getBoolean("text_size_v2", false)) {
            savedTextSize = Math.max(0, Math.min(4, savedTextSize)) + 1;
            p.edit().putInt("text_size", savedTextSize).putBoolean("text_size_v2", true).apply();
        }
        mTextSizeChoice = Math.max(0, Math.min(6, savedTextSize));
        mIconSizeChoice = p.getInt("icon_size", 1);
        mCustomAccentColor = p.getInt("custom_accent_color", 0);
        mCardShapeChoice = p.getInt("card_shape", 1);
        mCardSpacingChoice = p.getInt("card_spacing", 1);
        int savedLineSpacing = p.getInt("line_spacing", 1);
        if (!p.getBoolean("line_spacing_v2", false)) {
            savedLineSpacing = Math.max(0, Math.min(2, savedLineSpacing)) + 1;
            p.edit().putInt("line_spacing", savedLineSpacing).putBoolean("line_spacing_v2", true).apply();
        }
        mLineSpacingChoice = Math.max(0, Math.min(4, savedLineSpacing));
        mPageInsetChoice = p.getInt("page_inset", 1);
        mFloatingNavigation = p.getBoolean("floating_navigation", true);
        mShowAllNavLabels = p.getBoolean("show_all_nav_labels", false);
        mCompactTopBar = p.getBoolean("compact_top_bar", false);
        mHaptics = p.getBoolean("haptics", true);
        mMotionLevel = Math.max(0, Math.min(2, p.getInt("motion_level", 1)));
        mHighContrast = p.getBoolean("high_contrast", false);
        mThemeCategory = p.getInt("theme_category", 0);
        mTextSizeChoice = Math.max(0, Math.min(6, mTextSizeChoice));
        mLineSpacingChoice = Math.max(0, Math.min(4, mLineSpacingChoice));
        mTextScale = 0.80f + mTextSizeChoice * 0.10f;
        mLineSpacingScale = new float[]{0.80f, 0.90f, 1.0f, 1.15f, 1.30f}[mLineSpacingChoice];
        mPageInset = mPageInsetChoice == 0 ? 12f : (mPageInsetChoice == 2 ? 22f : 16f);
        mIconScale = mIconSizeChoice == 0 ? 0.88f : (mIconSizeChoice == 2 ? 1.16f : 1.0f);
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

        if (mCustomAccentColor != 0) {
            ACCENT = mCustomAccentColor;
            float[] customHsv = new float[3];
            android.graphics.Color.colorToHSV(mCustomAccentColor, customHsv);
            customHsv[2] = dark ? 0.90f : 0.48f;
            ACCENT2 = android.graphics.Color.HSVToColor(customHsv);
        }
        applySystemBarColors(dark);
    }

    private void applySystemBarColors(boolean dark) {
        android.view.Window window = getWindow();
        if (window == null) return;
        window.setStatusBarColor(BG);
        window.setNavigationBarColor(BG);
        android.view.View decor = window.getDecorView();
        int flags = decor.getSystemUiVisibility();
        flags &= ~(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        if (!dark) flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
        decor.setSystemUiVisibility(flags);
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
        if (mPages != null) for (int i = 0; i < mPages.length; i++) {
            if (mPages[i].getVisibility() == View.VISIBLE) animatePageOut(mPages[i], i);
        }
        if (mNavigation != null) mNavigation.setVisibility(View.GONE);
        if (mThemePage != null) {
            android.view.ViewParent parent = mThemePage.getParent();
            if (parent instanceof android.view.ViewGroup) {
                ((android.view.ViewGroup) parent).removeView(mThemePage);
            }
        }
        mThemePage = createThemePage();
        attachNestedPage(mThemePage);
        animatePageIn(mThemePage);
    }

    private void attachNestedPage(View page) {
        android.view.View contentRoot = findViewById(android.R.id.content);
        if (contentRoot instanceof android.view.ViewGroup) {
            android.view.ViewGroup host = (android.view.ViewGroup) contentRoot;
            if (host.getChildCount() > 0 && host.getChildAt(0) instanceof android.view.ViewGroup) {
                android.view.ViewGroup root = (android.view.ViewGroup) host.getChildAt(0);
                root.addView(page, new android.widget.FrameLayout.LayoutParams(-1, -1));
            }
        }
    }

    private void closeThemePage() {
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putBoolean("theme_open", false).apply();
        if (mThemePage != null) {
            mThemePage.animate().cancel();
            mThemePage.setVisibility(View.GONE);
            mThemePage.setAlpha(1f);
            mThemePage.setScaleX(1f);
            mThemePage.setScaleY(1f);
            mThemePage.setTranslationY(0f);
        }
        selectPage(3);
    }

    private void saveThemeColor(int value) {
        getSharedPreferences("ui_preferences", MODE_PRIVATE).edit()
                .putInt("theme_color", value).remove("custom_accent_color").apply();
        recreate();
    }

    private void showCustomAccentPicker() {
        float[] hsv = new float[3];
        int baseColor = mCustomAccentColor != 0 ? mCustomAccentColor : themeSwatchColor(mThemeColor);
        android.graphics.Color.colorToHSV(baseColor, hsv);

        LinearLayout form = new LinearLayout(this);
        form.setOrientation(LinearLayout.VERTICAL);
        form.setPadding(dp(20), dp(8), dp(20), dp(4));
        TextView preview = uiText("#" + String.format(java.util.Locale.ROOT, "%06X", baseColor & 0xFFFFFF),
                14, 0xFF273B5B, true);
        preview.setGravity(Gravity.CENTER);
        preview.setBackground(round(baseColor, 18));
        LinearLayout.LayoutParams previewLp = new LinearLayout.LayoutParams(-1, dp(48));
        previewLp.bottomMargin = dp(10);
        form.addView(preview, previewLp);

        android.widget.SeekBar hue = new android.widget.SeekBar(this);
        hue.setMax(359);
        hue.setProgress(Math.max(0, Math.min(359, Math.round(hsv[0]))));
        android.widget.SeekBar saturation = new android.widget.SeekBar(this);
        saturation.setMax(100);
        saturation.setProgress(Math.max(0, Math.min(100,
                Math.round((hsv[1] - 0.20f) / 0.65f * 100f))));
        android.widget.SeekBar brightness = new android.widget.SeekBar(this);
        brightness.setMax(100);
        brightness.setProgress(Math.max(0, Math.min(100,
                Math.round((hsv[2] - 0.85f) / 0.15f * 100f))));

        form.addView(uiText("色相", 12, TXT_DIM, false));
        form.addView(hue, new LinearLayout.LayoutParams(-1, dp(38)));
        form.addView(uiText("饱和度", 12, TXT_DIM, false));
        form.addView(saturation, new LinearLayout.LayoutParams(-1, dp(38)));
        form.addView(uiText("亮度", 12, TXT_DIM, false));
        form.addView(brightness, new LinearLayout.LayoutParams(-1, dp(38)));

        final int[] selectedColor = {baseColor};
        Runnable refreshPreview = () -> {
            float saturationValue = 0.20f + saturation.getProgress() / 100f * 0.65f;
            float brightnessValue = 0.85f + brightness.getProgress() / 100f * 0.15f;
            selectedColor[0] = android.graphics.Color.HSVToColor(
                    new float[]{hue.getProgress(), saturationValue, brightnessValue});
            preview.setBackground(round(selectedColor[0], 18));
            preview.setText("#" + String.format(java.util.Locale.ROOT, "%06X",
                    selectedColor[0] & 0xFFFFFF));
        };
        android.widget.SeekBar.OnSeekBarChangeListener listener =
                new android.widget.SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(android.widget.SeekBar seekBar,
                    int progress, boolean fromUser) { refreshPreview.run(); }
            @Override public void onStartTrackingTouch(android.widget.SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(android.widget.SeekBar seekBar) {}
        };
        hue.setOnSeekBarChangeListener(listener);
        saturation.setOnSeekBarChangeListener(listener);
        brightness.setOnSeekBarChangeListener(listener);
        refreshPreview.run();

        new android.app.AlertDialog.Builder(this)
                .setTitle(tr("自定义强调色"))
                .setView(form)
                .setPositiveButton(tr("应用"), (dialog, which) -> {
                    getSharedPreferences("ui_preferences", MODE_PRIVATE).edit()
                            .putInt("custom_accent_color", selectedColor[0]).apply();
                    recreate();
                })
                .setNeutralButton(tr("恢复预设"), (dialog, which) -> {
                    getSharedPreferences("ui_preferences", MODE_PRIVATE).edit()
                            .remove("custom_accent_color").apply();
                    recreate();
                })
                .setNegativeButton(tr("取消"), null)
                .show();
    }

    private void saveThemeInt(String key, int value) {
        android.content.SharedPreferences.Editor editor =
                getSharedPreferences("ui_preferences", MODE_PRIVATE).edit().putInt(key, value);
        if ("text_size".equals(key)) editor.putBoolean("text_size_v2", true);
        if ("line_spacing".equals(key)) editor.putBoolean("line_spacing_v2", true);
        editor.apply();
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
        content.setPadding(dp(mPageInset), dp(12), dp(mPageInset), dp(28));

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = uiText("‹", 34 * mIconScale, TXT, false);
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
            dot.setBackground(round(i == mThemeColor ? ACCENT : themeSwatchColor(i), 20));
            LinearLayout.LayoutParams dotLp = new LinearLayout.LayoutParams(dp(18), dp(18));
            dotLp.rightMargin = dp(7);
            swatches.addView(dot, dotLp);
        }
        LinearLayout.LayoutParams swatchLp = new LinearLayout.LayoutParams(-1, dp(28));
        swatchLp.topMargin = dp(5);
        previewText.addView(swatches, swatchLp);
        TextView note = uiText("预览设置会应用到当前工具界面。", 11, TXT_DIM, false);
        note.setPadding(0, dp(5), 0, 0);
        note.setLineSpacing(dp(Math.round(2 * mLineSpacingScale)), mLineSpacingScale);
        previewText.addView(note);
        preview.addView(previewText, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout.LayoutParams previewLp = new LinearLayout.LayoutParams(-1, -2);
        previewLp.topMargin = dp(16);
        content.addView(preview, previewLp);

        String[] names = {"颜色", "背景", "文字与图标", "首页卡片", "顶部栏", "底栏导航", "交互反馈", "界面细节", "主题包"};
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
                TextView glyph = uiText(glyphs[index], 21 * mIconScale, index == mThemeCategory ? 0xFF273B5B : TXT, true);
                glyph.setGravity(Gravity.CENTER);
                TextView caption = uiText(names[index], 11, index == mThemeCategory ? 0xFF273B5B : TXT, false);
                caption.setGravity(Gravity.CENTER);
                tile.addView(glyph);
                tile.addView(caption);
                tile.setMinimumHeight(dp(76));
                LinearLayout.LayoutParams tileLp = new LinearLayout.LayoutParams(0, -2, 1f);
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
        String[] names = {"颜色", "背景", "文字与图标", "首页卡片", "顶部栏", "底栏导航", "交互反馈", "界面细节", "主题包"};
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
                        index -> saveThemeColor(index));
                addThemeChoiceGroup(panel, "色彩风格",
                        new String[]{"TonalSpot", "Neutral", "Vibrant", "Expressive"}, mPaletteStyle,
                        index -> saveThemeInt("palette_style", index));
                panel.addView(uiText("色彩标准 · SPEC_2025", 12, TXT_DIM, false));
                panel.addView(uiText("自定义强调色会覆盖预设主题色；选择预设色可恢复。", 12, TXT_DIM, false));
                Button customAccent = smallBtn("调整自定义强调色");
                LinearLayout.LayoutParams customAccentLp = new LinearLayout.LayoutParams(-1, dp(46));
                customAccentLp.topMargin = dp(10);
                customAccent.setOnClickListener(v -> showCustomAccentPicker());
                panel.addView(customAccent, customAccentLp);
                break;
            case 1:
                addThemeChoiceGroup(panel, "背景样式",
                        new String[]{"标准", "柔和", "高对比"}, mBackgroundStyle,
                        index -> saveThemeInt("background_style", index));
                panel.addView(uiText("背景选项只调整本工具的界面底色，不会修改系统壁纸。", 12, TXT_DIM, false));
                break;
            case 2:
                addThemeChoiceGroup(panel, "字体大小",
                        new String[]{"更小", "较小", "标准", "较大", "更大", "特大", "最大"}, mTextSizeChoice,
                        index -> saveThemeInt("text_size", index));
                panel.addView(uiText("从较小到超大调整全局文字比例，包含标题、说明、按钮及终端日志。", 12, TXT_DIM, false));
                addThemeChoiceGroup(panel, "文字行距",
                        new String[]{"极紧凑", "紧凑", "标准", "宽松", "极宽松"}, mLineSpacingChoice,
                        index -> saveThemeInt("line_spacing", index));
                panel.addView(uiText("独立控制说明文字和列表摘要的行间距。", 12, TXT_DIM, false));
                addThemeChoiceGroup(panel, "页面左右边距",
                        new String[]{"窄边距", "标准", "宽边距"}, mPageInsetChoice,
                        index -> saveThemeInt("page_inset", index));
                panel.addView(uiText("调整首页、无线调试和关于页面的内容左右留白。", 12, TXT_DIM, false));
                addThemeChoiceGroup(panel, "图标大小",
                        new String[]{"紧凑", "标准", "宽松"}, mIconSizeChoice,
                        index -> saveThemeInt("icon_size", index));
                panel.addView(uiText("调整导航、页面和菜单图标的大小。", 12, TXT_DIM, false));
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
                addThemeChoiceGroup(panel, "动态效果",
                        new String[]{"完整", "简化", "关闭"}, mMotionLevel,
                        index -> saveThemeInt("motion_level", index));
                panel.addView(uiText("简化会缩短页面过渡并移除缩放和弹跳；关闭会立即切换页面。", 12, TXT_DIM, false));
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
                            .remove("compact_top_bar").remove("haptics").remove("high_contrast").remove("motion_level")
                            .remove("icon_size").remove("custom_accent_color")
                            .remove("line_spacing").remove("page_inset")
                            .remove("text_size_v2").remove("line_spacing_v2")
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
                upstream.setOnClickListener(v -> showAboutDialog());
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
            option.setSelected(i == selected);
            option.setContentDescription(tr(options[i]));
            option.setGravity(Gravity.CENTER);
            option.setPadding(dp(4), dp(9), dp(4), dp(9));
            option.setMinHeight(dp(48));
            option.setMaxLines(2);
            option.setBackground(round(i == selected ? ACCENT : CARD2, 15));
            LinearLayout.LayoutParams optionLp = options.length > 4
                    ? new LinearLayout.LayoutParams(dp(68), -2)
                    : new LinearLayout.LayoutParams(0, -2, 1f);
            optionLp.setMargins(dp(2), 0, dp(2), 0);
            row.addView(option, optionLp);
            option.setOnClickListener(v -> listener.onSelect(index));
        }
        LinearLayout.LayoutParams rowLp = new LinearLayout.LayoutParams(-1, -2);
        rowLp.bottomMargin = dp(7);
        if (options.length > 4) {
            android.widget.HorizontalScrollView horizontal = new android.widget.HorizontalScrollView(this);
            horizontal.setHorizontalScrollBarEnabled(false);
            horizontal.setFillViewport(false);
            horizontal.addView(row, new android.widget.HorizontalScrollView.LayoutParams(-2, -2));
            parent.addView(horizontal, rowLp);
        } else {
            parent.addView(row, rowLp);
        }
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

if s.count("private View buildUi()") != 1 or s.count("private LinearLayout card()") != 1:
    raise SystemExit("UI method boundary check failed")
if s.count("private void selectPage(int index)") != 1:
    raise SystemExit("Navigation method was not inserted")
# Validate only the terminal-page portion of buildUi. The replacement
# string also contains the language table and Settings page, where the phrase
# and Root switch are intentionally retained.
terminal_start = new_method.index("        LinearLayout rootPage = new LinearLayout(this);")
terminal_end = new_method.index("        LinearLayout modulePage = new LinearLayout(this);", terminal_start)
terminal_ui = new_method[terminal_start:terminal_end]
if "使用 Root 权限" not in terminal_ui or "mRootSw = new android.widget.CheckBox(this);" not in terminal_ui:
    raise SystemExit("Terminal Root execution switch is missing")
if "addRootSwitchRow(" in s:
    raise SystemExit("Legacy About-page Root switch must remain removed")
if s.count("{") != s.count("}"):
    raise SystemExit("Java brace balance check failed")
# Route the selected command path through the active authorization method.
shout_old = """    private String shOut(String cmd) {
        StringBuilder sb = new StringBuilder();"""
shout_new = """    private String shOut(String cmd) {
        if (mExecutionScheme == 1) {
            if (!mAdbShellReady) return "ADB Shell 尚未连接";
            return adbExec("-s", mAdbEndpoint, "shell", "sh", "-c", cmd);
        }
        StringBuilder sb = new StringBuilder();"""
if s.count(shout_old) != 1:
    raise SystemExit("Could not locate shOut for execution-scheme routing")
s = s.replace(shout_old, shout_new, 1)

run_gate_old = """            if (!Shizuku.pingBinder()) { say("Shizuku 未运行：请先用无线调试启动 Shizuku"); setState("Shizuku 未运行", WARN); return; }
            if (Shizuku.checkSelfPermission() != PackageManager.PERMISSION_GRANTED) {
                say("请求 Shizuku 授权…");
                Shizuku.requestPermission(REQ);
                setState("等待授权", WARN);
                return;
            }
            say("Shizuku 权限正常");"""
run_gate_new = """            if (mExecutionScheme == 0) {
                if (!Shizuku.pingBinder()) { say("Shizuku 未运行，请先启动 Shizuku"); setState("Shizuku 未运行", WARN); return; }
                if (Shizuku.checkSelfPermission() != PackageManager.PERMISSION_GRANTED) {
                    say("请求 Shizuku 授权…");
                    Shizuku.requestPermission(REQ);
                    setState("等待授权", WARN);
                    return;
                }
                say("Shizuku 权限正常");
            } else {
                if (!mAdbShellReady || mAdbEndpoint == null || mAdbEndpoint.isEmpty()) {
                    say("无线调试 Shell 未连接，请先完成配对和连接验证");
                    setState("ADB 未连接", WARN);
                    return;
                }
                String identity = adbExec("-s", mAdbEndpoint, "shell", "id");
                if (!adbCommandSucceeded(identity) || !isShellUid(identity)) {
                    mAdbShellReady = false;
                    mAdbEndpoint = "";
                    mUI.post(this::refreshExecutionSchemePicker);
                    say("无线调试 Shell 复核失败，通道可能已断开。请重新配对连接。返回：" + identity);
                    setState("ADB 已断开", WARN);
                    return;
                }
                say("无线调试 Shell 通道复核通过（uid=shell，并非 root）");
            }"""
if s.count(run_gate_old) != 1:
    raise SystemExit("Could not locate runFlow Shizuku gate")
s = s.replace(run_gate_old, run_gate_new, 1)


# The terminal is deliberately non-root: only the selected Shizuku or wireless ADB
# channel may execute commands. Remove the legacy Root Shell preference row.
if s.count("        addRootSwitchRow(appPermissions);") != 1:
    raise SystemExit("Could not locate About/permissions Shell Root preference row")
s = s.replace("        addRootSwitchRow(appPermissions);\n", "", 1)

root_switch_match = re.search(
    r"(?ms)^    private void addRootSwitchRow\(LinearLayout group\) \{.*?^    \}\s*",
    s
)
if root_switch_match is None:
    raise SystemExit("Could not locate obsolete Shell Root preference method")
s = s[:root_switch_match.start()] + s[root_switch_match.end():]

terminal_hint_old = 'TextView terminalHint = uiText("输入命令并选择执行权限。Root 模式默认关闭。", 12, TXT_DIM, false);'
terminal_hint_new = 'TextView terminalHint = uiText("仅通过当前选定的无线调试 Shell 或 Shizuku 执行命令；不会向 Root 管理器申请 Root 权限。", 12, TXT_DIM, false);'
if s.count(terminal_hint_old) != 1:
    raise SystemExit("Could not locate terminal permission hint")
s = s.replace(terminal_hint_old, terminal_hint_new, 1)

# Replace the legacy terminal dispatcher so it cannot branch into su/root execution.
run_match = re.search(r"(?m)^    private void runCmd\(\) \{", s)
if run_match is None:
    raise SystemExit("Could not locate terminal runCmd method")
next_match = re.search(
    r"(?m)^    (?:private|public|protected)\s+[^;\n]+\([^;\n]*\)\s*\{",
    s[run_match.end():]
)
if next_match is None:
    raise SystemExit("Could not locate method following runCmd")
run_end = run_match.end() + next_match.start()
run_cmd_new = """    private void runCmd() {
        final String command = mCmd == null ? "" : mCmd.getText().toString().trim();
        if (command.isEmpty()) {
            say("请输入终端命令");
            return;
        }

        final int selectedScheme = mExecutionScheme;
        final String selectedEndpoint = mAdbEndpoint;
        if (selectedScheme == 0) {
            if (!Shizuku.pingBinder()) {
                say("Shizuku 未运行，请先启动 Shizuku");
                setState("Shizuku 未运行", WARN);
                return;
            }
            if (Shizuku.checkSelfPermission() != PackageManager.PERMISSION_GRANTED) {
                say("请求 Shizuku 应用授权…");
                Shizuku.requestPermission(REQ);
                setState("等待 Shizuku 授权", WARN);
                return;
            }
        } else {
            if (!mAdbShellReady || selectedEndpoint == null || selectedEndpoint.isEmpty()) {
                say("无线调试 Shell 未连接，请先完成配对和连接验证");
                setState("ADB 未连接", WARN);
                return;
            }
            String identity = adbExec("-s", selectedEndpoint, "shell", "id");
            if (!adbCommandSucceeded(identity) || !isShellUid(identity)) {
                mAdbShellReady = false;
                mAdbEndpoint = "";
                mUI.post(this::refreshExecutionSchemePicker);
                say("无线调试 Shell 身份复核失败，拒绝执行命令。返回：" + identity);
                setState("ADB 已断开", WARN);
                return;
            }
        }

        say("$ " + command);
        setState("正在执行终端命令", WARN);
        if (mRunBtn != null) mRunBtn.setEnabled(false);
        new Thread(() -> {
            String output;
            try {
                if (selectedScheme == 1) {
                    output = adbExec("-s", selectedEndpoint, "shell", "sh", "-c", command);
                } else {
                    output = shOut(command);
                }
            } catch (Throwable t) {
                output = "终端命令执行失败：" + t;
            }
            final String result = output == null ? "" : output.trim();
            mUI.post(() -> {
                if (!result.isEmpty()) say(result);
                if (mRunBtn != null) mRunBtn.setEnabled(true);
                setState("终端命令执行结束", WARN);
            });
        }, "terminal-command").start();
    }

"""
s = s[:run_match.start()] + run_cmd_new + s[run_end:]

# Remove obsolete translation strings so the old Root toggle is no longer exposed.
s = re.sub(r'(?m)^\s*case "Shell Root 权限":.*\n', "", s)
s = re.sub(r'(?m)^\s*case "默认关闭；需要时在终端页手动启用":.*\n', "", s)
s = re.sub(r'(?m)^\s*case "已启用 Root Shell 执行":.*\n', "", s)
s = s.replace(
    'case "输入命令并选择执行权限。Root 模式默认关闭。": return "Enter a command and choose permissions. Root mode is off by default.";\\n',
    ""
)

if "addRootSwitchRow(appPermissions)" in s or "Shell Root 权限" in s:
    raise SystemExit("Obsolete Shell Root preference text remains")
if "private void runCmd()" not in s or "rootcmd.sh" in s[s.index("private void runCmd()"):s.index("private void runCmd()")+2200]:
    raise SystemExit("Terminal command path still contains legacy root execution")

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

# Restyle the framework ActionBar and status bar with a dedicated app theme.
import xml.etree.ElementTree as ET
# Keep the Android namespace prefix stable: the pairing patch appends android:* attributes.
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
manifest_path = Path("app/AndroidManifest.xml")
if not manifest_path.is_file():
    raise SystemExit("AndroidManifest.xml not found for ActionBar styling")
manifest_tree = ET.parse(str(manifest_path))
manifest_root = manifest_tree.getroot()
android_ns = "{http://schemas.android.com/apk/res/android}"
app_node = manifest_root.find("application")
if app_node is None:
    raise SystemExit("AndroidManifest.xml has no application element")
# Preserve the existing theme as the parent when possible. The source project
# may rely on the platform default and omit an explicit theme altogether.
parent_theme = app_node.attrib.get(android_ns + "theme", "@android:style/Theme.Material.Light")
if parent_theme.startswith("@style/"):
    parent_name = parent_theme.split("/", 1)[1]
    parent_ref = "@style/" + parent_name
else:
    parent_ref = parent_theme
app_node.set(android_ns + "theme", "@style/UnlockMaterialTheme")
manifest_tree.write(str(manifest_path), encoding="utf-8", xml_declaration=True)

values_dir = Path("app/res/values")
values_dir.mkdir(parents=True, exist_ok=True)
styles_path = values_dir / "styles.xml"
if styles_path.exists():
    styles_tree = ET.parse(str(styles_path))
    styles_root = styles_tree.getroot()
else:
    styles_root = ET.Element("resources")
    styles_tree = ET.ElementTree(styles_root)

def upsert_style(name, parent, items):
    node = next((x for x in styles_root.findall("style") if x.attrib.get("name") == name), None)
    if node is None:
        node = ET.SubElement(styles_root, "style", {"name": name, "parent": parent})
    else:
        node.set("parent", parent)
    for key, value in items:
        item = next((x for x in node.findall("item") if x.attrib.get("name") == key), None)
        if item is None:
            item = ET.SubElement(node, "item", {"name": key})
        item.text = value

upsert_style("UnlockMaterialTheme", parent_ref, [
    ("android:windowActionBar", "false"),
    ("android:windowNoTitle", "true"),
    ("android:actionBarStyle", "@style/UnlockMaterialActionBar"),
    ("android:windowLightStatusBar", "true"),
    ("android:statusBarColor", "#F1F2F8"),
])
upsert_style("UnlockMaterialActionBar", "@android:style/Widget.Material.Light.ActionBar", [
    ("android:background", "#F1F2F8"),
    ("android:titleTextStyle", "@style/UnlockMaterialActionBarTitle"),
    ("android:elevation", "0dp"),
    ("android:height", "64dp"),
])
upsert_style("UnlockMaterialActionBarTitle", "@android:style/TextAppearance.Material.Widget.ActionBar.Title", [
    ("android:textColor", "#20232B"),
    ("android:textSize", "20sp"),
    ("android:fontFamily", "sans"),
])
styles_tree.write(str(styles_path), encoding="utf-8", xml_declaration=True)
print("Light Material ActionBar and high-contrast status bar styling applied.")
