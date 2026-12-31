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

[task.toml](task.toml) says which keys and settings the check needs and how to
get them. Set them in `~/.config/scheduled-tasks/.env.check-banc-slackbot`.

The bot ignores messages posted through Slack apps, but makes an exception for
the exact text `health check`.

Test it with `run_task.py --test check-banc-slackbot --check-only`, which never
launches the agent.
