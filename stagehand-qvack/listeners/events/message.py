from logging import Logger

from slack_bolt import BoltContext, Say, SayStream, SetStatus
from slack_sdk import WebClient

from agent import AgentDeps, run_agent
from listeners.events.loading_messages import pick_loading_messages
from thread_context import conversation_store


def handle_message(
    client: WebClient,
    context: BoltContext,
    event: dict,
    logger: Logger,
    say: Say,
    say_stream: SayStream,
    set_status: SetStatus,
):
    """Handle direct messages to the agent.

    In channels the agent answers only when mentioned, which app_mentioned handles.
    """
    if event.get("subtype") or event.get("bot_id"):
        return
    if event.get("channel_type") != "im":
        return

    try:
        channel_id = context.channel_id
        thread_ts = event.get("thread_ts") or event["ts"]
        conversation = conversation_store.get(channel_id, thread_ts)

        set_status(status="Tänker...", loading_messages=pick_loading_messages())

        deps = AgentDeps(
            client=client,
            user_id=context.user_id,
            channel_id=channel_id,
            thread_ts=thread_ts,
            message_ts=event["ts"],
            user_token=context.user_token,
        )
        result = run_agent(
            event.get("text", ""),
            deps,
            message_history=conversation.messages if conversation else None,
        )

        streamer = say_stream()
        streamer.append(markdown_text=result.output)
        streamer.stop()

        conversation_store.set(
            channel_id, thread_ts, result.all_messages(), last_seen_ts=event["ts"]
        )

    except Exception as e:
        logger.exception("Failed to handle message")
        say(
            text=f":warning: Något gick fel! ({e})",
            thread_ts=event.get("thread_ts") or event.get("ts"),
        )
