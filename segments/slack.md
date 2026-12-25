---
title: Slack
tools:
  - mcp__plugin_slack_slack__slack_read_user_profile
  - mcp__plugin_slack_slack__slack_search_public_and_private
  - mcp__plugin_slack_slack__slack_list_user_channels
  - mcp__plugin_slack_slack__slack_search_channels
  - mcp__plugin_slack_slack__slack_read_channel
  - mcp__plugin_slack_slack__slack_read_thread
---
Report what happened on Slack during the window that the listener needs to know or answer.

1. Call slack_read_user_profile with no user_id to get the listener's Slack user id.
2. Run these searches with slack_search_public_and_private. Pass the window start as `after` and sort by timestamp:
   - messages that mention the listener,
   - direct and group messages to the listener (channel_types "im,mpim"),
   - threads the listener took part in (filters "with:<@USER_ID> is:thread"),
   - activity in each channel in settings.channels (filters "in:#channel-name").
3. Read the thread behind each important hit with slack_read_thread, so you report where the discussion ended, not only its first message.

Skip bot noise, greetings, and the listener's own messages that need no follow-up. Mark every question or request that waits on the listener as an action item. Link each item with its message permalink.
