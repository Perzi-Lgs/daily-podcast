---
title: Jira
tools:
  - mcp__plugin_atlassian_atlassian__getAccessibleAtlassianResources
  - mcp__plugin_atlassian_atlassian__atlassianUserInfo
  - mcp__plugin_atlassian_atlassian__searchJiraIssuesUsingJql
  - mcp__plugin_atlassian_atlassian__getJiraIssue
  - mcp__plugin_atlassian_atlassian__listJiraIssueComments
---
Report what changed during the window on the listener's Jira tickets and in the team's open sprint.

1. Get the cloudId with getAccessibleAtlassianResources.
2. Search with searchJiraIssuesUsingJql. Add `project not in (...)` with every project in settings.exclude_projects to each query. Use the window start as `"yyyy-MM-dd HH:mm"` in the `updated >=` clause:
   - `(assignee = currentUser() OR reporter = currentUser() OR watcher = currentUser()) AND updated >= "<start>"`
   - for each project in settings.projects, `project = <KEY> AND sprint in openSprints() AND updated >= "<start>"`
3. For each ticket that matters, read the comments added in the window with listJiraIssueComments.

Report status changes, comments addressed to the listener, tickets added to or removed from the sprint, blockers, and tickets that wait on the listener. Name each ticket by its key and title, and link it.
