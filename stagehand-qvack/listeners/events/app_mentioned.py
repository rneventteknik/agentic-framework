from logging import Logger

from slack_bolt import BoltContext, Say, SayStream, SetStatus
from slack_sdk import WebClient

from agent import AgentDeps, run_agent
from listeners.events.loading_messages import pick_loading_messages
from thread_context import conversation_store
from thread_context.slack_thread import (
    UserNames,
    build_prompt,
    fetch_thread_messages,
    format_unseen_thread_messages,
    replace_user_mentions,
    strip_mention,
)


def handle_app_mentioned(
    client: WebClient,
    context: BoltContext,
    event: dict,
    logger: Logger,
    say: Say,
    say_stream: SayStream,
    set_status: SetStatus,
):
    """Handle @mentions in channels, reading the thread the mention is in."""
    try:
        channel_id = context.channel_id
        thread_ts = event.get("thread_ts") or event["ts"]
        user_id = context.user_id
        names = UserNames(client, logger)

        request = replace_user_mentions(
            strip_mention(event.get("text", ""), context.bot_user_id), names
        )

        if not request:
            say(
                text="Hej där! Hur kan jag hjälpa dig? Fråga mig något och jag gör mitt bästa.",
                thread_ts=thread_ts,
            )
            return

        set_status(status="Tänker...", loading_messages=pick_loading_messages())

        conversation = conversation_store.get(channel_id, thread_ts)
        thread_transcript = None
        if event.get("thread_ts"):
            thread_transcript = format_unseen_thread_messages(
                fetch_thread_messages(client, channel_id, thread_ts),
                after_ts=conversation.last_seen_ts if conversation else None,
                before_ts=event["ts"],
                bot_user_id=context.bot_user_id,
                include_own_messages=conversation is None,
                names=names,
            )

        deps = AgentDeps(
            client=client,
            user_id=user_id,
            channel_id=channel_id,
            thread_ts=thread_ts,
            message_ts=event["ts"],
            user_token=context.user_token,
        )
        result = run_agent(
            build_prompt(request, names.name(user_id), thread_transcript),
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
        logger.exception("Failed to handle app mention")
        say(
            text=f":warning: Något gick fel! ({e})",
            thread_ts=event.get("thread_ts") or event["ts"],
        )
