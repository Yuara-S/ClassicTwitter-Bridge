# ClassicTwitter-Bridge

[日本語版 README はこちら](README-jp.md)

A relay proxy that lets legacy iPhones (such as the iPhone 4/4S running old Twitter clients) browse modern X (formerly Twitter) and Bluesky timelines.

## How It Works

Old Twitter clients can no longer talk directly to X/Twitter servers because legacy APIs were shut down years ago. This tool turns a Mac into a middleman:

1. Route your legacy iPhone's network traffic through `mitmproxy` on your Mac via an automatic PAC file.
2. When the old Twitter app sends an API request, your Mac intercepts it.
3. Your Mac fetches live data from modern X or Bluesky APIs on the app's behalf.
4. The proxy converts that data back into the legacy Twitter API format the old app expects.

No jailbreak or modification to the iPhone itself is needed—everything runs through the proxy on your Mac.

## Requirements

- **Mac** capable of running `mitmproxy` (Apple Silicon or Intel)
- **Python 3** (the built-in macOS version works fine)
- **[mitmproxy](https://mitmproxy.org)** (install via `brew install mitmproxy` or similar)
- **Same Wi-Fi network**: your Mac and legacy iPhone must be on the same local LAN
- **Legacy Twitter client app** (e.g., an IPA file such as Twitter 4.1.3). To respect copyright, IPA files are not distributed here—please source your own.

## Setup

### 1. Create `config.py`

Copy `config.example.py` to `config.py` and fill in your credentials. `config.py` is excluded from Git tracking via `.gitignore`.

```bash
cp config.example.py config.py
```

Open `config.py` and configure the mode you want to use.

**For X Mode**

```python
MODE = "X"
X_AUTH_TOKEN = "paste_your_auth_token_here"
X_CT0 = "paste_your_ct0_here"
```

How to get `X_AUTH_TOKEN` and `X_CT0`:

1. Log in to `x.com` in a desktop browser (Chrome recommended).
2. Open Developer Tools (`Option + Command + I` on Mac).
3. Go to the **Application** tab → **Cookies** → `https://x.com`.
4. Copy the `Value` for `auth_token` and `ct0` into `config.py`.

⚠️ **Warning:** These tokens grant direct access to your X account. Never share them publicly or commit them to Git.

**For Bluesky Mode**

```python
MODE = "BSKY"
BSKY_HANDLE = "your_handle (e.g., yourname.bsky.social)"
BSKY_APP_PASSWORD = "your_bluesky_app_password"
```

Generate `BSKY_APP_PASSWORD` in Bluesky under **Settings → Privacy and security → App passwords**. Never enter your main account password.

### 2. Launch the Proxy

```bash
chmod +x boot.command
./boot.command
```

Alternatively, double-click `boot.command` in Finder.

If macOS warns that the developer cannot be verified on first launch, **right-click (`Control + click`) `boot.command` → Open**.

Once launched, Terminal displays your Mac's local IP address and PAC URL. **Keep this Terminal window open** while using the proxy; closing it stops the server.

### 3. Configure Your iPhone

1. Note the Mac IP address and port printed in Terminal (e.g., `http://192.168.1`).
2. On your iPhone, open **Settings → Wi-Fi** and tap the **(i)** icon next to your connected network.
3. Scroll down to **HTTP Proxy**, select **Auto**, and paste the PAC URL from step 1.
4. Open Safari on your iPhone, visit `http://mitm.it`, and install the `mitmproxy` certificate (first time only, required for HTTPS interception).
   - Depending on your iOS version, you may also need to enable full trust under **Settings → General → About → Certificate Trust Settings**.
5. Launch the legacy Twitter app—your timeline should now load.

### Troubleshooting

- **Blank screen / fails to load**: Check Terminal on your Mac for error logs. Your tokens in `config.py` may have expired (logging out and back into `x.com` refreshes them).
- **iPhone lost internet access**: Switch **HTTP Proxy** in Wi-Fi settings from **Auto** back to **Off**.
- **Mac IP address changed**: Router reboots or Wi-Fi reconnects can assign a new local IP. Restart `boot.command` to see the updated PAC URL.

## Quick Verification (`curl`)

You can test the proxy directly from your Mac without an iPhone:

```bash
curl -k -x http://127.0.0.1:8081 "https://twitter.com"
```

If `config.py` is valid, this returns a JSON list of tweets; otherwise, it returns an empty array `[]` with a warning in the logs.

## Disclaimer (Use at Your Own Risk)

- This project relies on unofficial APIs for X and Bluesky and may break without notice if either platform changes its endpoints.
- Use this tool responsibly within X/Twitter and Bluesky's Terms of Service. The author assumes no responsibility for account restrictions, suspensions, or any issues caused by using this software.
- Keep `X_AUTH_TOKEN`, `X_CT0`, and `BSKY_APP_PASSWORD` private—never include them in screenshots, issues, or public commits.
- The `X_BEARER` string in the codebase is a well-known public client token used across open-source Twitter tools, not a private secret.
- Avoid excessive or rapid automated requests, which can trigger rate limits or account locks.

## Project Structure

- `proxy.py`: Main `mitmproxy` script handling request interception and format translation.
- `config.example.py`: Configuration template containing placeholders only (no personal credentials).
- `config.py`: Your local configuration file (excluded from Git).
- `boot.command`: Double-clickable macOS launcher that starts `mitmproxy` and serves the PAC file.

## Credits

Co-created by Claude, Google AI, and the author (`Yuara_S`).

## Issues & Contact

If you run into problems or have questions, feel free to reach out on Bluesky: [@yuara-s2354.bsky.social](https://bsky.app).

## License

MIT License
