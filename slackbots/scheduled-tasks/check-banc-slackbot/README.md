# Check that the BANC bot answers on Slack

Once a day, `check_slackbot.py` sends the bot the direct message
`health check` and waits for its answer. If the bot fails twice, a Claude agent follows
[TROUBLESHOOTING.md](TROUBLESHOOTING.md) over ssh, and then the check runs again
to see whether the bot really recovered.

It runs with the
[scheduled-tasks skill](https://github.com/jasper-tms/shell-configs/tree/main/claude/skills/scheduled-tasks).
This shows that the bot receives and answers messages, not that it can reach
CAVE.

## Setup

The check needs a Slack token of a real user. The bot ignores messages posted
through Slack apps, but makes an exception for the exact text `health check`. Make a separate Slack app for it rather than adding to the bot's own app,
because a bot also ignores what its own app posts:

1. At https://api.slack.com/apps, create an app from scratch in the bot's
   workspace.
2. In Features > OAuth & Permissions > Scopes > **User** Token Scopes, add
   `chat:write` and `im:history`.
3. Install the app to the workspace and copy the User OAuth Token (`xoxp-...`).
4. Open your direct messages with the bot in a web browser and copy the
   conversation's ID, the last part of the address (`D...`).

Then create `~/.local/state/scheduled-tasks/tasks/check-banc-slackbot/settings.toml`,
readable only by you:

```toml
slack_user_token = 'xoxp-...'
conversation_id = 'D...'
# Given to the troubleshooting agent
server_notes = '''
How to connect to the server, how to recognize the bot's process, where its
output is, and the command that restarts it.
'''
```

Test it with `run_task.py --test check-banc-slackbot --check-only`, which never
launches the agent.
