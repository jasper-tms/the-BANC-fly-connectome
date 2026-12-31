#!/usr/bin/env python3
"""
Check that the BANC annotation bot answers on Slack, and troubleshoot it if not.

Sends the bot the direct message 'health check' from a real user's account and
waits for its answer. If none comes, launches a Claude agent that investigates over ssh
and may restart the bot, then checks again. See the README.md next to this file.

This is a task for the scheduled-tasks skill
(https://github.com/jasper-tms/shell-configs/tree/main/claude/skills/scheduled-tasks),
whose `run_task.py` sets the environment variables used here. Those that this
machine must provide are described in task.toml.

With `--check-only`, never launch the agent.
"""

import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.parse
import urllib.request

BOT_NAME = 'BANC'
# Part of the bot's answer to 'health check'
EXPECTED_TEXT = 'I am live'
SECONDS_TO_WAIT_FOR_ANSWER = 90
SECONDS_BETWEEN_TRIES = 60

TASK_DIRECTORY = pathlib.Path(__file__).resolve().parent
REPORT_FILE = pathlib.Path(os.environ['TASK_REPORT_FILE'])


def call_slack(method: str, token: str, **arguments) -> dict:
    """
    Call a method of Slack's web API, raising an error if Slack refuses.

    Parameters
    ----------
    method : str
        Name of the method, such as 'chat.postMessage'.
    token : str
        The Slack token to authenticate with.
    **arguments
        The method's arguments.

    Returns
    -------
    dict
        Slack's response.
    """
    request = urllib.request.Request(
        f'https://slack.com/api/{method}',
        data=urllib.parse.urlencode(arguments).encode(),
        headers={'Authorization': f'Bearer {token}'})
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if not result['ok']:
        raise RuntimeError(f"Slack refused {method}: {result['error']}")
    return result


def find_problem() -> str | None:
    """
    Send the bot 'health check' and wait for its answer.

    Returns
    -------
    str or None
        What is wrong, or None if the bot answered as expected.
    """
    token = os.environ['SLACK_USER_TOKEN']
    channel = os.environ['SLACK_CONVERSATION_ID']
    sent = call_slack('chat.postMessage', token, channel=channel, text='health check')
    print('Sent "health check" at', sent['ts'])

    deadline = time.monotonic() + SECONDS_TO_WAIT_FOR_ANSWER
    while time.monotonic() < deadline:
        time.sleep(5)
        # The bot posts long answers in a thread and short ones outside it.
        messages = (
            call_slack('conversations.history', token, channel=channel,
                       oldest=sent['ts'])['messages']
            + call_slack('conversations.replies', token, channel=channel,
                         ts=sent['ts'])['messages'])
        answers = [message['text'] for message in messages
                   if message.get('user') != sent['message']['user']]
        if any(EXPECTED_TEXT in answer for answer in answers):
            return None
        if answers:
            return ('it gave an unexpected answer to "health check": '
                    + answers[0][:500])
    return ('it did not answer "health check" within '
            f'{SECONDS_TO_WAIT_FOR_ANSWER} seconds')


def write_report(status: str, headline: str, details: str = '') -> None:
    """
    Write this task's report for the daily email.

    Parameters
    ----------
    status : 'quiet', 'report' or 'attention'
        How much the report matters to the user.
    headline : str
        One line saying how it went.
    details : str
        The report itself.

    Returns
    -------
    None
    """
    REPORT_FILE.write_text(f'STATUS: {status}\nHEADLINE: {headline}\n\n{details}\n')


def main() -> None:
    """
    Check the bot, have an agent troubleshoot it if needed, and report.
    """
    # Try twice, so that a passing glitch does not cause a restart.
    problem = find_problem()
    if problem:
        print('First try:', problem)
        time.sleep(SECONDS_BETWEEN_TRIES)
        problem = find_problem()
    if not problem:
        write_report('quiet', f'The {BOT_NAME} bot answers on Slack')
        return
    print('Second try:', problem)
    if '--check-only' in sys.argv[1:]:
        write_report('attention', f'The {BOT_NAME} bot is not working', problem)
        return

    prompt = '\n\n'.join([
        f'The {BOT_NAME} annotation bot on Slack is not working: {problem}.',
        f"It runs on the server that you reach with `ssh {os.environ['BOT_SERVER']}`.",
        (TASK_DIRECTORY / 'TROUBLESHOOTING.md').read_text()])
    # The agent does not need to post on Slack.
    environment = {name: value for name, value in os.environ.items()
                   if name != 'SLACK_USER_TOKEN'}
    # Its output is only a log. A failed agent shows in the check that follows.
    agent = subprocess.run(
        [os.environ['RUN_HEADLESS_CLAUDE'], '--directory', TASK_DIRECTORY,
         '--attempts', '2'],
        input=prompt, text=True, env=environment)
    agent_report = REPORT_FILE.read_text() if REPORT_FILE.exists() else (
        f'The agent wrote no report (exit code {agent.returncode}).')

    # Do not take the agent's word for it.
    remaining_problem = find_problem()
    if remaining_problem:
        status = 'attention'
        headline = f'The {BOT_NAME} bot is down and could not be fixed'
    else:
        needs_user = agent_report.startswith('STATUS: attention')
        status = 'attention' if needs_user else 'report'
        headline = f'The {BOT_NAME} bot was down, but answers again'
    write_report(status, headline, '\n\n'.join([
        f'Before troubleshooting: {problem}.',
        f"After troubleshooting: {remaining_problem or 'it answers as expected'}.",
        "The agent's report:\n" + agent_report]))


if __name__ == '__main__':
    main()
