# -*- coding: utf-8 -*-
import os
import pandas as pd
import streamlit as st

# =========================================================
# 設定
# =========================================================
DATA_FILE = "data.xlsx"

GENRES = [
    "   ", "アクション", "コメディ", "ドラマ", "ホラー", "SF", "ファンタジー",
    "ロマンス", "アニメ", "ドキュメンタリー", "ミュージカル", "青春",
    "ヒューマンドラマ", "ファミリー", "キッズ", "特撮", "短編"
]

RATINGS = ["☆☆☆☆☆", "☆☆☆☆★", "☆☆☆★★", "☆☆★★★", "☆★★★★", "★★★★★"]

COLUMNS = ["タイトル", "作品のURL", "コメント", "画像のURL", "ジャンル", "評価"]


# =========================================================
# ユーティリティ
# =========================================================
def _empty_df() -> pd.DataFrame:
    return pd.DataFrame(columns=COLUMNS)


def load_data() -> pd.DataFrame:
    """Excel からデータを読み込む。なければ空の DataFrame。"""
    if not os.path.exists(DATA_FILE):
        return _empty_df()

    try:
        df = pd.read_excel(DATA_FILE)
    except Exception:
        # 破損などで読めない場合のフォールバック
        return _empty_df()

    # 必須カラムを保証（欠けていれば追加）
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = "" if col != "評価" else RATINGS[0]

    # 余計なカラムは落とす（列順も揃える）
    df = df[COLUMNS]

    # 「ジャンル」は単一選択（文字列）に統一
    def _normalize_genre(x):
        if isinstance(x, list):
            return x[0] if x else "   "
        return str(x) if pd.notna(x) else "   "

    df["ジャンル"] = df["ジャンル"].apply(_normalize_genre)

    # 「評価」も文字列にしておく
    df["評価"] = df["評価"].astype(str)

    return df


def save_data(df: pd.DataFrame):
    """Excel へ保存（列順を固定）"""
    df = df[COLUMNS]
    df.to_excel(DATA_FILE, index=False)


# =========================================================
# メインアプリ
# =========================================================
def main():
    st.title("🎬 映画・アニメ コメント一覧")

    menu = ["表示", "登録", "更新", "削除"]
    choice = st.sidebar.selectbox("メニュー", menu)

    df = load_data()

    # -----------------------------
    # 表示
    # -----------------------------
    if choice == "表示":
        st.subheader("データ一覧")
        if df.empty:
            st.info("データがありません。サイドバーの「登録」から追加してください。")
        else:
            st.dataframe(df, use_container_width=True)

    # -----------------------------
    # 登録
    # -----------------------------
    elif choice == "登録":
        st.subheader("新規登録")

        title = st.text_input("タイトル")
        url = st.text_input("作品のURL")
        comment = st.text_input("コメント")
        image_url = st.text_input("画像のURL")

        genre = st.selectbox("ジャンル（1つだけ）", GENRES, index=0)
        rating = st.selectbox("評価", RATINGS, index=0)

        if st.button("登録"):
            if not title.strip():
                st.warning("タイトルは必須です。")
            else:
                new_row = {
                    "タイトル": title.strip(),
                    "作品のURL": url.strip(),
                    "コメント": comment.strip(),
                    "画像のURL": image_url.strip(),
                    "ジャンル": genre,
                    "評価": rating,
                }
                df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                save_data(df)
                st.success("登録しました。データが更新されました。")

    # -----------------------------
    # 更新
    # -----------------------------
    elif choice == "更新":
        st.subheader("更新")
        if df.empty:
            st.warning("データがありません。まず登録してください。")
        else:
            # 行を選ぶ（見やすいように表示名を工夫）
            def _row_label(i):
                row = df.loc[i]
                return f"[{i}] {row['タイトル']}"

            idx = st.selectbox("更新する行を選択", df.index, format_func=_row_label)

            row = df.loc[idx]

            title = st.text_input("タイトル", value=str(row["タイトル"]))
            url = st.text_input("作品のURL", value=str(row["作品のURL"]))
            comment = st.text_input("コメント", value=str(row["コメント"]))
            image_url = st.text_input("画像のURL", value=str(row["画像のURL"]))

            # 既存値が GENRES に無ければ 0 番目（"   "）にフォールバック
            genre_index = GENRES.index(row["ジャンル"]) if row["ジャンル"] in GENRES else 0
            genre = st.selectbox("ジャンル（1つだけ）", GENRES, index=genre_index)

            # 評価の既存値がリストに無い場合もフォールバック
            rating_index = RATINGS.index(row["評価"]) if row["評価"] in RATINGS else 0
            rating = st.selectbox("評価", RATINGS, index=rating_index)

            if st.button("更新"):
                df.loc[idx, "タイトル"] = title.strip()
                df.loc[idx, "作品のURL"] = url.strip()
                df.loc[idx, "コメント"] = comment.strip()
                df.loc[idx, "画像のURL"] = image_url.strip()
                df.loc[idx, "ジャンル"] = genre
                df.loc[idx, "評価"] = rating

                save_data(df)
                st.success("更新しました。データが変更されました。")

    # -----------------------------
    # 削除
    # -----------------------------
    elif choice == "削除":
        st.subheader("削除")
        if df.empty:
            st.warning("データがありません。")
        else:
            def _row_label(i):
                row = df.loc[i]
                return f"[{i}] {row['タイトル']}"

            idx = st.selectbox("削除する行を選択", df.index, format_func=_row_label)

            if st.button("削除"):
                df = df.drop(index=idx).reset_index(drop=True)
                save_data(df)
                st.success("削除しました。データが更新されました。")


if __name__ == "__main__":
    main()
