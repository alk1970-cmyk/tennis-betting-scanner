import streamlit as st
from dataclasses import dataclass
from typing import List


# =========================
# DATA MODELS
# =========================
@dataclass
class Player:
    name: str
    elo: float
    surface_elo: float
    hold_pct: float
    return_pct: float
    form: float


@dataclass
class Match:
    p1: Player
    p2: Player
    odds_p1: float
    odds_p2: float


@dataclass
class Bet:
    match: str
    player: str
    model_prob: float
    market_prob: float
    edge: float
    odds: float


# =========================
# MODEL (Tennis Abstract style)
# =========================
def win_prob(p1: Player, p2: Player) -> float:
    s1 = (
        0.40 * p1.surface_elo +
        0.20 * p1.elo +
        0.20 * (p1.hold_pct * 100) +
        0.15 * (p1.return_pct * 100) +
        0.05 * p1.form
    )

    s2 = (
        0.40 * p2.surface_elo +
        0.20 * p2.elo +
        0.20 * (p2.hold_pct * 100) +
        0.15 * (p2.return_pct * 100) +
        0.05 * p2.form
    )

    return s1 / (s1 + s2)


def odds_to_prob(odds: float) -> float:
    return 1 / odds


def edge(model, market):
    return model - market


# =========================
# SCANNER
# =========================
def scan(matches: List[Match], min_edge=0.03) -> List[Bet]:
    bets = []

    for m in matches:

        p1_model = win_prob(m.p1, m.p2)
        p1_market = odds_to_prob(m.odds_p1)
        p1_edge = edge(p1_model, p1_market)

        if p1_edge > min_edge:
            bets.append(Bet(
                match=f"{m.p1.name} vs {m.p2.name}",
                player=m.p1.name,
                model_prob=p1_model,
                market_prob=p1_market,
                edge=p1_edge,
                odds=m.odds_p1
            ))

        p2_model = 1 - p1_model
        p2_market = odds_to_prob(m.odds_p2)
        p2_edge = edge(p2_model, p2_market)

        if p2_edge > min_edge:
            bets.append(Bet(
                match=f"{m.p1.name} vs {m.p2.name}",
                player=m.p2.name,
                model_prob=p2_model,
                market_prob=p2_market,
                edge=p2_edge,
                odds=m.odds_p2
            ))

    bets.sort(key=lambda x: x.edge, reverse=True)
    return bets[:5]


# =========================
# UI
# =========================
st.set_page_config(page_title="🎾 Betting Scanner", layout="wide")

st.title("🎾 Tennis Betting Scanner (ATP + WTA)")
st.write("Model: Tennis Abstract style + Odds comparison")

st.sidebar.header("⚙️ Settings")
min_edge = st.sidebar.slider("Minimum Edge", 0.00, 0.10, 0.03, 0.01)


# =========================
# SAMPLE DATA (îl vei înlocui cu real data mai târziu)
# =========================
mensik = Player("Mensik", 1750, 1800, 0.88, 0.42, 78)
mannarino = Player("Mannarino", 1680, 1650, 0.85, 0.38, 65)

nakashima = Player("Nakashima", 1720, 1780, 0.86, 0.44, 72)
fucsovics = Player("Fucsovics", 1700, 1670, 0.83, 0.40, 60)

giron = Player("Giron", 1710, 1720, 0.84, 0.41, 68)
buse = Player("Buse", 1660, 1600, 0.82, 0.39, 66)


matches = [
    Match(mensik, mannarino, 1.55, 2.50),
    Match(nakashima, fucsovics, 1.65, 2.30),
    Match(giron, buse, 1.60, 2.40),
]


# =========================
# RUN SCANNER
# =========================
bets = scan(matches, min_edge)


# =========================
# DISPLAY RESULTS
# =========================
st.subheader("🔥 Today's Value Bets")

if not bets:
    st.warning("No value bets found today.")
else:
    for i, b in enumerate(bets, 1):
        st.markdown(f"### #{i}")
        st.write(f"🎾 **Match:** {b.match}")
        st.write(f"🏆 **Player:** {b.player}")
        st.write(f"📊 Model Prob: {b.model_prob:.3f}")
        st.write(f"💰 Market Prob: {b.market_prob:.3f}")
        st.write(f"⚖️ Edge: {b.edge:.3f}")
        st.write(f"🎯 Odds: {b.odds}")
        st.divider()
