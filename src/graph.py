import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from src import config
from src.agents.critic import critic, route_after_critic
from src.agents.gap_analyzer import gap_analyzer
from src.agents.human_review import human_review, route_after_review
from src.agents.jd_analyzer import jd_analyzer
from src.agents.researcher import researcher
from src.agents.resume_parser import resume_parser
from src.agents.save import save
from src.agents.writer import writer
from src.state import State


def build_graph(checkpointer=None):
    g = StateGraph(State)
    for node in (resume_parser, jd_analyzer, gap_analyzer, researcher,
                 writer, critic, human_review, save):
        g.add_node(node.__name__, node)

    g.add_edge(START, "resume_parser")
    g.add_edge(START, "jd_analyzer")
    g.add_edge(["resume_parser", "jd_analyzer"], "gap_analyzer")
    g.add_edge("jd_analyzer", "researcher")
    g.add_edge(["gap_analyzer", "researcher"], "writer")
    g.add_edge("writer", "critic")
    g.add_conditional_edges("critic", route_after_critic, ["writer", "human_review"])
    g.add_conditional_edges("human_review", route_after_review, ["writer", "save"])
    g.add_edge("save", END)

    if checkpointer is None:
        checkpointer = SqliteSaver(sqlite3.connect(config.DB_PATH, check_same_thread=False))
    return g.compile(checkpointer=checkpointer)
