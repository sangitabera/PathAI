import uuid
from datetime import datetime

import requests
import streamlit as st


# ============================================================
# CONFIG
# ============================================================

st.set_page_config(
    page_title="PathAI",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_API_URL = "http://127.0.0.1:8000"


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ---------- Global ---------- */

    .block-container {
        max-width: 1400px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* ---------- Header ---------- */

    .hero {
        padding: 1.5rem 1.8rem;
        border-radius: 18px;
        background: linear-gradient(
            135deg,
            rgba(30, 64, 175, 0.12),
            rgba(14, 116, 144, 0.08)
        );
        border: 1px solid rgba(100, 116, 139, 0.18);
        margin-bottom: 1.5rem;
    }

    .hero-title {
        font-size: 2.2rem;
        font-weight: 750;
        margin-bottom: 0.2rem;
    }

    .hero-subtitle {
        font-size: 1rem;
        opacity: 0.72;
    }

    /* ---------- Cards ---------- */

    .info-card {
        padding: 1rem 1.2rem;
        border-radius: 14px;
        border: 1px solid rgba(100, 116, 139, 0.2);
        background: rgba(148, 163, 184, 0.04);
        min-height: 100px;
    }

    .card-title {
        font-size: 0.85rem;
        opacity: 0.65;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .card-value {
        font-size: 1.15rem;
        font-weight: 650;
        margin-top: 0.4rem;
    }

    /* ---------- Agent badges ---------- */

    .agent-badge {
        display: inline-block;
        padding: 0.35rem 0.65rem;
        margin: 0.2rem;
        border-radius: 999px;
        background: rgba(59, 130, 246, 0.12);
        border: 1px solid rgba(59, 130, 246, 0.22);
        font-size: 0.8rem;
    }

    /* ---------- Status ---------- */

    .status-box {
        padding: 0.9rem 1rem;
        border-radius: 12px;
        border: 1px solid rgba(100, 116, 139, 0.2);
        margin: 0.5rem 0;
    }

    /* ---------- Footer ---------- */

    .footer {
        text-align: center;
        opacity: 0.55;
        padding-top: 2rem;
        font-size: 0.8rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

if "api_url" not in st.session_state:
    st.session_state.api_url = DEFAULT_API_URL

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "pending_review" not in st.session_state:
    st.session_state.pending_review = False

if "request_in_progress" not in st.session_state:
    st.session_state.request_in_progress = False


# ============================================================
# HELPERS
# ============================================================

def api_url(path: str) -> str:
    return f"{st.session_state.api_url.rstrip('/')}{path}"


def safe_get(data, key, default=""):
    if not isinstance(data, dict):
        return default

    value = data.get(key)

    if value is None:
        return default

    return value


def display_value(value):
    if value in (None, "", [], {}):
        return "Not available"

    if isinstance(value, (dict, list)):
        return value

    return str(value)


def reset_trip():
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.messages = []
    st.session_state.last_result = None
    st.session_state.pending_review = False


def check_health():
    try:
        response = requests.get(
            api_url("/health"),
            timeout=5,
        )

        if response.ok:
            return True, response.json()

        return False, response.text

    except requests.RequestException as exc:
        return False, str(exc)


def submit_trip(message: str):
    payload = {
        "message": message,
        "thread_id": st.session_state.thread_id,
    }

    response = requests.post(
        api_url("/api/travel"),
        json=payload,
        timeout=180,
    )

    try:
        data = response.json()
    except ValueError:
        data = {
            "success": False,
            "error": response.text,
        }

    if not response.ok:
        raise RuntimeError(
            data.get("error", "Travel planning request failed.")
        )

    return data


def submit_approval(approved: bool, feedback: str):
    payload = {
        "thread_id": st.session_state.thread_id,
        "approved": approved,
        "feedback": feedback,
    }

    response = requests.post(
        api_url("/api/travel/approve"),
        json=payload,
        timeout=180,
    )

    try:
        data = response.json()
    except ValueError:
        data = {
            "success": False,
            "error": response.text,
        }

    if not response.ok:
        raise RuntimeError(
            data.get("error", "Approval request failed.")
        )

    return data


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## ⚙️ PathAI")

    st.caption("AI-powered multi-agent travel planner")

    st.divider()

    st.markdown("### Backend")

    api_input = st.text_input(
        "FastAPI URL",
        value=st.session_state.api_url,
        help="URL where your FastAPI backend is running.",
    )

    if api_input != st.session_state.api_url:
        st.session_state.api_url = api_input.rstrip("/")

    health_col1, health_col2 = st.columns(2)

    with health_col1:
        if st.button(
            "Check API",
            use_container_width=True,
        ):
            ok, result = check_health()

            if ok:
                st.success("API Online")
            else:
                st.error("API Offline")

    with health_col2:
        if st.button(
            "New Trip",
            use_container_width=True,
        ):
            reset_trip()
            st.rerun()

    st.divider()

    st.markdown("### Session")

    st.caption(
        f"Thread: `{st.session_state.thread_id[:12]}...`"
    )

    st.caption(
        f"Messages: {len(st.session_state.messages)}"
    )

    st.divider()

    st.markdown("### Agent Architecture")

    st.markdown(
        """
        🛡️ **Guardrail**

        ↓

        🧠 **Supervisor**

        ↓

        ✈️ Flight · 🏨 Hotel · 🌦️ Weather · 💰 Budget

        ↓

        🗺️ **Itinerary**

        ↓

        👤 **Human Review**

        ↓

        ✨ **Final Plan**
        """
    )

    st.divider()

    st.caption("PathAI v1.0.0")


# ============================================================
# HEADER
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">✈️ PathAI</div>
        <div class="hero-subtitle">
            Multi-agent travel planning with intelligent routing,
            budget analysis, and human-in-the-loop review.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# TOP STATUS
# ============================================================

status_col1, status_col2, status_col3, status_col4 = st.columns(4)

with status_col1:
    st.metric(
        "Planning Mode",
        "Multi-Agent",
    )

with status_col2:
    st.metric(
        "Human Review",
        "Enabled",
    )

with status_col3:
    st.metric(
        "Session",
        st.session_state.thread_id[:8],
    )

with status_col4:
    if st.session_state.pending_review:
        st.metric(
            "Status",
            "Review Required",
        )
    else:
        st.metric(
            "Status",
            "Ready",
        )


# ============================================================
# CHAT HISTORY
# ============================================================

if st.session_state.messages:

    st.markdown("### 💬 Trip Conversation")

    for message in st.session_state.messages:

        role = message.get("role")
        content = message.get("content", "")

        if role == "user":

            with st.chat_message("user"):
                st.markdown(content)

        else:

            with st.chat_message("assistant"):
                st.markdown(content)


# ============================================================
# NEW TRIP INPUT
# ============================================================

st.markdown("### 🌍 Plan a Trip")

example_prompts = [
    "Plan a 5-day budget trip from Delhi to Goa for two people.",
    "Plan a romantic 7-day trip to Bali from Mumbai.",
    "Create a 4-day itinerary for Jaipur under ₹25,000.",
    "Plan a family trip to Kerala with hotels, flights, weather and budget.",
]

selected_example = st.selectbox(
    "Try an example",
    ["Custom request"] + example_prompts,
)

if selected_example == "Custom request":
    default_prompt = ""
else:
    default_prompt = selected_example


user_query = st.text_area(
    "What would you like to plan?",
    value=default_prompt,
    height=120,
    placeholder=(
        "Example: Plan a 5-day trip from Delhi to Goa for two people "
        "with a budget of ₹40,000. I prefer beaches and local food."
    ),
)

plan_col1, plan_col2 = st.columns([4, 1])

with plan_col1:

    plan_clicked = st.button(
        "🚀 Create Travel Plan",
        type="primary",
        use_container_width=True,
    )

with plan_col2:

    clear_clicked = st.button(
        "🗑️ Clear",
        use_container_width=True,
    )


if clear_clicked:
    reset_trip()
    st.rerun()


# ============================================================
# CREATE PLAN
# ============================================================

if plan_clicked:

    if not user_query.strip():
        st.warning("Please enter a travel request.")
        st.stop()

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_query.strip(),
        }
    )

    try:

        with st.status(
            "🧠 PathAI is planning your trip...",
            expanded=True,
        ) as status:

            st.write("🛡️ Validating travel request")
            st.write("🧠 Supervisor selecting specialist agents")
            st.write("✈️ Gathering flight information")
            st.write("🏨 Gathering accommodation information")
            st.write("🌦️ Checking travel conditions")
            st.write("💰 Analyzing budget")
            st.write("🗺️ Building itinerary")

            result = submit_trip(
                user_query.strip()
            )

            st.session_state.last_result = result

            status.update(
                label="✅ Draft travel plan ready",
                state="complete",
            )

        st.session_state.pending_review = True

        # Find a useful assistant response.
        draft = (
            result.get("draft_response")
            or result.get("itinerary")
            or result.get("approval_request")
            or result.get("message")
        )

        if draft:
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": str(draft),
                }
            )

        st.rerun()

    except requests.RequestException as exc:

        st.error(
            f"Could not connect to the TripMate API: {exc}"
        )

    except Exception as exc:

        st.error(
            f"Travel planning failed: {exc}"
        )


