# notify: phone pings for the operator

`tools/notify.py` sends the operator one short plain-text message when the pipeline needs them, for example
`Task 014 needs you: stage 3.7 USER: paste the sandbox verifier file X`. It sends only the text the caller gives it,
cut to 300 characters, over HTTPS, and adds no task data. With no config it prints
`notify: no ~/.hg_notify.json, ping skipped` and exits 0, so a ping never breaks a run. It exits 1 only when the
config is broken or the send fails, and then prints the HTTP status, never a key.

    python3 tools/notify.py "Task 014 needs you: stage 3.7 USER: paste the sandbox verifier file X"
    python3 tools/notify.py --dry-run    # prints the provider and the redacted URL; sends nothing
    python3 tools/notify.py --test       # sends 'HarmonyGames pipeline: test ping'
    python3 tools/notify.py --self-test  # offline, against a local HTTP server on 127.0.0.1

From another tool: put `tools/` on `sys.path` and `from notify import notify`, then `notify("...")`, as
`tools/stage_gate.py` does. It returns True only when the provider accepted the message, and never raises.

## When the pipeline pings by itself

The stop hooks (`.cursor/hooks.json`, `.claude/settings.json`) run `stage_gate.py task --hook`. When the agent stops
and the gate's next check is the user's (a sandbox turn, a paste, a paid eval), the hook sends one ping naming that
check, for example `HarmonyGames (MCP-harmony games): needs you at 3.7: …`; when every stage passes, one more. Each
ping is sent once per check and set of task files (the key is kept in `task/qc/stage_gate.json`), so stopping again
does not repeat it. `HG_NOTIFY=off` turns the pings off; with no `~/.hg_notify.json` nothing is sent.

## Secrets: only in ~/.hg_notify.json

The provider and its keys live only in `~/.hg_notify.json` (or the path in `HG_NOTIFY_CONFIG`), outside the repo.
Never put a key, token, topic or phone number in the repo, a task file or a commit. Run
`chmod 600 ~/.hg_notify.json`; the tool warns while other users can read it. One provider per file:

| Provider | `~/.hg_notify.json` |
|---|---|
| CallMeBot WhatsApp | `{"provider": "callmebot_whatsapp", "phone": "+911234567890", "apikey": "123456"}` |
| CallMeBot Signal | `{"provider": "callmebot_signal", "phone": "+911234567890", "apikey": "123456"}` |
| Telegram | `{"provider": "telegram", "token": "123456789:AA...", "chat_id": "123456789"}` |
| ntfy | `{"provider": "ntfy", "topic": "hg-<long random string>"}`; add `"server": "https://..."` for your own server |

## Setting up each provider

- **CallMeBot WhatsApp.** Add the bot number shown on
  https://www.callmebot.com/blog/free-api-whatsapp-messages/ to your contacts and send it
  `I allow callmebot to send me messages` from WhatsApp; it answers with your apikey. The bot is often full; if it
  does not answer, try again later. Older bot numbers are listed in third-party READMEs and may not answer, so use
  the number on that page.
- **CallMeBot Signal.** The same steps from Signal, using the bot number and activation message on CallMeBot's
  Signal API page (linked from callmebot.com); it answers with your apikey. The same caveats apply.
- **Telegram.** In Telegram, message @BotFather, send `/newbot` and answer its questions; it gives you the token.
  Send your new bot any message (a bot cannot write first), then open
  `https://api.telegram.org/bot<token>/getUpdates` in a browser and read `chat_id` from `"chat":{"id": ...}`.
  That URL holds the token, so do not paste it anywhere shared.
- **ntfy.** Install the ntfy app (Android or iOS) and subscribe to a hard-to-guess topic, such as `hg-` followed by
  a long random string. On ntfy.sh anyone who knows the topic can read and post to it, so treat it as a secret.

## Checking it

Run `--dry-run` first: it shows the provider and the URL with the key, token, topic, chat id and all but the last
four digits of the phone masked. Then run `--test` and check the phone. Exit 0 means the provider accepted the
request; if nothing arrives, re-check the apikey or chat_id, or, for CallMeBot, whether the bot is full.
