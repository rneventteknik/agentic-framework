import logging
from unittest.mock import Mock, patch

from slack_bolt import BoltContext
from slack_sdk import WebClient

from listeners.events.message import handle_message


def call(event):
    say = Mock()
    with patch("listeners.events.message.run_agent") as run_agent:
        handle_message(
            client=Mock(WebClient),
            context=Mock(BoltContext, channel_id="C1", user_id="U1", user_token=None),
            event=event,
            logger=logging.getLogger(__name__),
            say=say,
            say_stream=Mock(),
            set_status=Mock(),
        )
    return run_agent


def test_ignores_channel_thread_replies():
    run_agent = call(
        {"channel_type": "channel", "ts": "2.0", "thread_ts": "1.0", "text": "hej"}
    )

    run_agent.assert_not_called()


def test_answers_direct_messages():
    run_agent = call({"channel_type": "im", "ts": "2.0", "text": "hej"})

    run_agent.assert_called_once()
