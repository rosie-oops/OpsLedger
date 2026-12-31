import streamlit as st
import uuid

from database import get_connection
from agent import get_response
from tools import lookup_order, check_refund_eligibility, process_refund
from seed import seed_database

# Initialize the database with sample data
seed_database()

st.set_page_config(
    page_title="OpsLedger",
    page_icon="📦",
    layout="wide"
)

st.title("📦 OpsLedger")
st.caption("AI-powered e-commerce refund support agent")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_refund" not in st.session_state:
    st.session_state.pending_refund = None

# Sidebar
with st.sidebar:

    st.header("⚙️ System Settings")

    chaos_enabled = st.toggle(
        "Chaos Mode",
        value=False
    )

    if chaos_enabled:
        st.warning("⚠️ Chaos Mode is active")
    else:
        st.success("System operating normally")

    st.divider()

    st.header("Refund Approval")

    order_id = st.number_input(
        "Enter Order ID",
        min_value=1,
        value=1020,
        step=1
    )

    if st.button("Check Eligibility"):

        result = check_refund_eligibility(int(order_id))

        if result.get("eligible"):

            st.success("Order is eligible")

            st.write(
                f"Original amount: "
                f"{result['original_cents'] / 100:.2f}"
            )

            st.write(
                f"Restocking fee: "
                f"{result['fee_cents'] / 100:.2f}"
            )

            st.write(
                f"Refund amount: "
                f"{result['refund_cents'] / 100:.2f}"
            )

            st.session_state.pending_refund = {
                "order_id": int(order_id),
                "key": str(uuid.uuid4()),
                "amount": result["refund_cents"]
            }

        else:
            st.error(result.get("reason", "Not eligible"))
            st.session_state.pending_refund = None

    pending = st.session_state.pending_refund

    if pending:

        st.warning(
            f"Approval required for order "
            f"#{pending['order_id']}"
        )

        st.write(
            f"Refund: {pending['amount'] / 100:.2f}"
        )

        if st.button("Approve Refund"):

            result = process_refund(
                pending["order_id"],
                True,
                pending["key"],
                chaos_enabled
            )

            if result.get("success"):

                st.success("Refund processed successfully")
                st.session_state.pending_refund = None

            else:

                st.error(result.get("reason", "Refund failed"))

                if result.get("shipment_restored"):
                    st.info("Shipment restored successfully")

                if result.get("escalate"):
                    st.warning("Manual escalation required")

                st.session_state.pending_refund = None

        if st.button("Reject Refund"):

            st.session_state.pending_refund = None
            st.info("Refund request rejected")

# Main chatbot
st.subheader("💬 Support Chat")

# Preset test scenarios
st.markdown("### 🧪 Quick Test Scenarios")

scenarios = {
    "Policy Question": "What is the refund window?",
    "Order Lookup": "What are the details of order 1020?",
    "Refund Eligibility": "Is order 1017 eligible for a refund?",
    "Chaos: Service Failure": "What are the details of order 1024?",
    "Unanswerable Question": "What is the company's cryptocurrency policy?"
}

selected_scenario = st.selectbox(
    "Select a test scenario",
    list(scenarios.keys())
)

st.caption(scenarios[selected_scenario])

if st.button("Run Scenario"):
    st.session_state.scenario_prompt = scenarios[selected_scenario]

st.divider()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

typed_prompt = st.chat_input("Ask about orders or refund policies...")

prompt = st.session_state.pop("scenario_prompt", None) or typed_prompt

if prompt:

    history = list(st.session_state.messages)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                answer = get_response(prompt, history, chaos_enabled)
            except Exception as e:
                answer = f"Error: {e}"

            st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

# Read-only database tables
st.divider()
st.subheader("📊 Database Overview")

conn = get_connection()

try:
    orders = conn.execute("""
        SELECT orders.id, accounts.name,
               orders.amount_cents, orders.status
        FROM orders
        JOIN accounts ON orders.account_id = accounts.id
        ORDER BY orders.id
    """).fetchall()

    refunds = conn.execute("""
        SELECT id, order_id, amount_cents, status
        FROM refunds
        ORDER BY id
    """).fetchall()

    with st.expander("📦 Orders Table"):
        st.dataframe(
            [dict(row) for row in orders],
            use_container_width=True
        )

    with st.expander("💰 Refunds Table"):
        if refunds:
            st.dataframe(
                [dict(row) for row in refunds],
                use_container_width=True
            )
        else:
            st.info("No refunds recorded yet.")

finally:
    conn.close()