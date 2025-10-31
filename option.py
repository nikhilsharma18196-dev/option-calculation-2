# app.py
import streamlit as st
import pandas as pd
import random

st.set_page_config(page_title="Option Manipulation Simulator", layout="centered")

st.title("📉 Illiquid Option Manipulation Simulation (No matplotlib)")

# Sidebar parameters
st.sidebar.header("Simulation Parameters")
fair_price = st.sidebar.number_input("Fair Price of Option", 20.0, 200.0, 40.0, 1.0)
initial_bid = st.sidebar.number_input("Initial Bid", 0.0, 100.0, 20.0, 1.0)
initial_ask = st.sidebar.number_input("Initial Ask", 0.0, 200.0, 80.0, 1.0)
algo_step = st.sidebar.slider("Algo Aggressive Step", 0.5, 10.0, 2.0, 0.5)
human_step = st.sidebar.slider("Human Chase Step", 0.5, 10.0, 1.5, 0.5)
target_mult = st.sidebar.slider("Algo Flip Level (% of Fair Value)", 100, 200, 120, 5)
max_steps = st.sidebar.slider("Max Steps", 10, 200, 30)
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
        # Algo manipulates market
        if market_price < fair_price:
            market_price += algo_step
            algo_inventory += 1
            log(step, "Algo", "Aggressive Buy", market_price, 1, "Pushing price toward fair")

        elif market_price < target_flip:
            market_price += algo_step
            algo_inventory += 1
            log(step, "Algo", "Aggressive Buy", market_price, 1, "Extending above fair")

        else:
            # Algo flips and sells to human
            sell_price = target_flip
            if algo_inventory > 0:
                human_buys = 1.0
                algo_inventory -= human_buys
                human_inventory += human_buys
                market_price = sell_price
                log(step, "Algo", "Flip Sell to Human", sell_price, human_buys,
                    "Algo sold to chasing human at inflated price")
                log(step + 0.1, "Market", "Restore Quotes",
                    (initial_bid + initial_ask) / 2, 0,
                    f"Quotes reset: Bid={initial_bid}, Ask={initial_ask}")
            break

        # Human reacts by chasing price
        if market_price > human_limit and random.random() < 0.7:
            human_inventory += 1
            market_price += human_step
            log(step + 0.5, "Human", "Market Buy Chase", market_price, 1,
                "Human chasing rising market")

        step += 1

    # Final summary
    log(999, "Summary", "Final State", market_price, 0,
        f"Fair={fair_price}, Target_Flip={target_flip}, Algo_Inv={algo_inventory}, Human_Inv={human_inventory}")

    # Convert to DataFrame
    df = pd.DataFrame(event_log).sort_values("Step").reset_index(drop=True)

    # Display event log
    st.subheader("📜 Simulation Event Log")
    st.dataframe(df, use_container_width=True)

    # Build a chart-friendly DataFrame: Price, Fair, Target
    chart_df = pd.DataFrame({
        "Price": df["Price"].values,
        "Fair_Price": [fair_price] * len(df),
        "Target_Flip": [target_flip] * len(df),
    }, index=df["Step"].values)

    st.subheader("📈 Market Price Path")
    st.line_chart(chart_df)

    st.success("✅ Simulation complete — chart created with Streamlit's native plotting (no matplotlib).")

else:
    st.info("👈 Adjust parameters in the sidebar and click **Run Simulation** to start.")
