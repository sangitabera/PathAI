from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from src.schemas.travel_state import TravelState
from src.config import llm
from src.prompts.final_response_agent_prompt import final_prompt


def final_agent(state: TravelState):

    prompt = final_prompt.format(
        user_query=state.get("user_query", ""),
        trip_constraints=state.get("trip_constraints", {}),
        flight_results=state.get("flight_results", ""),
        hotel_results=state.get("hotel_results", ""),
        weather_results=state.get("weather_results", ""),
        budget_results=state.get("budget_results", ""),
        itinerary=state.get("itinerary", ""),
        human_feedback=state.get("human_feedback", ""),
    )

    response = llm.invoke(
        [
            SystemMessage(content="You are the final travel planning assistant."),
            HumanMessage(content=prompt),
        ]
    )

    return {
        "final_response": response.content,
        "messages": [
            AIMessage(
                content=response.content
            )
        ],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }
