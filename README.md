# Give your Muse Hands

<img src="muse-surfing-pi.png" alt="Muse with robotic muscle arms and big hands surfing on a Raspberry Pi" width="360">

Put an always-on Linux box on your home network, connect it to Muse over a private mesh VPN, and give Muse SSH access to it. From then on you build by prompting: Muse installs services, controls devices, watches sensors, and writes software on that box.

## What you need

| Item | Notes | Rough cost |
|---|---|---|
| Muse account | Your personal Muse | Your plan |
| Always-on Linux box: Raspberry Pi 5 (4–8 GB) + power supply + microSD/SSD, **or a used thin client / mini-PC** | Pi 5 is cheap, silent, low-power. Used thin clients (HP EliteDesk Mini / t640, Dell Wyse 5070, Lenovo ThinkCentre Tiny) are often cheaper, x86, with more CPU/RAM and low idle draw — great if you find one with SSD + power adapter included. Any always-on Linux box works (mini-PC, NAS, old laptop). | Pi ~$80–120; used thin client ~$60–140 |
| Ethernet cable | Wire it if you can. Wired is boring and reliable. | ~$5 |
| Tailscale account | Free tier is plenty. Private mesh VPN — no ports opened on your router. | Free |
| Home network | Normal router. No port forwarding, no static ISP IP. | — |

You need to be comfortable copy-pasting terminal commands for the first hour. After that, it's prompts.

### Other hardware works

A used thin client, mini-PC, old laptop, or NAS that can run Debian/Ubuntu and stay on 24/7 is fine — aim for 4 GB+ RAM, a real SSD (avoid tiny/slow eMMC-only units), and wired Ethernet. Before buying used, check: power adapter included, BIOS not password-locked, and an "AC recovery / restore on power loss" BIOS setting so it boots itself after an outage.

## Kickstart

### 1. Install the OS

1. Pi: write **Raspberry Pi OS Lite (64-bit)** with Raspberry Pi Imager. Thin client / mini-PC: install **Debian** (netinst, SSH server task) from a USB stick. Any Debian/Ubuntu works — the rest of this guide is identical.
2. Pre-configure before first boot. In Raspberry Pi Imager, click the gear / "Edit settings" and set: hostname (e.g. `pi5`), username + strong password, **enable SSH** (Services tab → Enable SSH → password authentication for now), Wi-Fi if you can't wire it. On Debian, tick **SSH server** in the software selection screen during install.
3. Boot it with Ethernet plugged in if possible. Give it a minute or two on first boot.

#### Get in with SSH (first time, no terminal experience assumed)

SSH is how you type commands on the Pi from your own computer. You need two things: the Pi's **address** and the **username/password** you set above.

**Find the address** — try these in order:

- **Hostname:** if you named it `pi5`, the address is usually `pi5.local` on your home network (this is called mDNS/Bonjour; works out of the box on Mac, and on most Windows 10/11 machines).
- **Router client list:** open your router's app or admin page (often `192.168.1.1` or `192.168.0.1` in a browser), find "Connected devices" / "DHCP clients", and look for your hostname. Note the IP, e.g. `192.168.1.42`. This is also where you'll set the DHCP reservation in step 2.
- **Later, Tailscale:** once step 3 is done, the Tailscale admin console (login.tailscale.com) lists the machine with its `100.x.x.x` address and name — that address works from anywhere, not just home.

**Open a terminal on your computer:**

- **Windows:** press the Windows key, type `PowerShell`, press Enter. (Or right-click the Start button → Terminal.) A blue/black window with a blinking cursor opens — that's it, you're ready to type. SSH is built into Windows 10/11; nothing to install.
- **Mac:** press Cmd+Space, type `Terminal`, press Enter.
- **Phone/tablet:** install an SSH app — **Termius** (iOS/Android, free tier is fine) is the common pick. Add a new host with the address, username, and password. Handy later for checking on the box from the couch.

**Connect.** Type this, swapping in your username and address, then press Enter:

```bash
ssh youruser@pi5.local
```

or with an IP:

```bash
ssh youruser@192.168.1.42
```

What happens next, so nothing surprises you:

1. **First connection only:** you'll see `The authenticity of host 'pi5.local' can't be established... Are you sure you want to continue connecting (yes/no)?` Type `yes` and press Enter. This is normal — your computer is memorizing the Pi's identity.
2. **Password prompt:** `youruser@pi5.local's password:` — type your password and press Enter. **Nothing appears as you type** — no dots, no stars. That's normal, not frozen. Just type it blind and press Enter.
3. **Success looks like:** a welcome message, then a prompt like `youruser@pi5:~ $` with a blinking cursor. That prompt means you're now typing *on the Pi*, not your own computer. Try `hostname` and `uptime` to see it answer.
4. **To leave:** type `exit` and press Enter. You're back on your own machine.

