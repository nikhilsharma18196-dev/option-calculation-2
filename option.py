import streamlit as st
import pandas as pd
import random

st.set_page_config(page_title="Option Manipulation Simulator", layout="centered")

st.title("📉 Illiquid Option Manipulation Simulation")

# Sidebar parameters
st.sidebar.header("Simulation Parameters")
fair_price = st.sidebar.number_input("Fair Price of Option", 20.0, 200.0, 40.0, 1.0)
initial_bid = st.sidebar.number_input("Initial Bid", 0.0, 100.0, 20.0, 1.0)
initial_ask = st.sidebar.number_input("Initial Ask", 0.0, 200.0, 80.0, 1.0)
algo_step = st.sidebar.slider("Algo Aggressive Step", 0.5, 10.0, 2.0, 0.5)
human_step = st.sidebar.slider("Human Chase Step", 0.5, 10.0, 1.5, 0.5)
target_mult = st.sidebar.slider("Algo Flip Level (% of Fair Value)", 100, 200, 120, 5)
max_steps = st.sidebar.slider("Max Steps", 10, 100, 30)
run_sim = st.sidebar.button("▶️ Run Simulation")

if run_sim:
    # Initialize
    target_flip = fair_price * (target_mult / 100)
    market_price = (initial_bid + initial_ask) / 2
    algo_inventory = 0.0
    human_inventory = 0.0
    human_limit = initial_bid + 1.0
    event_log = []

    def log(step, actor, action, price, qty, note=""):
        event_log.append({
            "Step": step,
            "Actor": actor,
            "Action": action,
            "Price": round(price, 2),
            "Qty": qty,
            "Algo_Inventory": round(algo_inventory, 2),
            "Human_Inventory": round(human_inventory, 2),
            "Note": note
        })

    # Step 0: initial market
    log(0, "Market", "Quotes", market_price, 0, f"Bid={initial_bid}, Ask={initial_ask}, Fair={fair_price}")
    log(1, "Human", "Post Limit Buy", human_limit, 1, "Resting buy order at 21")

    step = 2
    random.seed(1)

    # Simulation loop
    while step < max_steps:
        if market_price < fair_price:
