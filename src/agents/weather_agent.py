from langchain_core.messages import AIMessage

from src.schemas.travel_state import TravelState
from mcp_client import weather_mcp_search, forecast_mcp_search

import asyncio


def weather_agent(state: TravelState):

    trip_constraints = state.get("trip_constraints", {})
    city = trip_constraints.get("destination")

    if not city:
        return {
            "weather_results": (
                "Weather information could not be retrieved because "
                "the destination was not identified."
            ),
            "messages": [
                AIMessage(
                    content="Weather information unavailable."
                )
            ],
        }

    print(
        f">>> WEATHER AGENT: retrieving weather for {city}", flush=True,)

    try:
        weather_data = asyncio.run(weather_mcp_search(city))
        forecast_data = asyncio.run(forecast_mcp_search(city))

        weather_results = f"""
        Current Weather:
        {weather_data}

        Forecast:
        {forecast_data}
        """

    except Exception as exc:

        print(
            f"WEATHER AGENT MCP ERROR: "
            f"{type(exc).__name__}: {exc}",
            flush=True,
        )

        weather_results = (
            f"Live weather information for {city} "
            "is temporarily unavailable. "
            "Advise the traveler to verify the forecast "
            "before departure."
        )

    return {
        "weather_results": weather_results,
        "messages": [
            AIMessage(
                content="Weather information processed."
            )
        ],
    }