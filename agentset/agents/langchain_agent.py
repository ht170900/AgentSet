"""
LangChain Agent Runner
----------------------
Runs a ReAct agent with the tools selected by the user.
Supports: web_search, calculator, wikipedia, python_repl
"""

from typing import List
from schemas.models import LangChainRequest, AgentResponse, LangChainTool
from agents.llm_factory import get_langchain_llm


def _build_tools(tool_names: List[LangChainTool]):
    """Instantiate LangChain tools by name."""
    from langchain.tools import WikipediaQueryRun, Tool
    from langchain_community.utilities import WikipediaAPIWrapper
    from langchain_community.tools import DuckDuckGoSearchRun
    from langchain_experimental.tools import PythonREPLTool

    tools = []

    for name in tool_names:
        if name == LangChainTool.web_search:
            tools.append(DuckDuckGoSearchRun(name="web_search"))

        elif name == LangChainTool.wikipedia:
            tools.append(
                WikipediaQueryRun(
                    name="wikipedia",
                    api_wrapper=WikipediaAPIWrapper(top_k_results=2),
                )
            )

        elif name == LangChainTool.calculator:
            from langchain.tools import tool

            @tool
            def calculator(expression: str) -> str:
                """Evaluate a mathematical expression. Input must be a valid Python math expression."""
                try:
                    result = eval(expression, {"__builtins__": {}}, {})
                    return str(result)
                except Exception as e:
                    return f"Error: {e}"

            tools.append(calculator)

        elif name == LangChainTool.python_repl:
            tools.append(PythonREPLTool())

    return tools


def run_langchain_agent(request: LangChainRequest) -> AgentResponse:
    try:
        from langchain.agents import AgentExecutor, create_react_agent
        from langchain import hub

        llm = get_langchain_llm(request.llm_provider, request.api_key)
        tools = _build_tools(request.tools)

        # Pull standard ReAct prompt from LangChain Hub
        prompt = hub.pull("hwchase17/react")

        agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)

        executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            max_iterations=request.max_iterations,
            return_intermediate_steps=True,
            handle_parsing_errors=True,
        )

        result = executor.invoke({"input": request.task})

        # Extract intermediate steps for transparency
        steps = []
        for action, observation in result.get("intermediate_steps", []):
            steps.append(f"🔧 Tool: {action.tool} | Input: {action.tool_input}")
            steps.append(f"📋 Result: {str(observation)[:300]}")

        return AgentResponse(
            success=True,
            framework="langchain",
            output=result.get("output", ""),
            steps=steps,
        )

    except Exception as e:
        return AgentResponse(
            success=False,
            framework="langchain",
            output=None,
            error=str(e),
        )
