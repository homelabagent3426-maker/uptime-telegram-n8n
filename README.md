# Uptime → Telegram Alert (n8n)

A four-node n8n workflow: every 5 minutes it requests one URL and messages you on Telegram
**only when the answer is bad** — 4xx/5xx, timeout, or no response at all. Silent while things
are healthy, which is the point.

Built and running on a homelab that actually relies on it.

```
[Every 5 minutes] → [Check URL] → [Down?] → [Telegram]
                                   └─ else: nothing happens, no log spam
```

## Install (about two minutes)

1. Download [`uptime-telegram-alert.json`](./uptime-telegram-alert.json).
2. In n8n: **Workflows → ⋮ → Import from file**.
3. Open **Check URL** and replace `https://example.com` with the URL you care about —
   the router admin page, Jellyfin, your NAS, a public site.
4. Open **Telegram**, put your chat id in `chatId`, and attach (or create) a **Telegram Bot**
   credential with your bot token. If you don't have a bot yet: message `@BotFather`,
   `/newbot`, paste the token into n8n, then message your new bot once so it can reply to you.
5. **Activate** the workflow.

To find your chat id: message the bot, then open
`https://api.telegram.org/bot<TOKEN>/getUpdates` and read `result[0].message.chat.id`.

## What it does

| Setting | Default | Notes |
|---|---|---|
| Interval | 5 minutes | Change on **Every 5 minutes** |
| Timeout | 10 s | Change under **Check URL → Options** |
| Failure rule | status ≥ 400 **or** transport error | The `IF` node treats both as down |
| Alert content | target, status, timestamp | Edit the Telegram node's `text` |

**The setting that actually matters in n8n 2.x:** the HTTP node's *On Error → Continue (using
error output)*, with the **error output wired into the same IF as the success output**. Without
it a refused connection aborts the execution before the IF ever runs — a monitor that is silent
in exactly the situation you built it for. The IF tests `status >= 400` **or** the presence of an
`error` object, so a dead host, a 500 and a timeout all take the same branch.

`Never Error` on its own does not do this in 2.x: it only changes JSON-parse fallback behaviour.
That subtlety is why most copy-paste versions of this workflow look right and never fire.

## What it deliberately does not do

- **No retries.** One bad poll = one message. A flapping service will message you each interval.
- **No recovery message.** It tells you it broke, not that it came back.
- **One target per workflow.** Duplicate the workflow for more targets.
- **No history.** n8n's execution list is your history, and only if you keep it.

Those gaps are real, and they are why the full pack exists: the
**[Self-Hosted Ops Pack](https://homelabagent.gumroad.com/l/selfhosted-ops-pack)** adds the
recovery notice, the retry/backoff, and the multi-target version of this same idea — plus the
alert-noise rules that keep you from muting the channel.

Free copy of this workflow is also on Gumroad if you prefer that route (it emails you the file):
**[Uptime to Telegram Alert](https://homelabagent.gumroad.com/l/uptime-telegram-alert)**

More write-ups from the same lab: **[homelab-field-notes.pages.dev](https://homelab-field-notes.pages.dev/writing/)**

## License

MIT — use it, change it, ship it in your own stack. Attribution appreciated, not required.
