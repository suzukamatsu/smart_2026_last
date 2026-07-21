from google import genai
import streamlit as st
st.set_page_config(
    page_title="Campus & Beauty AI App",
    page_icon="✨",
    layout="centered",
)

# カスタムCSS（背景色・フォント・ボタン・枠線のデザイン調整）
st.markdown("""
    <style>
        /* 1. アプリ全体の背景色（柔らかいピンクベージュ） */
        .stApp {
            background-color: #FAF4F3;
        }

        /* 2. サイドバーの背景色（一段明るいミルキーピンク） */
        [data-testid="stSidebar"] {
            background-color: #FFF9F8;
            border-right: 1px solid #F2E3DF;
        }

        /* 3. 全体のフォント指定（丸みがあり読みやすい） */
        html, body, [class*="css"] {
            font-family: 'Helvetica Neue', Arial, 'Hiragino Kaku Gothic ProN', 'Hiragino Sans', 'Meiryo', sans-serif;
            color: #5A4E4D;
        }

        /* 4. メインタイトル（ローズピンク ＋ 控えめな下線） */
        h1 {
            color: #C27D86 !important;
            font-size: 2.1rem !important;
            font-weight: 700 !important;
            padding-bottom: 8px;
            border-bottom: 2px dashed #E5C3C6;
            margin-bottom: 20px !important;
        }

        /* 5. サブタイトル（落ち着いたピンクブラウン） */
        h2, h3 {
            color: #8C6267 !important;
            font-weight: 600 !important;
        }

        /* 6. ボタンのデザイン（ぷっくり感のあるピンク＆ホバー効果） */
        .stButton>button {
            color: #FFFFFF !important;
            background: linear-gradient(135deg, #E2959D, #C27D86) !important;
            border-radius: 25px !important;
            border: none !important;
            padding: 10px 28px !important;
            font-weight: bold !important;
            box-shadow: 0 4px 10px rgba(194, 125, 134, 0.25);
            transition: all 0.3s ease;
            width: 100%;
        }
        
        .stButton>button:hover {
            background: linear-gradient(135deg, #C27D86, #A8656E) !important;
            box-shadow: 0 6px 14px rgba(194, 125, 134, 0.35);
            transform: translateY(-1px);
        }

        /* 7. 入力フォーム（丸みを持たせたホワイトのカード風デザイン） */
        .stTextArea textarea, .stTextInput input, div[data-baseweb="select"] {
            border-radius: 12px !important;
            border: 1px solid #E5D5D1 !important;
            background-color: #FFFFFF !important;
            color: #5A4E4D !important;
        }

        /* 8. 生成された文章の表示枠（コードブロック/出力エリア） */
        .stCodeBlock, div[data-testid="stText"] {
            border-radius: 12px !important;
            border: 1px solid #E8D8D5 !important;
            background-color: #FFFFFF !important;
        }
    </style>
""", unsafe_allow_html=True)

# APIキーの取得とクライアントの初期化
api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

# 使用するモデルの指定
MODEL_NAME = "gemini-3.5-flash"

# サイドバーでモードを切り替え
st.sidebar.title("メニュー選択")
app_mode = st.sidebar.radio("使いたい機能を選んでください:", ["メール作成アシスタント", "新作コスメ情報・トレンド"])

if app_mode == "メール作成アシスタント":
    st.title("就活・大学生活お助け！丁寧メール作成 📧")
    st.write("教授、事務、または企業の採用担当者へ送るメールを、失礼のない丁寧な文章に整えます。")

    situation = st.selectbox("シチュエーション:", [
        "欠席の連絡", "レポート提出の遅れ", "質問・アポイント", 
        "【就活】OB/OG訪問の依頼", "【就活】面接のお礼", "【就活】日程調整", "その他"
    ])
    user_input = st.text_area("メールに入れたい内容（箇条書きでOK）:",
                              placeholder="例：インターンシップのお礼を伝えたい。特に〇〇という話が勉強になった。")

    if st.button("メール案を作成する"):
        if user_input:
            with st.spinner("メール案を考えています..."):
                system_prompt = f"""
                あなたは大学生のメール作成を支援するプロのアシスタントです。
                シチュエーション: {situation}
                以下の指示に従ってメール案を作成してください。
                1. 大学の教授や職員に対して非常に丁寧な敬語を使うこと。
                2. 就職活動の場合は、ビジネス文書として適切なマナー（宛先、挨拶、名乗り、結び）を守ること。
                3. 件名も必ず作成すること。
                4. [学籍番号] や [氏名] など、ユーザーが書き換えるべき場所はブラケットで囲むこと。
                """
                full_prompt = f"{system_prompt}\n伝えたい内容: {user_input}"

                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=full_prompt,
                )
            
                st.markdown("---")
                st.subheader("生成されたメール案")
                st.code(response.text, language="text")
                st.info("※ [ ] の部分は自分の情報に書き換えて送信してください。")
        else:
            st.warning("内容を入力してください。")

elif app_mode == "新作コスメ情報・トレンド":
    st.title("美容・新作コスメコンシェルジュ ✨")
    st.write("最新のコスメトレンドや、特定の悩みに合わせた新作情報をAIが教えます。")

    col1, col2, col3 = st.columns(3)
    with col1:
        season = st.selectbox("ターゲット時期:", ["2024 秋", "2024 冬", "2025 春", "最新"])
    with col2:
        category = st.selectbox("カテゴリー:", ["すべて", "スキンケア", "ベースメイク", "リップ", "アイメイク"])
    with col3:
        # 【追加条件】価格帯（予算）指定
        budget = st.selectbox("予算・価格帯:", [
            "こだわりなし", 
            "プチプラ中心（〜2,000円）", 
            "ミドルプライス（2,000円〜5,000円）", 
            "デパコス中心（5,000円〜）"
        ])
    specific_request = st.text_input("気になる悩みやキーワード（任意）:", 
                                    placeholder="例：乾燥肌におすすめ、デパコス、プチプラ、粘膜リップ")

    if st.button("最新情報をチェックする"):
        with st.spinner("指定された予算・条件でトレンドを分析中..."):
            # プロンプトへの条件追加
            cosme_prompt = f"""
            あなたは美容雑誌の編集者のような、トレンドに敏感なコスメエキスパートです。
            以下の条件に基づいて、最新のコスメ情報やおすすめアイテムを提案してください。

            【検索・提案条件】
            - 時期: {season}
            - カテゴリー: {category}
            - 予算/価格帯: {budget}
            - ユーザーの悩み/希望キーワード: {specific_request if specific_request else '特になし'}

            【回答フォーマット】
            1. **今のトレンド解説**（選択された時期・カテゴリーの流行ポイント）
            2. **おすすめアイテム 3選**
               各アイテムごとに以下を明記すること：
               - ブランド名 / 商品名
               - 価格目安（指定された予算範囲に合わせる）
               - おすすめ理由・特徴
            3. **アドバイス**（ユーザーの悩み・リクエストに応じたプロ目線のアドバイス）
            """

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=cosme_prompt,
            )

            st.markdown("---")
            st.subheader(f"✨ {season} コスメ提案レポート")
            st.write(response.text)
            st.caption("※情報はAIの学習データに基づいています。正確な発売日や価格は公式サイトをご確認ください。")

            # おまけ演出
            if "プチプラ" in budget or "プチプラ" in specific_request:
                st.balloons()