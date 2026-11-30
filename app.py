import streamlit as st
from datetime import date, timedelta
from predict import predict_category
from streamlit_mic_recorder import speech_to_text
from tracker import (
    CATEGORIES, add_expense, load_expenses, save_expenses,
    load_budgets, save_budgets, daily_budget_for, monthly_budget_for,
    spent_on_day, spent_in_month, budget_status,
    budgets_to_df, df_to_budgets, missing_budget_days,
)

st.set_page_config(page_title="Hinglish Expense Tracker", page_icon="💰")
st.title("Hinglish Expense Tracker")

# ---------- Callbacks ----------
def go_to_day(d):
    st.session_state["budget_day"] = d

def shift_day(n):
    st.session_state["budget_day"] += timedelta(days=n)

def save_and_next(day_key):
    value = st.session_state[f"day_budget_{day_key}"]
    b = load_budgets()
    b["daily_overrides"][day_key] = float(value)
    save_budgets(b)
    st.session_state["budget_day"] += timedelta(days=1)

# ---------- Session state init ----------
if "budget_day" not in st.session_state:
    st.session_state["budget_day"] = date.today()

budgets = load_budgets()
today = date.today().isoformat()
this_month = date.today().strftime("%Y-%m")

tab_add, tab_edit, tab_budget = st.tabs(
    ["Add expense", "Edit expenses", "Budgets & comparison"]
)

# ---------- TAB 1: Add expense ----------
with tab_add:
    st.subheader("Add an expense")

    col_text, col_mic = st.columns([5, 1])
    with col_mic:
        voice_text = speech_to_text(
            language="en-IN", start_prompt="🎤", stop_prompt="⏹️",
            just_once=True, key="stt",
        )
    if voice_text:
        st.session_state["expense_text"] = voice_text

    with col_text:
        user_input = st.text_input(
            "What did you buy? (Hinglish mein likho ya bolo)",
            placeholder="e.g. Swiggy se biryani mangwayi",
            key="expense_text",
        )

    amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Predict category"):
            if user_input.strip():
                st.success(f"Category: **{predict_category(user_input)}**")
            else:
                st.warning("Please type or speak an expense first.")
    with col2:
        if st.button("Save expense"):
            if user_input.strip() and amount > 0:
                cat = add_expense(user_input, amount)
                st.success(f"Saved: {cat} — ₹{amount:.0f}")
            else:
                st.warning("Please enter both the description and the amount.")

    df = load_expenses()
    today_spent = spent_on_day(df, today)
    month_spent = spent_in_month(df, this_month)
    today_budget = daily_budget_for(budgets, today)
    month_budget = monthly_budget_for(budgets, this_month)

    m1, m2 = st.columns(2)
    m1.metric("Today's spending", f"₹{today_spent:.0f}",
              f"₹{today_budget - today_spent:.0f} left", delta_color="normal")
    m2.metric("This month's spending", f"₹{month_spent:.0f}",
              f"₹{month_budget - month_spent:.0f} left", delta_color="normal")

    for msg in [budget_status(today_spent, today_budget, "Daily"),
                budget_status(month_spent, month_budget, "Monthly")]:
        if msg:
            st.warning(msg)

# ---------- TAB 2: Edit expenses ----------
with tab_edit:
    st.subheader("Edit or delete expenses")
    df = load_expenses()

    if df.empty:
        st.info("No expenses saved yet.")
    else:
        st.caption(
            "Double-click a cell to edit. To delete, select a row and press Delete. "
            "New rows can be added at the bottom. Then click **Save changes**."
        )
        categories = sorted(set(CATEGORIES) | set(df["category"].dropna().astype(str)))
        edited = st.data_editor(
            df,
            num_rows="dynamic",
            use_container_width=True,
            key="expense_editor",
            column_config={
                "date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
                "text": st.column_config.TextColumn("Description"),
                "amount": st.column_config.NumberColumn("Amount (₹)", min_value=0.0, step=10.0),
                "category": st.column_config.SelectboxColumn("Category", options=categories),
            },
        )
        if st.button("Save changes"):
            save_expenses(edited)
            st.success("Changes saved.")
            st.rerun()

