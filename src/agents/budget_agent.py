from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from src.schemas.travel_state import TravelState
from src.config import llm
from src.prompts.budget_prompt import budget_prompt


def budget_agent(state: TravelState):

    prompt = budget_prompt.format(
        user_query=state.get("user_query", ""),
        trip_constraints=state.get("trip_constraints", {}),
        flight_results=state.get("flight_results", ""),
        hotel_results=state.get("hotel_results", ""),
        weather_results=state.get("weather_results", ""),
    )

    response = llm.invoke(
        [
            SystemMessage(
                content="You are a practical travel budget analyst."
            ),
            HumanMessage(content=prompt),
        ]
    )

    return {
        "budget_results": response.content,
        "messages": [
            AIMessage(content="Budget assessment generated.")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }

