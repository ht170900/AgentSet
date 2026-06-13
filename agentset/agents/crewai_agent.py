"""
CrewAI Multi-Agent Runner
-------------------------
Dynamically builds a Crew from user-defined agents and tasks.
Each agent can have its own tools. Tasks are assigned to agents by role.
"""

from schemas.models import CrewAIRequest, AgentResponse
from agents.llm_factory import get_langchain_llm
from agents.langchain_agent import _build_tools


def run_crewai_agent(request: CrewAIRequest) -> AgentResponse:
    try:
        from crewai import Agent, Task, Crew, Process

        llm = get_langchain_llm(request.llm_provider, request.api_key)

        # Build agents dict keyed by role for task assignment
        crew_agents = {}
        for agent_def in request.agents:
            tools = _build_tools(agent_def.tools) if agent_def.tools else []

            crew_agents[agent_def.role] = Agent(
                role=agent_def.role,
                goal=agent_def.goal,
                backstory=agent_def.backstory,
                tools=tools,
                llm=llm,
                verbose=request.verbose,
                allow_delegation=False,  # Keep it simple; enable for advanced use
            )

        # Build tasks — assign to matching agent by role
        crew_tasks = []
        for task_def in request.tasks:
            assigned_agent = crew_agents.get(task_def.agent_role)
            if not assigned_agent:
                return AgentResponse(
                    success=False,
                    framework="crewai",
                    output=None,
                    error=f"No agent found with role '{task_def.agent_role}'. "
                          f"Available roles: {list(crew_agents.keys())}",
                )

            crew_tasks.append(
                Task(
                    description=task_def.description,
                    agent=assigned_agent,
                    expected_output=task_def.expected_output,
                )
            )

        crew = Crew(
            agents=list(crew_agents.values()),
            tasks=crew_tasks,
            process=Process.sequential,   # Tasks run in order
            verbose=request.verbose,
        )

        result = crew.kickoff()

        # CrewAI returns a CrewOutput object
        output_text = str(result)

        # Build step-by-step summary for transparency
        steps = []
        for i, task in enumerate(request.tasks):
            steps.append(
                f"📌 Task {i+1} [{task.agent_role}]: {task.description[:100]}"
            )

        return AgentResponse(
            success=True,
            framework="crewai",
            output=output_text,
            steps=steps,
        )

    except Exception as e:
        return AgentResponse(
            success=False,
            framework="crewai",
            output=None,
            error=str(e),
        )
