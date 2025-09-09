from agents.agent import (
    agent,
    get_mcp_tool,
)
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from states.state import AgentState

# Define a new graph
async def question_answering_stategraph():
    workflow = StateGraph(AgentState)
    tools = await get_mcp_tool()
    # Define the nodes we will cycle between
    workflow.add_node("agent", agent)  # agent
    workflow.add_node("tools", ToolNode(tools))


    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges(
        "agent",
        # If the latest message requires a tool, route to tools
        # Otherwise, provide a direct response
        tools_condition,
    )   

    workflow.add_edge("tools", "agent")


    # Compile
    graph = workflow.compile()
    return graph

async def question_answer_pipeline(inputs):
    """
    Runs the question answering stategraph with the provided inputs.
    
    Args:
        inputs (dict): A dictionary containing the initial messages and other necessary inputs.
            inputs = {
        "messages": [
            ("user", "How to configure a quiz for completion in the standard"),
        ]
    }
    Returns:
        The final state of the graph after processing the inputs.
    """
    graph = await question_answering_stategraph()
    return await graph.ainvoke(inputs)

