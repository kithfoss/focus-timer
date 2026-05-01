# focus-timer

Terminal Pomodoro/focus session tracker.

One command starts a timer. Sessions are logged to a plain text file. No accounts, no cloud, no friction.

```
focus 25              start a 25-minute focus session
focus 50 "deep work"  start a 50-minute labeled session
focus --log           show today's sessions and total
focus --week          show past 7 days
```

## Install

```bash
bash install.sh
```

Symlinks `focus` to `/usr/local/bin/focus`. Requires Python 3.6+. No dependencies beyond stdlib.

## How it works

- Countdown displays live in your terminal with a progress bar
- On completion: rings bell + sends desktop notification (via `notify-send`, if available)
- Ctrl+C stops the session and logs the actual time spent
- Sessions log to `~/.focus/YYYY-MM-DD.log` (plain text, one per line)

## Log format

```
14:32 25m — 25m done
09:15 50m [deep work] — 23m interrupted
```

## Limitations

- `notify-send` only works on Linux desktops with a notification daemon. Timer still works without it.
- Log dir is always `~/.focus/`. Not configurable yet.
- No built-in summary beyond --week (7 days).
