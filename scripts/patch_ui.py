#!/usr/bin/env python3
"""Apply the compact Material You UI refinements to the extracted Android source."""
from pathlib import Path

path = Path("app/src/com/unlock/tool/MainActivity.java")
if not path.is_file():
    raise SystemExit(f"MainActivity not found: {path}")
s = path.read_text(encoding="utf-8")

replacements = [
(
'root.setPadding(dp(20), dp(24), dp(20), dp(24));',
'root.setPadding(dp(20), dp(18), dp(20), dp(20));'
),
(
'''        TextView w2 = new TextView(this);
        w2.setText("本项目加载的是 4.19 专用 kernelsu-thyme.ko，只有 SukiSU Nova 能识别并接管；KernelSU 官方版、Magisk、APatch 均不可用。");
        w2.setTextSize(13);
        w2.setTextColor(TXT_DIM);
        w2.setPadding(0, dp(6), 0, 0);
        w2.setLineSpacing(dp(2), 1f);
        warn.addView(w);
        warn.addView(w2);''',
'''        TextView wToggle = new TextView(this);
        wToggle.setText("查看兼容性说明  ▾");
        wToggle.setTextSize(12);
        wToggle.setTextColor(WARN);
        wToggle.setPadding(0, dp(8), 0, 0);
        TextView w2 = new TextView(this);
        w2.setText("本项目加载的是 4.19 专用 kernelsu-thyme.ko，只有 SukiSU Nova 能识别并接管；KernelSU 官方版、Magisk、APatch 均不可用。");
        w2.setTextSize(13);
        w2.setTextColor(TXT_DIM);
        w2.setPadding(0, dp(6), 0, 0);
        w2.setLineSpacing(dp(2), 1f);
        w2.setVisibility(View.GONE);
        wToggle.setOnClickListener(v -> {
            boolean show = w2.getVisibility() != View.VISIBLE;
            w2.setVisibility(show ? View.VISIBLE : View.GONE);
            wToggle.setText(show ? "收起兼容性说明  ▴" : "查看兼容性说明  ▾");
        });
        warn.addView(w);
        warn.addView(wToggle);
        warn.addView(w2);'''
),
(
'''        TextView lh = label("日志");
        logCard.addView(lh);
        ScrollView sv = new ScrollView(this);''',
'''        LinearLayout logHead = new LinearLayout(this);
        logHead.setOrientation(LinearLayout.HORIZONTAL);
        logHead.setGravity(Gravity.CENTER_VERTICAL);
        TextView lh = label("运行日志");
        logHead.addView(lh, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        TextView logToggle = new TextView(this);
        logToggle.setText("展开  ▾");
        logToggle.setTextSize(12);
        logToggle.setTextColor(ACCENT);
        logHead.addView(logToggle);
        logCard.addView(logHead);
        ScrollView sv = new ScrollView(this);'''
),
(
'''                ViewGroup.LayoutParams.MATCH_PARENT, dp(190));
        slp.topMargin = dp(8);
        logCard.addView(sv, slp);''',
'''                ViewGroup.LayoutParams.MATCH_PARENT, dp(112));
        slp.topMargin = dp(8);
        sv.setVisibility(View.GONE);
        logToggle.setOnClickListener(v -> {
            boolean show = sv.getVisibility() != View.VISIBLE;
            sv.setVisibility(show ? View.VISIBLE : View.GONE);
            slp.height = dp(show ? 150 : 112);
            sv.setLayoutParams(slp);
            logToggle.setText(show ? "收起  ▴" : "展开  ▾");
        });
        logCard.addView(sv, slp);'''
),
(
'''        prow.setOrientation(LinearLayout.HORIZONTAL);
        prow.addView(mPairPort, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        prow.addView(mPairCode, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        pair.addView(prow);''',
'''        prow.setOrientation(LinearLayout.VERTICAL);
        prow.addView(mPairPort, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(48)));
        LinearLayout.LayoutParams codeLp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(48));
        codeLp.topMargin = dp(8);
        prow.addView(mPairCode, codeLp);
        pair.addView(prow);'''
),
(
'''        mPairPort.setHint("配对端口");
        mPairPort.setTextSize(13);''',
'''        mPairPort.setHint("配对端口");
        mPairPort.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        mPairPort.setTextSize(13);'''
),
(
'''        mPairCode.setHint("6 位配对码");
        mPairCode.setTextSize(13);''',
'''        mPairCode.setHint("6 位配对码");
        mPairCode.setInputType(android.text.InputType.TYPE_CLASS_NUMBER | android.text.InputType.TYPE_NUMBER_VARIATION_PASSWORD);
        mPairCode.setTextSize(13);'''
),
(
'''        mRootSw.setText("以 root 执行");''',
'''        mRootSw.setText("以 root 执行（需要时手动开启）");'''
),
(
'''        mRootSw.setChecked(true);''',
'''        mRootSw.setChecked(false);'''
),
]

for old, new in replacements:
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one match, got {count}: {old[:90]!r}")
    s = s.replace(old, new, 1)

if s.count("{") != s.count("}"):
    raise SystemExit("Brace balance check failed")
path.write_text(s, encoding="utf-8")
print("UI refinements applied.")

# Use public Maven mirrors to avoid Maven Central rate-limit failures in CI.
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
    print("Maven mirror and retry settings applied.")
else:
    raise SystemExit("build.sh not found after source extraction")