**If it doesn't connect:**

- **`Connection refused`** — the Pi is reachable but SSH isn't running. Pi: re-check Imager settings (SSH enabled?) or plug in a monitor/keyboard, log in, run `sudo raspi-config` → Interface Options → SSH → Enable. Thin client/Debian: log in at the console and run `sudo apt install openssh-server`, then `sudo systemctl enable --now ssh`.
- **`Connection timed out` / `Could not resolve hostname`** — wrong address, Pi still booting, or you're not on the same network. Re-check the router client list, confirm the Ethernet cable/link lights, wait a minute, and try the numeric IP instead of `.local`. Guest Wi-Fi networks often block device-to-device traffic — use your main network.
- **`Permission denied`** — wrong username or password. Username is case-sensitive and is the one you created in Imager/installer, not your computer's login. Three failed tries and it disconnects; just run the `ssh` command again.
- **Typo'd a command?** Ctrl+C cancels whatever is running and gives you a fresh prompt. Up-arrow recalls your last command so you can fix it instead of retyping.

### 2. Pin its address

Set a **DHCP reservation** in your router so the Pi always gets the same LAN IP. Services and Muse's notes will point at that address; if it changes, things break silently.

### 3. Join Tailscale

SSH into the Pi (above), then run these two commands on it — paste with Ctrl+V in PowerShell/Terminal, right-click also pastes in Windows Terminal. `sudo` means "run as admin"; it may ask for your password (again, invisible typing):

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

Follow the login link it prints (copy it into your browser). The Pi joins your tailnet with a stable private IP (`100.x.x.x`) and a name like `pi5.tailnet-name.ts.net`.

Then connect Muse to the same tailnet using Muse's Tailscale connector/flow, so Muse can reach the Pi's tailnet address.

Never port-forward SSH to the internet. Tailscale keeps the Pi invisible publicly and reachable only by your devices.

### 4. Give Muse SSH access

Create a dedicated user on the Pi:

```bash
sudo adduser muse
sudo usermod -aG sudo muse
```

Ask Muse: *"Generate an SSH key for connecting to my Pi and tell me exactly where to paste the public half."* Add the public key to `~muse/.ssh/authorized_keys` on the Pi.

Test it:

> *"SSH into my Pi over Tailscale as the muse user and tell me the hostname, uptime, and disk space."*

When that works, plumbing is done. Everything after this is prompts.

### 5. Access and safety

Broad sudo (effectively root) is what makes this useful — Docker, Home Assistant, systemd services, and network config all need it. Understand what you're granting: Muse can install software, change settings, read files on the Pi, and reboot it. Trust it like a capable sysadmin living in your house, and set it up so a mistake is recoverable:

- Dedicated `muse` user, key-only SSH, password login disabled.
- Start with sudo passworded or scoped; widen as needed. Passwordless sudo for that one user on that one box is a common landing spot.
- Keep nothing irreplaceable on the Pi. It's a rebuildable box; photos/documents live elsewhere.
- Ask Muse to back up configs (e.g. to a NAS) once services are running.
- No port forwarding, ever. Web UIs are reached over the tailnet.
- Scope other access: e.g. one NAS folder is Muse's, the rest is off-limits unless you ask.
- Revoke anytime: remove the key from `authorized_keys` or remove the Pi from your tailnet.

Good prompt before any install: *"Before you install that, tell me how we'd remove it cleanly."*

### 6. Set house rules

State your preferences once; Muse remembers them:

> *"Remember: my Pi is at [tailnet name], SSH user muse. Flag a better technical approach early, even if I didn't ask. Prefer cheap scripts on the Pi for monitoring over checking things yourself. Don't claim something works until you've verified it."*

## First wins

Each of these is one prompt:

- **Pi-hole (network-wide ad blocking):** *"Install Pi-hole on the Pi, tell me what to change in my router's DHCP settings so the whole house uses it, and make sure it's easily uninstallable."*
- **Home Assistant (device hub):** *"Install Home Assistant in Docker on the Pi, then discover my smart plugs and lights and list what you found before controlling anything."* Once devices are in HA, Muse controls and watches them through one API.
- **Health watch:** *"Write a script on the Pi that checks hourly whether the Pi, NAS, router, and Home Assistant are up, and message me only when something breaks or recovers."* The script runs on the Pi (cheap, always on); Muse only wakes when there's news.
- **Lights:** *"Make the outside string lights a slow wintery gradient from sunset to midnight."* Muse edits the HA script, reloads, verifies the lights changed.
- **Threshold alerts:** *"Alert me within seconds when the grill probe hits 165°F and flash the house lights red."* / *"When the 3D print finishes, flash the lamp green for 10 seconds and send a snapshot."* / *"Tell me when we're feeding 100W+ of solar to the grid in the morning."*

