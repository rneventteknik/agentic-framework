from listeners.events.loading_messages import (
    LOADING_MESSAGES,
    SLACK_LOADING_MESSAGES_LIMIT,
    pick_loading_messages,
)


def test_picks_no_more_than_slack_allows():
    picked = pick_loading_messages()

    assert len(picked) == SLACK_LOADING_MESSAGES_LIMIT == 10
    assert len(set(picked)) == len(picked)
    assert set(picked) <= set(LOADING_MESSAGES)