# ============================================================
# RESULTS
# ============================================================

result = st.session_state.last_result

if result:

    st.divider()

    st.markdown("## 🧠 Planning Results")

    # --------------------------------------------------------
    # Guardrail / Supervisor
    # --------------------------------------------------------

    with st.expander(
        "🛡️ Guardrail & Supervisor",
        expanded=True,
    ):

        guard_col1, guard_col2 = st.columns(2)

        with guard_col1:

            st.markdown("#### Guardrail")

            allowed = result.get(
                "guardrail_allowed"
            )

            if allowed is True:
                st.success(
                    "Travel request accepted."
                )

            elif allowed is False:
                st.error(
                    "Request rejected by guardrail."
                )

            else:
                st.info(
                    "Guardrail result not returned."
                )

            reason = result.get(
                "guardrail_reason"
            )

            if reason:
                st.caption(reason)

        with guard_col2:

            st.markdown("#### Supervisor")

            agents = result.get(
                "selected_agents",
                [],
            )

            if agents:

                for agent in agents:

                    st.markdown(
                        f'<span class="agent-badge">{agent}</span>',
                        unsafe_allow_html=True,
                    )

            else:

                st.caption(
                    "No agent routing information returned."
                )

            supervisor_reason = result.get(
                "supervisor_reasoning"
            )

            if supervisor_reason:
                st.caption(
                    supervisor_reason
                )


    # --------------------------------------------------------
    # Trip constraints
    # --------------------------------------------------------

    constraints = result.get(
        "trip_constraints",
        {},
    )

    if constraints:

        st.markdown("### 📋 Extracted Trip Constraints")

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.markdown(
                '<div class="info-card">'
                '<div class="card-title">Destination</div>'
                f'<div class="card-value">{display_value(constraints.get("destination"))}</div>'
                '</div>',
                unsafe_allow_html=True,
            )

        with c2:
            st.markdown(
                '<div class="info-card">'
                '<div class="card-title">Origin</div>'
                f'<div class="card-value">{display_value(constraints.get("origin"))}</div>'
                '</div>',
                unsafe_allow_html=True,
            )

        with c3:
            st.markdown(
                '<div class="info-card">'
                '<div class="card-title">Duration</div>'
                f'<div class="card-value">{display_value(constraints.get("duration"))}</div>'
                '</div>',
                unsafe_allow_html=True,
            )

        with c4:
            st.markdown(
                '<div class="info-card">'
                '<div class="card-title">Budget</div>'
                f'<div class="card-value">{display_value(constraints.get("budget"))}</div>'
                '</div>',
                unsafe_allow_html=True,
            )


    # --------------------------------------------------------
    # Specialist results
    # --------------------------------------------------------

    st.markdown("### 🔎 Specialist Analysis")

    flight_tab, hotel_tab, weather_tab, budget_tab = st.tabs(
        [
            "✈️ Flights",
            "🏨 Hotels",
            "🌦️ Weather",
            "💰 Budget",
        ]
    )

    with flight_tab:

        flight_data = result.get(
            "flight_results"
        )

        if flight_data:
            st.markdown(flight_data)
        else:
            st.info(
                "No flight analysis was returned."
            )

    with hotel_tab:

        hotel_data = result.get(
            "hotel_results"
        )

        if hotel_data:
            st.markdown(hotel_data)
        else:
            st.info(
                "No hotel analysis was returned."
            )

    with weather_tab:

        weather_data = result.get(
            "weather_results"
        )

        if weather_data:
            st.markdown(weather_data)
        else:
            st.info(
                "No weather analysis was returned."
            )

    with budget_tab:

        budget_data = result.get(
            "budget_results"
        )

        if budget_data:
            st.markdown(budget_data)
        else:
            st.info(
                "No budget analysis was returned."
            )


    # --------------------------------------------------------
    # Itinerary
    # --------------------------------------------------------

    itinerary = result.get(
        "itinerary"
    )

    if itinerary:

        st.markdown("### 🗺️ Draft Itinerary")

        st.markdown(
            itinerary
        )


    # --------------------------------------------------------
    # HITL
    # --------------------------------------------------------

    approval_request = result.get(
        "approval_request"
    )

    if approval_request or st.session_state.pending_review:

        st.divider()

        st.markdown(
            "## 👤 Human Review"
        )

        st.info(
            "Review the generated travel plan before it is finalized."
        )

        if approval_request:

            with st.expander(
                "📄 Review Request",
                expanded=True,
            ):
                st.markdown(
                    str(approval_request)
                )

        st.markdown(
            "### Is this plan ready to finalize?"
        )

        feedback = st.text_area(
            "Revision feedback",
            placeholder=(
                "Optional when approving. Required when requesting "
                "changes. Example: Reduce the hotel budget and add "
                "more local food experiences."
            ),
            height=120,
            key="human_feedback",
        )

        approve_col, revise_col = st.columns(2)

        with approve_col:

            approve_clicked = st.button(
                "✅ Approve & Finalize",
                type="primary",
                use_container_width=True,
            )

        with revise_col:

            revise_clicked = st.button(
                "🔄 Request Revision",
                use_container_width=True,
            )


        if approve_clicked:

            try:

                with st.spinner(
                    "Finalizing your travel plan..."
                ):

                    final_result = submit_approval(
                        approved=True,
                        feedback=feedback.strip(),
                    )

                st.session_state.last_result = final_result
                st.session_state.pending_review = False

                final_response = (
                    final_result.get("final_response")
                    or final_result.get("message")
                    or final_result.get("response")
                )

                if final_response:

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": str(
                                final_response
                            ),
                        }
                    )

                st.success(
                    "Travel plan approved and finalized."
                )

                st.rerun()

            except Exception as exc:

                st.error(
                    f"Could not finalize the plan: {exc}"
                )


        if revise_clicked:

            if not feedback.strip():

                st.warning(
                    "Please provide revision feedback before requesting changes."
                )

            else:

                try:

                    with st.spinner(
                        "Sending your feedback to the travel planner..."
                    ):

                        revised_result = submit_approval(
                            approved=False,
                            feedback=feedback.strip(),
                        )

                    st.session_state.last_result = revised_result
                    st.session_state.pending_review = True

                    revised_draft = (
                        revised_result.get("itinerary")
                        or revised_result.get("draft_response")
                        or revised_result.get("approval_request")
                        or revised_result.get("message")
                    )

                    if revised_draft:

                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": str(
                                    revised_draft
                                ),
                            }
                        )

                    st.success(
                        "Revision requested. The updated plan is ready for review."
                    )

                    st.rerun()

                except Exception as exc:

                    st.error(
                        f"Could not request revision: {exc}"
                    )


    # --------------------------------------------------------
    # Final response
    # --------------------------------------------------------

    final_response = result.get(
        "final_response"
    )

    if final_response:

        st.divider()

        st.markdown(
            "## ✨ Final Travel Plan"
        )

        st.success(
            "Your travel plan has been finalized."
        )

        st.markdown(
            final_response
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        TripMate AI · LangGraph Multi-Agent Travel Planner ·
        Supervisor + Guardrails + Human-in-the-Loop
    </div>
    """,
    unsafe_allow_html=True,
)