# ---------- TAB 3: Budgets & comparison ----------
with tab_budget:
    # Day-by-day budget entry
    st.subheader("Set budget day by day")

    df = load_expenses()
    missing = missing_budget_days(df, budgets)
    if missing:
        st.warning(f"{len(missing)} din ka budget set nahi hai. Sabse purana: {missing[0]}")
        st.button(
            "Go to oldest missing day",
            on_click=go_to_day,
            args=(date.fromisoformat(missing[0]),),
        )
    else:
        st.success("Sab days ka budget set hai.")

    st.date_input("Select day", key="budget_day")
    day_key = st.session_state["budget_day"].isoformat()

    st.number_input(
        f"Budget for {day_key} (₹)", min_value=0.0, step=50.0,
        value=daily_budget_for(budgets, day_key),
        key=f"day_budget_{day_key}",
    )
    if day_key in budgets["daily_overrides"]:
        st.info(f"Is din ka budget saved hai: ₹{budgets['daily_overrides'][day_key]:.0f}")
    else:
        st.caption("Is din ka abhi koi budget set nahi hai, default budget use ho raha hai.")

    c_prev, c_save, c_stop = st.columns(3)
    c_prev.button("◀ Previous day", on_click=shift_day, args=(-1,))
    c_save.button("Save & next day ▶", on_click=save_and_next, args=(day_key,))
    c_stop.button("Stop (aaj par wapas)", on_click=go_to_day, args=(date.today(),))

    # Default and full budget table
    st.subheader("All budgets")
    st.caption(
        "Period mein **default** likho, ya date (YYYY-MM-DD) ya month (YYYY-MM). "
        "Type mein Day ya Month choose karo. Phir **Save budgets** dabao."
    )
    budget_table = st.data_editor(
        budgets_to_df(budgets),
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key="budget_editor",
        column_config={
            "Type": st.column_config.SelectboxColumn("Type", options=["Day", "Month"], required=True),
            "Period": st.column_config.TextColumn("Period (default / YYYY-MM-DD / YYYY-MM)", required=True),
            "Budget": st.column_config.NumberColumn("Budget (₹)", min_value=0.0, step=50.0, required=True),
        },
    )
    if st.button("Save budgets"):
        save_budgets(df_to_budgets(budget_table))
        st.success("Budgets saved.")
        st.rerun()

    # Comparison
    st.subheader("Comparison")
    c_day, c_month = st.columns(2)
    cmp_day = c_day.date_input("Compare day", value=date.today(), key="cmp_day")
    cmp_month = c_month.date_input("Compare month", value=date.today(), key="cmp_month")
    cmp_day_key = cmp_day.isoformat()
    cmp_month_key = cmp_month.strftime("%Y-%m")

    df = load_expenses()
    day_budget = daily_budget_for(budgets, cmp_day_key)
    month_budget_val = monthly_budget_for(budgets, cmp_month_key)
    day_spent = spent_on_day(df, cmp_day_key)
    month_spent = spent_in_month(df, cmp_month_key)

    c3, c4 = st.columns(2)
    c3.metric(f"Spent on {cmp_day_key}", f"₹{day_spent:.0f}",
              f"₹{day_budget - day_spent:.0f} left (budget ₹{day_budget:.0f})",
              delta_color="normal")
    c4.metric(f"Spent in {cmp_month_key}", f"₹{month_spent:.0f}",
              f"₹{month_budget_val - month_spent:.0f} left (budget ₹{month_budget_val:.0f})",
              delta_color="normal")

    for msg in [budget_status(day_spent, day_budget, "Daily"),
                budget_status(month_spent, month_budget_val, "Monthly")]:
        if msg:
            st.warning(msg)

    # Summaries
    if not df.empty:
        st.markdown("**Day-wise summary**")
        daily = df.groupby(df["date"].dt.strftime("%Y-%m-%d"))["amount"].sum().reset_index()
        daily.columns = ["Date", "Spent"]
        daily["Budget"] = daily["Date"].apply(lambda d: daily_budget_for(budgets, d))
        daily["Left"] = daily["Budget"] - daily["Spent"]
        st.dataframe(daily.sort_values("Date", ascending=False),
                     use_container_width=True, hide_index=True)

        st.markdown("**Month-wise summary**")
        monthly = df.groupby(df["date"].dt.strftime("%Y-%m"))["amount"].sum().reset_index()
        monthly.columns = ["Month", "Spent"]
        monthly["Budget"] = monthly["Month"].apply(lambda m: monthly_budget_for(budgets, m))
        monthly["Left"] = monthly["Budget"] - monthly["Spent"]
        st.dataframe(monthly.sort_values("Month", ascending=False),
                     use_container_width=True, hide_index=True)

 

