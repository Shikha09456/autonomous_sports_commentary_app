
from typing import TypedDict, Optional, Any


class SportsState(TypedDict, total=False):

    # User input
    user_query: str

    # Routing
    route: str

    # Match information
    match_id: str
    innings: int

    # Replay event
    event: dict

    # Database context
    match_context: dict

    # Agent outputs
    commentary: dict
    analysis: str
    answer: str

    # Final response
    response: str

    # Error handling
    error: Optional[str]
