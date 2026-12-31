# Troubleshooting the BANC annotation bot

These are the instructions for the agent that `check_slackbot.py` launches when
the bot does not answer. The bot is `slackbots/annotation_bot.py`. It connects
out to Slack (Socket Mode), so it has no address or port of its own to test.

`~/bot-admin/README.md` on the server says how the bot runs there, where its log
is and how to restart it. The server also runs a similar bot, and other people
use it. Leave everything but this bot alone.

## What you may do

- Read anything on the server that helps to explain the failure, such as
  processes, logs, disk space and memory, but no tokens or passwords.
- Restart this bot, with the command in that README.

Do nothing else that changes the server, even if it would fix the bot. Do not
edit files, pull or reset the repository (it may hold uncommitted work), install
packages, touch other processes or reboot. Report what is needed instead, with
status `attention`.

## What its log means

- Healthy: the latest line about the Slack connection is `Starting to receive
  messages from a new connection`. An occasional disconnect or `BrokenPipeError`
  followed by that line is normal: the bot reconnected by itself.
- Stuck: `BrokenPipeError` keeps repeating, about every 10 seconds, with no new
  connection after it. The process is alive but receives no messages. This
  silenced the bots in December 2026, before they were changed to recover from it.
- Crashing: the bot keeps exiting and starting again. The error is printed just
  before each exit.
- Errors from CAVE, the annotation database, do not explain a missing answer to
  `health check`, which does not need CAVE while the bot is running. Short CAVE outages
  do not need a restart.

## Steps

1. Connect over ssh with `-o BatchMode=yes -o ConnectTimeout=15`, and read that
   README. If the server cannot be reached, try again after a few minutes, then
   report that and stop.
2. Find out what happened: read the end of the log, and check whether the bot's
   process is running and since when, when the server last booted, and whether
   the disk or memory is full.
3. If the bot was started within the last five minutes, by someone else or by
   itself after a crash, wait five minutes and look again before acting.
4. If it is not running, or is running but stuck, restart it, once. If it keeps
   crashing with the same error, a restart will not help: report the error.
5. After 60 seconds, check that exactly one copy of it is running and that its
   log shows a new connection. Count only this bot's `python3` process, not the
   `screen` and `bash` around it. With two copies, Slack may send each message to
   either one.
6. If it still does not work, find out why, but do not keep restarting it.

`check_slackbot.py` tests the bot on Slack again after you finish, so do not
send Slack messages yourself.

## Your report

Say what was wrong, the evidence, what you did, and what would prevent it from
happening again. Distinguish what you saw from what you suspect. Use status
`report` if a restart was all it needed, and `attention` if the user must do
something. Do not quote Slack users' messages or any tokens.
