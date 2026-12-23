from langgraph.graph import START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from genai.graph_state import GraphState, ExtractionState
from genai.common_nodes.parallel_sender import parallel_sender_node
from genai.agents.ocr_agent.agent import ocr_agent
from genai.agents.classification_agent.agent import classification_agent
from genai.agents.extraction_agent.agent import extraction_agent

def _sub_graph() -> CompiledStateGraph:
    graph: StateGraph = StateGraph(ExtractionState)

    graph.add_node(node="ocr_agent", action=ocr_agent, destinations=("classification_agent",))  # type: ignore
    graph.add_node(node="classification_agent", action=classification_agent, destinations=("extraction_agent",))  # type: ignore
    graph.add_node(node="extraction_agent", action=extraction_agent)  # type: ignore

    graph.add_edge(START, "ocr_agent")

    return graph.compile(name="extraction_subgraph")


def compile() -> CompiledStateGraph:
    graph: StateGraph = StateGraph(GraphState)

    graph.add_node(node="extraction_subgraph", action=_sub_graph())  # type: ignore

    graph.add_conditional_edges(START, path=parallel_sender_node, path_map=["extraction_subgraph"])

    return graph.compile(name="content_extractor")