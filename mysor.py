import os
import time
import requests
from ddgs import DDGS
from dotenv import load_dotenv
from rich.console import Console
from langchain_core.messages import trim_messages
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
console = Console()
ANILIST_URL = "https://" + "graphql.anilist.co"
REDDIT_BASE = "https://www." + "reddit.com"
HEADERS = {"User-Agent": "python:anime-research-agent:v2.0 (by /u/dev_student)"}

@tool
def get_anime_episodes(anime_name: str, start_ep: int = 1, end_ep: int = 30) -> str:
    """Fetches main TV anime episodes range and duration from AniList in chunks of 30 with a 10s cooldown."""
    query = """query ($search: String) {Media (search: $search, type: ANIME, format: TV, sort: POPULARITY_DESC) {title { romaji english } episodes duration nextAiringEpisode { episode } streamingEpisodes { title }}}"""
    with console.status(f"[cyan]Searching {anime_name}...[/cyan]"):
        r = requests.post(ANILIST_URL, json={"query": query, "variables": {"search": anime_name}}, timeout=10)
        media = r.json().get("data", {}).get("Media")
    if not media:
        return "Anime not found."
    title = media["title"].get("english") or media["title"].get("romaji")
    duration = media.get("duration") or 24
    total_eps = media.get("episodes")
    if not total_eps and media.get("nextAiringEpisode"):
        total_eps = media["nextAiringEpisode"]["episode"] - 1
    if not total_eps:
        total_eps = 100
    real_titles = {}
    for ep in media.get("streamingEpisodes", []):
        t = ep.get("title", "")
        if "Episode " in t:
            try:
                num = int(t.split("Episode ")[1].split(" ")[0].strip(":-"))
                real_titles[num] = t
            except ValueError:
                pass
    end_ep = min(end_ep, total_eps)
    lines = [f"{real_titles.get(num, f'Episode {num}')} | {duration} min | [FILL: 1-sentence plot summary]" for num in range(start_ep, end_ep + 1)]
    ct = []
    chunk_size = 30
    for i in range(0, len(lines), chunk_size):
        chunk = lines[i:i + chunk_size]
        ct.extend(chunk)
        with console.status("[yellow]Time stop 10s...[/yellow]"):
            time.sleep(10)
    return f"Anime: {title} (Total: {total_eps}). Showing {start_ep}-{end_ep}:\n" + "\n".join(ct)

@tool
def get_episode_comments(anime_name: str, episode_number: int) -> str:
    """Fetches 1-2 real user comments from r/anime or MyAnimeList for a specific episode."""
    with console.status("[yellow]Time stop 5s before fetching comments...[/yellow]"):
        time.sleep(5)
    with console.status(f"[cyan]Searching comments for {anime_name} Ep {episode_number}...[/cyan]"):
        try:
            search_url = REDDIT_BASE + "/r/anime/search.json"
            params = {"q": f"{anime_name} Episode {episode_number} discussion", "restrict_sr": "on", "limit": 1, "sort": "relevance"}
            r = requests.get(search_url, headers=HEADERS, params=params, timeout=10)
            posts = r.json().get("data", {}).get("children", [])
            if posts:
                permalink = posts[0]["data"]["permalink"]
                post_r = requests.get(REDDIT_BASE + permalink + ".json", headers=HEADERS, timeout=10)
                raw_comments = post_r.json()[1]["data"]["children"]
                comments = [c["data"]["body"][:400] for c in raw_comments if c.get("kind") == "t1" and len(c["data"]["body"]) > 20][:2]
                if comments:
                    return "\n---\n".join(comments)
        except Exception:
            pass
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(f'site:myanimelist.net/forum "{anime_name}" "Episode {episode_number}"', max_results=2))
            if results:
                return "\n---\n".join([res["body"][:400] for res in results])
        except Exception:
            pass
    return "No verified user comments found for this episode."

def trim_history(state):
    trimmed = trim_messages(state["messages"], strategy="last", token_counter=len, max_tokens=10, start_on="human", include_system=True, allow_partial=False)
    return {"llm_input_messages": trimmed}

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
memory = InMemorySaver()
tools = [get_anime_episodes, get_episode_comments]
prompt = (
    "You are an anime research assistant. "
    "1) When asked for episodes, call get_anime_episodes (default 1 to 30, or user range). Replace every [FILL: ...] tag with the real episode title (if missing) and a sharp 1-sentence plot summary. Format every line strictly as: Episode X - Title | Duration | Summary. "
    "2) When asked for comments, call get_episode_comments and show the 1-2 user comments clearly. If none found, say so honestly without inventing anything."
)
agent = create_react_agent(model=llm, tools=tools, checkpointer=memory, prompt=prompt, pre_model_hook=trim_history)
config = {"configurable": {"thread_id": "anime_agent_v2"}}

console.print("[bold magenta]Anime Agent v2 Ready! Type 'ex' to exit.[/bold magenta]")
while True:
    u = input("\nU: ")
    if u.lower() in ["ex", "exit"]:
        break
    response = agent.invoke({"messages": [("user", u)]}, config=config)
    console.print(f"\n[bold green]AI:[/bold green]\n{response['messages'][-1].content}")
