# Gmail and Calendar for the daily podcast

Use this guide to add your inbox and today's meetings to the `work` episode with the `google-multi-account` plugin. It is optional. The podcast runs without it.

## Before you start

- The plugin ships with shared OAuth credentials, so you do not need a Google Cloud project.
- Those credentials belong to the plugin author's app, not to your employer. The plugin also asks for broad scopes: `gmail.modify`, `gmail.compose`, full `calendar` and full `drive`. Check that your employer allows this before you connect a work account.
- If the Workspace admins block third-party apps, Google refuses the consent in step 2. Only IT can unblock it.

## 1. Install the server

Run `/google-multi-account:setup` in Claude Code. It copies the server to `~/.google-multi-mcp/`, runs `npm install` and checks every module.

Skip the step that edits `claude_desktop_config.json`. That file is for Claude Desktop. Claude Code already registers the server through the plugin.

## 2. Connect your account

```bash
cd ~/.google-multi-mcp/server && source ~/.nvm/nvm.sh && node scripts/setup-tokens.js
```

1. Enter the label `work`.
2. Sign in with your work account in the browser that opens.
3. If Google shows "This app isn't verified", click Advanced, then Go to the app.
4. Allow every requested scope. The podcast only calls the read tools listed in step 4.

The tokens go to `~/.google-multi-mcp/config.json`. Never commit or share that file.

## 3. Check the connection

1. In Claude Code, run `/mcp` and reconnect `google-multi`. It must show as connected.
2. Check headless access from a scratch folder:

```bash
mkdir -p /tmp/gcheck && cd /tmp/gcheck && claude -p "List my calendar events for today on account work. Titles and times only." \
  --allowedTools "mcp__plugin_google-multi-account_google-multi__list_calendar_events"
```

If it fails with an unknown tool, run `/mcp` in Claude Code, read the server's real tool prefix and use that instead.

## 4. Add the segments to the podcast

Allow only read tools in the segment registry. Never allow `send_email`, `create_email_draft`, `label_email`, any `*_calendar_event` write, or any `drive_*` tool.

| Segment | Allowed tools (prefix `mcp__plugin_google-multi-account_google-multi__`) | Content |
| --- | --- | --- |
| `mail` | `search_emails`, `get_email_thread` | Unread or important mail in the lookback window, with replies you owe. Skip newsletters and automated notifications. |
| `calendar` | `list_calendar_events` | Today's meetings with prep notes, linked to related Slack, Jira or Gerrit items from the other briefs. |

Then put both segments in the `work` mode in `profile.yaml`, `calendar` first. Run one episode with `--force` to check them:

```bash
uv run podcast.py run --mode work --segments calendar,mail --force
```

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `CONNECTION_CLOSED` in `/mcp` | `~/.google-multi-mcp/` is missing or has no account. Redo steps 1 and 2. |
| Auth error after a few days | The token expired. Run `/google-multi-account:reauth`. |
| Consent refused for a work account | Workspace policy blocks the app. Ask IT, or leave mail and calendar out. |
| Tools connect but calls fail | Look at `/mcp` for the server's error, then run `/google-multi-account:reauth`. |
