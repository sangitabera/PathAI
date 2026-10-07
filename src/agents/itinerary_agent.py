from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from src.schemas.travel_state import TravelState
from src.config import llm
from src.prompts.itinary_agent_prompt import ITINERARY_PROMPT


def itinerary_agent(state: TravelState):

    prompt = ITINERARY_PROMPT.format(
        user_query=state.get("user_query", ""),
        trip_constraints=state.get("trip_constraints", {}),
        flight_results=state.get("flight_results", ""),
        hotel_results=state.get("hotel_results", ""),
        weather_results=state.get("weather_results", ""),
        budget_results=state.get("budget_results", ""),
    )

    response = llm.invoke(
        [
            SystemMessage(
                content="You are an expert travel itinerary planner."
            ),
            HumanMessage(
                content=prompt
            ),
        ]
    )

    approval_request = (
        "Please review the generated draft itinerary. Approve it to create "
        "the final polished plan, or provide feedback for revision."
    )

    return {
        "itinerary": response.content,
        "approval_request": approval_request,
        "messages": [
            AIMessage(
                content="Draft itinerary created for human review."
            )
        ],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }
