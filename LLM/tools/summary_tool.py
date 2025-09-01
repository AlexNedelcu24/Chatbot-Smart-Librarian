"""
A simple local function tool that returns a full English summary
for an exact English book title. We also export its tool schema
for OpenAI function calling.
"""

from typing import Dict

book_summaries_dict: Dict[str, str] = {
    "The Hobbit": (
        "Bilbo Baggins, a comfortable and unadventurous hobbit, embarks on a journey with "
        "a company of dwarves to reclaim the treasure stolen by the dragon Smaug. "
        "Along the way, Bilbo discovers courage, cleverness, and a mysterious ring that changes his destiny. "
        "The story is filled with fantastic creatures, unexpected friendships, and tense moments. "
        "It is a meditation on coming of age, taking risks, and returning home with new values."
    ),
    "1984": (
        "George Orwell's novel describes a dystopian society under the total control of the state. "
        "People are constantly watched by 'Big Brother', and free thought is considered a crime. "
        "Winston Smith tries to resist the oppressive system and search for the truth. "
        "The book explores freedom, ideological manipulation, and the erosion of intimacy. "
        "It is a warning about totalitarianism and the rewriting of reality."
    ),
    "Pride and Prejudice": (
        "Elizabeth Bennet navigates between social pressures and her conflicting feelings for Mr. Darcy. "
        "Misunderstandings, pride, and prejudices are gradually dismantled, leaving room for emotional growth. "
        "It is a comedy of manners about class, family, and love that transcends appearances."
    ),
    "To Kill a Mockingbird": (
        "Through the eyes of Scout Finch, a small southern town faces racism and injustice, "
        "while her father, Atticus, defends a black man wrongly accused. "
        "The book emphasizes empathy, moral courage, and the formation of conscience."
    ),
    "Foundation": (
        "Hari Seldon predicts the fall of the Galactic Empire through the science of collective psychology. "
        "He creates the Foundation, a bastion of knowledge meant to shorten the dark age. "
        "The plot follows historical crises, political games, and the power of scientific ideas."
    ),
    "Dune": (
        "On the desert planet Arrakis, Paul Atreides is caught in noble conspiracies around the spice melange. "
        "He embraces a messianic destiny that intertwines ecology, religion, and politics. "
        "An epic about power, prophecy, and survival in a hostile environment."
    ),
    "The Handmaid's Tale": (
        "In Gilead, a totalitarian theocracy, fertile women are forced into reproductive servitude. "
        "Offred tells the story of her struggle for identity, small acts of resistance, and hope for liberation. "
        "A meditation on control over the body, freedom, and memory."
    ),
    "Mistborn: The Final Empire": (
        "Under an immortal tyrant, a crew with allomantic powers plots to overthrow the Final Empire. "
        "Vin learns to use her abilities and finds a chosen family. "
        "Themes: rebellion, trust, and hope against oppression."
    ),
    "The Name of the Wind": (
        "Kvothe recounts his life: a tragic childhood, entering the University, music and magic. "
        "He searches for the truth about the Chandrian while building his own legend. "
        "A reflection on identity, talent, and the price of knowledge."
    ),
    "Educated": (
        "Tara Westover's memoir about growing up in an isolationist family without formal schooling, "
        "then her difficult journey to university education and personal emancipation. "
        "A story about resilience, loyalty, and redefining the self."
    ),
}


def get_summary_by_title(title: str) -> str:
    """Return a full English summary for an exact English book title."""
    return book_summaries_dict.get(title, "I do not have a local summary for this title.")


def get_tool_schema() -> dict:
    """JSON schema for OpenAI function calling."""
    return {
        "type": "function",
        "function": {
            "name": "get_summary_by_title",
            "description": "Return the full English summary for an exact English book title.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Exact English title of the book"}
                },
                "required": ["title"],
            },
        },
    }
