import streamlit as st # type: ignore
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
import datetime

# 1. 準備：鍵を読み込む
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

# 2. 魔法の金庫番
# プログラムが再実行されても、ここにレシピを入れておけば消えません
if "recipe" not in st.session_state:
    st.session_state.recipe = None

# 3. --- サイドバーの設定 ---
with st.sidebar:
    st.header("⭐ お気に入りレシピ")
    if st.button("お気に入りを読み込む"):
        if os.path.exists("favorite_recipes.json"):
            with open("favorite_recipes.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                # 最新の3件を逆順に表示
                for item in reversed(data[-3:]):
                    st.info(f"📅 {item['data']}\n\n{item['recipe']}")
        else:
            st.warning("まだ保存されたレシピがありません。")

# --- 4. メイン画面の設定 ---
st.title("🍳 AI献立マネージャー Web")

ingredients = st.text_input("食材（例：鶏肉、キャベツ）", value="鶏肉、キャベツ")
feeling = st.selectbox("今の気分は？", ["がっつり食べたい", "ヘルシーがいい", "子供が喜ぶメニュー", "お酒のつまみ"])

# --- 献立を相談するボタン ---
if st.button("献立を相談する"):
    with st.spinner("AIが考え中..."):   # ぐるぐる回る演出    
        try:
            prompt =(f"食材「{ingredients}」を使い、"
                    f"気分「{feeling}」に合わせた献立を教えて。"
                    f"料理名、材料、３行以内の作り方で。")
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}]
            )

            # 金庫（session_state）にレシピを保存する
            st.session_state.recipe = response.choices[0].message.content
        except Exception as e:
            st.error(f"エラーが発生しました：{e}")

# --- レシピが表示された場合のみ、保存ボタンを出す ---
if st.session_state.recipe:
    st.success("レシピが完成しました！")
    st.markdown(st.session_state.recipe)

    st.markdown("---")
    # この保存ボタンを押しても、レシピは session_state にあるので消えません
    if st.button("⭐ このレシピを保存する"):
        filename = "favorite_recipes.json"

        # 第1章の知識：JSON読み込み＆追記
        recipe_list = []
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                # json.laod(f)でファイルの中身をリストとして取り出します
                recipe_list = json.load(f)
        
        # 新しいレシピデータを作成
        new_data = {
            "data": datetime.datetime.now().strftime("%Y/%m%d %H:%M:%S"),
            "recipe": st.session_state.recipe    # AIが考えたレシピ変数
        }    

        recipe_list.append(new_data)
        
        # 4. 【重要！】ファイルに書き込む（上書き保存）
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(recipe_list, f, ensure_ascii=False, indent=4)
            
        st.balloons()   # お祝いの風船を飛ばす！
        st.success("お気に入りに保存しました！")
