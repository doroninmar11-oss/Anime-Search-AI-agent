Anime Research AI Agent

"Every great journey begins with the first line of code, written at fifteen out of pure curiosity."

Author's Preface

Hey, reader. If you've opened this repository, you're probably curious about how to make an artificial intelligence do more than just chat—how to make it autonomously browse the web, fetch the data you need, and not crash halfway through.
This project is my second step into the world of autonomous AI agents (following my first experiment with Wikipedia scraping). I'm 15 years old, passionate about Python and C++, and I wanted to build a tool that combines a love for anime with real engineering architecture. That's how this agent was born: it can find episode lists for any title, split them into manageable chunks, take pauses so it doesn't anger the servers, and even peek into viewer discussions.
Important Author's Note: The agent is a bit dim-witted, so it makes mistakes constantly. You need to give it a second or even a third chance. Please don't be mean to my slightly dumb friend—it's trying its best.

What This Program Is About (Chapters Under the Hood)

• Chapter 1. Search and Pagination (AniList GraphQL API): The agent finds the requested series on its own, calculates its duration, and outputs episodes in batches of 30, adding a brief plot summary to each one.
• Chapter 2. The Voice of the Viewers (Reddit & DuckDuckGo): The second tool peeks into discussions for a specific episode and pulls out a couple of genuine comments from real people.
• Chapter 3. Overload Protection (time_stop and trim_messages): To keep the program from getting banned for making too many requests and to prevent it from choking on memory overflow during long conversations, smart pauses and automatic old-history trimming are built right into the code.
• Chapter 4. Console Aesthetics (rich): No boring black-and-white text—status updates and responses are styled using the rich library.

Tech Stack

• Language: Python 3.10+
• Agent Architecture: LangGraph (create_react_agent) & LangChain
• Brain: OpenAI API (gpt-4o-mini)
• Data Sources: AniList GraphQL API, Reddit JSON, DuckDuckGo (ddgs)
• Interface: Rich Console

How to Run It Locally

1. Install the required libraries:bash
pip install langgraph langchain-core langchain-openai python-dotenv rich requests ddgs
2. Create a .env file in the script's directory and add your OpenAI key:env
OPENAI_API_KEY=your_key_here
3. Run the agent:bash
python mysor.py