## Build bigger things

Examples of what this setup can produce, each driven by prompts + screenshot feedback:

- **Energy app ([HomEnergy](https://github.com/eelzchaus/HomEnergy), private repo — access by invite):** *"Build an Android app (APK) showing drawing vs. feeding from my energy monitor, with history and a home-screen widget. Log data every minute on the Pi so charts work when the app is closed. Mock up the widget first."*
- **Kitchen e-ink display:** *"Mock up an 800×480 e-ink dashboard: date, weather, moon phase, solar. Iterate with me before we buy parts."* Design first, hardware second; the Pi renders frames, an ESP32 refreshes the panel.

  ![Kitchen e-ink dashboard mockup: date header with zodiac critters in the top corners, weather and moon phase, and a bottom section with a sleepy house and solar hero graph](kitchen-dashboard-mockup.webp)

  *Approved mockup from prompt iteration — design locked before hardware arrives.*
- **Grid lamp:** *"Drive the bookshelf lamp from live grid power: calm white near balance, red pulse when drawing heavily, green pulse when feeding. Settings editable in the app."*
- **Fork a friend's project:** *"Clone [repo], explain what it does and what hardware I need."* Muse can accept GitHub invites, read firmware, generate a parametric enclosure STL (verifying cutouts pass through walls), and adapt the project.
- **Share safely:** *"Audit this project for personal info, scrub it, and push to a private GitHub repo with a README and screenshot. Invite [friend]."* Personal values go in local config files; signing keys never get committed.

## Working rules

1. **Prompt the goal, not the implementation.** React to prototypes with screenshots and one sentence.
2. **Stack changes into versions.** *"Stack it"* = write it down for next version and list the whole stack. Don't ship every tweak.
3. **Ship only on confirmation.** *"Ship it"* is a decision; a bug report isn't shipping approval.
4. **Scripts watch, Muse thinks.** Polling/logging/alerts become small Pi programs. Muse designs them; they run free.
5. **Verify the effect, not the command.** Check end state — light actually changed, chart actually has data, file checksum matches. Name what's untested.
6. **Ask where data comes from when the app is closed** before shipping any chart/history feature.
7. **Mock up visual changes first**, and confirm the mockup is visible before approving.
8. **Say "shelve it" / "nvm"** when you mean stop. Musing isn't a commission.

## Troubleshooting

- **"It said it worked but nothing happened."** Ask Muse to verify end state with evidence (entity state, log line, checksum). Test watchers against the real end condition — a dryer whose element turned off still tumbles ~30 minutes.
- **Address changes break things.** Pin IPs with DHCP reservations; when one must change, sweep dependents in the same change.
- **Some sites block automation** (e.g. Amazon). Shopping there needs your hands; Muse should say so plainly.
- **Battery cameras can't stream.** No RTSP/ONVIF on most battery/solar cams = no constant feed. Constant feed needs constant power: wired cam, thin power cable, or a real solar+battery rig.
- **Allowance is real.** Stack changes, batch work, let Pi scripts do repetitive checking.
- **The Pi is a single point of failure.** Back up configs; have Muse write a recovery card.

## Prompt cookbook

1. *"SSH into my Pi over Tailscale and give me a health report: uptime, disk, temperature, what's running."*
2. *"Install Pi-hole on the Pi. Before you start, tell me how we'd uninstall it cleanly and what I change in my router."*
3. *"Install Home Assistant in Docker on the Pi and discover every smart device on my network. List what you found before controlling anything."*
4. *"Write a Pi script that checks hourly that the Pi, NAS, router, and Home Assistant are up. Message me only on failure or recovery."*
5. *"Turn the living room lights warm and dim at sunset, off at midnight — don't fight schedules already in the vendor app."*
6. *"Alert me the moment [sensor] crosses [threshold], and flash [lamp] so I notice."*
7. *"Log [energy/temperature/etc.] every minute on the Pi so we have history when my phone is off. Show me yesterday as a chart."*
8. *"Build an Android app (APK) showing [data] with a home-screen widget. Mock up the widget first."*
9. *"Stack that change. List everything on the stack and the current version."* … later: *"Ship the whole stack."*
10. *"Mock up a kitchen e-ink dashboard: date, weather, moon phase, solar. Iterate before we buy parts."*
11. *"Generate a parametric STL enclosure for [board] with cutouts for [ports]. Verify every cutout passes through its wall."*
12. *"Audit this project for personal info before I share it. What needs scrubbing?"*
13. *"Put this on GitHub as a private repo, scrubbed, with README and screenshot. Invite [friend]."*
14. *"Clone [friend's repo], explain what it does and what hardware I'd need."*
15. *"Remember this preference: [rule]. Apply it from now on."*
