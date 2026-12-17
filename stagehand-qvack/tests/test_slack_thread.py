import logging
from unittest.mock import Mock

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from thread_context.slack_thread import (
    UserNames,
    build_prompt,
    format_unseen_thread_messages,
    replace_user_mentions,
    strip_mention,
)

BOT = "UBOT"

THREAD = [
    {"ts": "100.000001", "user": "ULUKAS", "text": "Vem kan ta emot SNNC imorgon?"},
    {"ts": "101.000001", "user": "UFILIP", "text": "Jag kan"},
    {
        "ts": "102.000001",
        "user": "UMARKUS",
        "text": f"<@{BOT}> hur jobbigt var det för <@UFILIP>?",
    },
    {"ts": "103.000001", "user": BOT, "text": "Vilken hyra menar du?"},
    {"ts": "104.000001", "user": "ULUKAS", "text": "Den från SNNC"},
    {"ts": "105.000001", "user": "UMARKUS", "text": f"<@{BOT}> den här"},
]

NAMES = {"ULUKAS": "Lukas", "UFILIP": "Filip", "UMARKUS": "Markus"}


def user_names():
    client = Mock(WebClient)
    client.users_info.side_effect = lambda user: {
        "user": {"profile": {"display_name": NAMES[user]}}
    }
    return UserNames(client, logging.getLogger(__name__))


def test_first_mention_reads_whole_thread_before_it():
    transcript = format_unseen_thread_messages(
        THREAD,
        after_ts=None,
        before_ts="102.000001",
        bot_user_id=BOT,
        include_own_messages=True,
        names=user_names(),
    )

    assert transcript == "Lukas: Vem kan ta emot SNNC imorgon?\nFilip: Jag kan"


def test_later_mention_reads_only_unseen_messages_from_others():
    transcript = format_unseen_thread_messages(
        THREAD,
        after_ts="102.000001",
        before_ts="105.000001",
        bot_user_id=BOT,
        include_own_messages=False,
        names=user_names(),
    )

    assert transcript == "Lukas: Den från SNNC"


def test_own_messages_are_labelled_when_included():
    transcript = format_unseen_thread_messages(
        THREAD,
        after_ts="102.000001",
        before_ts="105.000001",
        bot_user_id=BOT,
        include_own_messages=True,
        names=user_names(),
    )

    assert transcript.splitlines()[0] == "Du (Stagehand Qvack): Vilken hyra menar du?"


def test_strip_mention_keeps_other_mentions():
    text = strip_mention(f"<@{BOT}> hur jobbigt var det för <@UFILIP>?", BOT)

    assert (
        replace_user_mentions(text, user_names()) == "hur jobbigt var det för @Filip?"
    )


def test_mentions_with_labels_are_resolved():
    assert (
        replace_user_mentions("<@UFILIP|Filip (FN)> åker du?", user_names())
        == "@Filip åker du?"
    )


def test_unknown_user_falls_back_to_id():
    client = Mock(WebClient)
    client.users_info.side_effect = SlackApiError("missing_scope", {"ok": False})
    names = UserNames(client, logging.getLogger(__name__))

    assert names.name("UNOPE") == "UNOPE"


def test_prompt_without_thread_is_the_request():
    assert build_prompt("hej", "Markus", None) == "hej"


def test_prompt_with_thread_names_the_author():
    prompt = build_prompt("hej", "Markus", "Lukas: tja")

    assert "<thread>\nLukas: tja\n</thread>" in prompt
    assert prompt.endswith("Markus nämnde dig och skriver:\nhej")
