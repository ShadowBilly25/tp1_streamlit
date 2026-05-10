"""
TP1 - Recommendation System: Collaborative Filtering Item-Item (Top-N)
Interface Streamlit
Dataset : MovieLens ml-100k (téléchargé automatiquement)

Installation :
    pip install streamlit pandas numpy scikit-learn requests

Lancement :
    streamlit run tp1_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import requests, zipfile, io, os

# ─────────────────────────────────────────────
# 1. Chargement du dataset MovieLens 100k
# ─────────────────────────────────────────────

DATA_DIR = "ml-100k"

@st.cache_data(show_spinner="Téléchargement du dataset MovieLens 100k...")
def load_data():
    # Télécharger si nécessaire
    if not os.path.exists(DATA_DIR):
        url = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"
        r = requests.get(url)
        z = zipfile.ZipFile(io.BytesIO(r.content))
        z.extractall(".")

    # Ratings
    ratings = pd.read_csv(
        f"{DATA_DIR}/u.data",
        sep="\t",
        names=["user_id", "item_id", "rating", "timestamp"]
    )

    # Noms des films
    items = pd.read_csv(
        f"{DATA_DIR}/u.item",
        sep="|",
        encoding="latin-1",
        usecols=[0, 1],
        names=["item_id", "title"]
    )

    return ratings, items

# ─────────────────────────────────────────────
# 2. Construction de la matrice item-item
# ─────────────────────────────────────────────

@st.cache_data(show_spinner="Calcul des similarités item-item...")
def build_item_similarity(ratings):
    # Matrice user × item
    user_item = ratings.pivot_table(
        index="user_id", columns="item_id", values="rating"
    ).fillna(0)

    # Similarité cosinus entre items (transposée)
    item_matrix = user_item.T.values
    sim_matrix = cosine_similarity(item_matrix)
    item_ids = user_item.columns.tolist()

    sim_df = pd.DataFrame(sim_matrix, index=item_ids, columns=item_ids)
    return sim_df, user_item

# ─────────────────────────────────────────────
# 3. Fonction de recommandation Top-N
# ─────────────────────────────────────────────

def get_top_n_similar(item_id, sim_df, items_df, n=10):
    """Retourne les N films les plus similaires à item_id."""
    if item_id not in sim_df.index:
        return pd.DataFrame()

    scores = sim_df[item_id].drop(index=item_id).sort_values(ascending=False).head(n)
    result = scores.reset_index()
    result.columns = ["item_id", "similarity"]
    result = result.merge(items_df, on="item_id")
    result["similarity"] = result["similarity"].round(4)
    return result[["title", "similarity"]]


def recommend_for_user(user_id, ratings, sim_df, items_df, n=10):
    """
    Recommande des films à un utilisateur :
    - Récupère les films notés par l'utilisateur (score ≥ 4)
    - Pour chaque film aimé, récupère les voisins similaires
    - Agrège par score moyen pondéré, exclut les films déjà vus
    """
    user_ratings = ratings[ratings["user_id"] == user_id]
    liked = user_ratings[user_ratings["rating"] >= 4]["item_id"].tolist()

    if not liked:
        st.warning("Cet utilisateur n'a pas de films notés ≥ 4.")
        return pd.DataFrame()

    seen = set(user_ratings["item_id"].tolist())
    scores = {}

    for item_id in liked:
        if item_id not in sim_df.index:
            continue
        neighbors = sim_df[item_id].drop(index=item_id)
        for neighbor_id, sim in neighbors.items():
            if neighbor_id in seen:
                continue
            scores[neighbor_id] = scores.get(neighbor_id, 0) + sim

    if not scores:
        return pd.DataFrame()

    rec_df = pd.Series(scores).sort_values(ascending=False).head(n).reset_index()
    rec_df.columns = ["item_id", "score"]
    rec_df = rec_df.merge(items_df, on="item_id")
    rec_df["score"] = rec_df["score"].round(4)
    return rec_df[["title", "score"]]

# ─────────────────────────────────────────────
# 4. Interface Streamlit
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Système de Recommandation",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Système de Recommandation — Collaborative Filtering Item-Item")
st.markdown(
    "Dataset : **MovieLens 100k** · Méthode : **similarité cosinus item-item** · Top-N recommandations"
)

# Chargement
ratings, items = load_data()
sim_df, user_item = build_item_similarity(ratings)

st.success(f"✅ {ratings.shape[0]:,} évaluations · {items.shape[0]:,} films · {ratings['user_id'].nunique()} utilisateurs")

st.divider()

# ── Tabs ──
tab1, tab2 = st.tabs(["🎥 Films similaires", "👤 Recommandations pour un utilisateur"])

# ── Tab 1 : Films similaires à un film donné ──
with tab1:
    st.subheader("Trouver des films similaires")

    film_list = items["title"].sort_values().tolist()
    selected_film = st.selectbox("Choisissez un film :", film_list)
    top_n = st.slider("Nombre de recommandations (N) :", 5, 20, 10)

    if st.button("🔍 Trouver des films similaires", key="btn_item"):
        item_id = items[items["title"] == selected_film]["item_id"].values[0]
        results = get_top_n_similar(item_id, sim_df, items, n=top_n)

        if results.empty:
            st.error("Aucune recommandation trouvée pour ce film.")
        else:
            st.markdown(f"**Top {top_n} films similaires à _{selected_film}_ :**")
            results.index = results.index + 1  # index à partir de 1
            st.dataframe(
                results.rename(columns={"title": "Film", "similarity": "Similarité cosinus"}),
                width="stretch"
            )

            # Bar chart
            st.bar_chart(results.set_index("title")["similarity"])

# ── Tab 2 : Recommandations pour un utilisateur ──
with tab2:
    st.subheader("Recommandations personnalisées")

    user_ids = sorted(ratings["user_id"].unique().tolist())
    selected_user = st.selectbox("Choisissez un utilisateur :", user_ids)
    top_n_user = st.slider("Nombre de recommandations (N) :", 5, 20, 10, key="n_user")

    if st.button("🎯 Recommander des films", key="btn_user"):
        # Films déjà vus
        seen_films = ratings[ratings["user_id"] == selected_user].merge(items, on="item_id")
        liked_films = seen_films[seen_films["rating"] >= 4]["title"].tolist()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"**Films aimés (note ≥ 4) par l'utilisateur {selected_user} :**")
            if liked_films:
                for f in liked_films[:15]:
                    st.write(f"• {f}")
                if len(liked_films) > 15:
                    st.write(f"... et {len(liked_films) - 15} autres")
            else:
                st.write("Aucun film noté ≥ 4")

        with col2:
            recs = recommend_for_user(selected_user, ratings, sim_df, items, n=top_n_user)
            if not recs.empty:
                st.markdown(f"**Top {top_n_user} recommandations :**")
                recs.index = recs.index + 1
                st.dataframe(
                    recs.rename(columns={"title": "Film recommandé", "score": "Score agrégé"}),
                    width="stretch"
                )

st.divider()
st.caption("TP1 · Collaborative Filtering Item-Item · MovieLens 100k · Streamlit")
