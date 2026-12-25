---
title: Company news
tools:
  - mcp__plugin_atlassian_atlassian__getAccessibleAtlassianResources
  - mcp__plugin_atlassian_atlassian__searchConfluence
  - mcp__plugin_atlassian_atlassian__getConfluenceContent
  - mcp__plugin_slack_slack__slack_search_channels
  - mcp__plugin_slack_slack__slack_read_channel
  - mcp__plugin_slack_slack__slack_read_thread
---
Report company and organization news from the window: announcements, organization changes, product launches, incidents with wide impact, and events.

1. Read each Slack channel in settings.slack_channels for the window. Find the channel id with slack_search_channels, then call slack_read_channel with the window start as `oldest`.
2. Get the cloudId with getAccessibleAtlassianResources. Search Confluence with searchConfluence for blog posts created in the window, such as `type = blogpost AND created >= "yyyy-MM-dd" ORDER BY created DESC`. Restrict to the spaces in settings.confluence_spaces when that list is not empty.

Skip routine chatter. For each item, say what changed and who it affects.
