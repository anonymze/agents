## Dia, the user's signed-in browser

Dia (`company.thebrowser.dia`) is the user's browser, signed in to their accounts: App Store Connect, Play Console, AWS, Google Cloud, Expo, mail. A step that needs a website is yours: do it in Dia and come back with the result. Involve the user only for what a script cannot give: a password, a 2FA code, a captcha, a passkey.

### Scriptable

`pgrep -fl "Dia.app/Contents/MacOS/Dia"` ends with `--enable-applescript-javascript` when Dia takes scripts. Otherwise, tell the user in one sentence that Dia restarts (its windows close), then relaunch it:

```sh
osascript -e 'quit app id "company.thebrowser.dia"'; while pgrep -x Dia >/dev/null; do sleep 0.5; done; open -b company.thebrowser.dia --args --enable-applescript-javascript
```

The wait matters: `open` on a running Dia only brings it forward and drops the flag.

### Driving

- Open a page in a tab of your own, and close it when done; the user's tabs stay as they are: `open -b company.thebrowser.dia "https://example.com/page"`.
- Run JavaScript in a tab: `osascript -e 'tell application "Dia" to execute active tab of front window javascript "document.title"'`. Another tab: `tab N of front window`; bring one forward: `focus tab N of front window`.
- `execute` returns synchronous values only: store a promise's result in `window.__result`, then read it in a second call.
- Read pages through the DOM (`document.body.innerText`, selectors) or the site's own API with the tab's session (`fetch` from the page).
- Google sites: pick the account with `authuser=N` in the URL; project notes name the index.

### Limits

- Reading and navigating are free. A click or request that changes something (save, submit, send, release, pay, delete) waits for the user's explicit yes.
- Secret values a page shows (keys, tokens, passwords) stay unread: read around them.
