import os
import re
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_files_exist():
    required_files = [
        "index.html",
        "css/main.css",
        "css/components.css",
        "css/math.css",
        "js/questions.js",
        "js/storage.js",
        "js/app.js",
        "README.md"
    ]
    for rf in required_files:
        assert os.path.exists(rf), f"Missing required file: {rf}"
    print("✓ All required files exist.")

def test_scope_and_rules():
    with open("js/questions.js", "r", encoding="utf-8") as f:
        q_code = f.read()

    # Ch 6.3 Logistic regression must be 100% excluded from actual questions
    # (Allow header disclaimer: "Ch 6.3 羅吉斯迴歸 100% 排除")
    # Verify no question title or prompt contains Logistic
    assert "羅吉斯" not in q_code.replace("Ch 6.3 羅吉斯迴歸 100% 排除", "").replace("6.3 羅吉斯迴歸 100% 排除", ""), "FATAL: '羅吉斯' question found!"

    # Percentile formula must use (n-1)+1
    assert "(n - 1) + 1" in q_code or "(n-1)+1" in q_code or "(n - 1) + 1" in q_code, "Percentile formula must use board standard (n-1)+1"

    # Check 6 units exist
    expected_units = [
        "ch02-descriptive",
        "ch02-similarity",
        "ch03-probability",
        "ch06-regression",
        "ch10-lp",
        "ch13-decision"
    ]
    for u in expected_units:
        assert f'id: "{u}"' in q_code or f"'{u}'" in q_code, f"Missing unit: {u}"

    # Unit 6 scope audit: must be 13.2 (不確定情況下之決策準則)
    assert 'name: "單元六：不確定情況下之決策準則"' in q_code, "Unit 6 name must be '單元六：不確定情況下之決策準則'"
    assert "不確定決策準則與決策樹" not in q_code, "Obsolete '不確定決策準則與決策樹' still found in q_code!"

    # Unit 3 Level 4 must have q-u3-l4-02 (企3B 課堂作業範例 EX1 & EX2 Bayes' theorem only)
    assert 'id: "q-u3-l4-02"' in q_code, "Missing q-u3-l4-02 in Unit 3!"
    assert "企3B 作業 EX1 & EX2" in q_code, "q-u3-l4-02 title must reference 企3B 作業 EX1 & EX2"
    assert "0.675" in q_code, "q-u3-l4-02 must include P(BS) = 0.675"
    assert "0.325" in q_code, "q-u3-l4-02 must include P(BF) = 0.325"
    assert "14/15" in q_code, "q-u3-l4-02 must include P(AS|BS) = 14/15"
    assert "14/65" in q_code, "q-u3-l4-02 must include P(AS|BF) = 14/65"

    # Unit 6 must contain Homework 1107 Question 3 payoff matrix problem
    assert 'id: "q-u6-l4-01"' in q_code, "Missing q-u6-l4-01 in Unit 6!"
    assert "作業 1107 題三" in q_code, "Unit 6 Level 4 must feature Homework 1107 Q3"
    assert 'id: "q-u6-l4-02"' in q_code, "Missing q-u6-l4-02 in Unit 6!"
    assert "correctAnswer: 7.0" in q_code or "correctAnswer: 7" in q_code, "q-u6-l4-02 correctAnswer must be 7"

    # Verify app.js spotlight table correctness
    with open("js/app.js", "r", encoding="utf-8") as f:
        app_js = f.read()
    assert "基基準" not in app_js, "Typo '基基準' found in js/app.js!"
    assert "事後後悔（後驗機率）" not in app_js, "Typo '事後後悔（後驗機率）' found in js/app.js!"
    # Verify Minimax Regret 2-step table transformation
    assert "各情境最佳獲利基準" in app_js, "Minimax Regret must have Step 1 benchmark row '各情境最佳獲利基準'!"
    assert "Column Max" in app_js, "Minimax Regret must include Column Max benchmark indicator!"
    assert "機會損失（遺憾值）" in app_js, "Minimax Regret must have transition formula banner!"
    assert "方案 B" in app_js and "cell-winner" in app_js, "Scheme B must be marked as cell-winner in Minimax Regret spotlight!"
    assert "(最小遺憾 🏆)" in app_js, "Scheme B must have 最小遺憾 winner badge!"
    assert "max(30, 0, 30)" in app_js, "Scheme B must include row max derivation breakdown max(30, 0, 30)!"
    assert "選方案 B（最壞遺憾僅 30 萬）" in app_js, "Minimax Regret must feature Scheme B winner takeaway banner!"
    assert "100 - 70 = 30" in app_js, "Minimax Regret must include cell derivation breakdown (100 - 70 = 30)!"
    assert "40 - (-20) = 60" in app_js, "Minimax Regret must include negative payoff derivation breakdown (40 - (-20) = 60)!"
    assert "setRegretStepView" in app_js, "Minimax Regret must include setRegretStepView step toggle function!"
    assert 'id="step1NextPrompt"' in app_js and 'display: none' in app_js, "Step navigation prompts must be hidden by default in all view!"
    assert "📌 <strong>第 1 步：原始收益與情境基準</strong>" in app_js, "setRegretStepView must dynamically update expBox on step1!"
    assert "💔 <strong>第 2 步：機會損失矩陣與決策</strong>" in app_js, "setRegretStepView must dynamically update expBox on step2!"

    with open("css/math.css", "r", encoding="utf-8") as f:
        math_css = f.read()
    assert ".regret-benchmark-row" in math_css, "css/math.css must define .regret-benchmark-row!"

    print("✓ Scope and knowledge base rules verified (Ch 6.3 excluded, percentile board note verified, 6 units present, Unit 3 Bayes boss verified, Unit 6 13.2 strict scope and 2-step regret spotlight table verified).")


def test_html_and_cdn():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    assert "katex.min.css" in html, "KaTeX CSS missing in index.html"
    assert "katex.min.js" in html, "KaTeX JS missing in index.html"
    assert "auto-render.min.js" in html, "KaTeX auto-render missing in index.html"
    assert 'href="css/main.css"' in html, "css/main.css link missing"
    assert 'href="css/components.css"' in html, "css/components.css link missing"
    assert 'href="css/math.css"' in html, "css/math.css link missing"
    assert 'src="js/questions.js"' in html, "js/questions.js missing"
    assert 'src="js/storage.js"' in html, "js/storage.js missing"
    assert 'src="js/app.js"' in html, "js/app.js missing"
    assert "btnWeaknessMode" in html, "btnWeaknessMode missing"
    assert "btnQuickCram" in html, "btnQuickCram missing"
    assert "btnDashboard" in html, "btnDashboard missing"
    print("✓ index.html structure, KaTeX CDN, scripts, and responsive buttons verified.")

def test_questions_data():
    with open("js/questions.js", "r", encoding="utf-8") as f:
        q_code = f.read()

    # Find all question objects
    q_ids = re.findall(r'id:\s*"([^"]+)"', q_code)
    # Filter out units IDs
    actual_q_ids = [qid for qid in q_ids if qid.startswith("q-")]
    print(f"✓ Found {len(actual_q_ids)} distinct questions in question bank:")
    for qid in actual_q_ids:
        print(f"  - {qid}")
    assert len(actual_q_ids) >= 15, "Question count should cover all units and levels!"

if __name__ == "__main__":
    test_files_exist()
    test_scope_and_rules()
    test_html_and_cdn()
    test_questions_data()
    print("\n🎉 ALL UNIT AND INTEGRATION CHECKS PASSED SUCCESSFULLY!")
