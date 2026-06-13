"""
AutoGen Multi-Agent Runner
--------------------------
Builds a group of AutoGen agents and runs a multi-turn conversation.
One agent acts as the UserProxy (initiator), others are AssistantAgents.
Conversation terminates when max_turns is reached or agents say TERMINATE.
"""

from schemas.models import AutoGenRequest, AgentResponse
from agents.llm_factory import get_autogen_llm_config


def run_autogen_agent(request: AutoGenRequest) -> AgentResponse:
    try:
        import autogen

        llm_config = get_autogen_llm_config(request.llm_provider, request.api_key)

        # Validate: exactly one human proxy required
        proxy_agents = [a for a in request.agents if a.is_human_proxy]
        if len(proxy_agents) != 1:
            return AgentResponse(
                success=False,
                framework="autogen",
                output=None,
                error="Exactly one agent must have is_human_proxy=True to initiate the conversation.",
            )

        # Capture conversation messages
        conversation_log = []

        def message_logger(message):
            conversation_log.append(message)

        # Build agents
        built_agents = {}
        human_proxy = None

        for agent_def in request.agents:
            if agent_def.is_human_proxy:
                human_proxy = autogen.UserProxyAgent(
                    name=agent_def.name,
                    system_message=agent_def.system_message,
                    human_input_mode="NEVER",   # Fully autonomous — no CLI prompts
                    max_consecutive_auto_reply=request.max_turns,
                    is_termination_msg=lambda x: "TERMINATE" in x.get("content", ""),
                    code_execution_config=False,  # Disable for safety in web context
                )
                built_agents[agent_def.name] = human_proxy
            else:
                assistant = autogen.AssistantAgent(
                    name=agent_def.name,
                    system_message=agent_def.system_message
                    + "\nWhen the task is complete, end your message with TERMINATE.",
                    llm_config=llm_config,
                )
                built_agents[agent_def.name] = assistant

        assistant_agents = [a for name, a in built_agents.items() if name != human_proxy.name]

        # Single assistant → direct chat
        # Multiple assistants → group chat
        if len(assistant_agents) == 1:
            human_proxy.initiate_chat(
                assistant_agents[0],
                message=request.initial_message,
                max_turns=request.max_turns,
            )
            chat_history = human_proxy.chat_messages[assistant_agents[0]]

        else:
            group_chat = autogen.GroupChat(
                agents=list(built_agents.values()),
                messages=[],
                max_round=request.max_turns,
                speaker_selection_method="round_robin",
            )
            manager = autogen.GroupChatManager(
                groupchat=group_chat,
                llm_config=llm_config,
            )
            human_proxy.initiate_chat(
                manager,
                message=request.initial_message,
            )
            chat_history = group_chat.messages

        # Format output
        steps = []
        final_output = ""
        for msg in chat_history:
            speaker = msg.get("name", msg.get("role", "unknown"))
            content = msg.get("content", "")
            if content:
                steps.append(f"💬 {speaker}: {content[:400]}")
                final_output = content  # Last message = final output

        # Strip TERMINATE from final output
        final_output = final_output.replace("TERMINATE", "").strip()

        return AgentResponse(
            success=True,
            framework="autogen",
            output=final_output,
            steps=steps,
        )

    except Exception as e:
        return AgentResponse(
            success=False,
            framework="autogen",
            output=None,
            error=str(e),
        )
