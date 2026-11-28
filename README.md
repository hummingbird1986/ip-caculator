# IP Caculator

An **IPv4 subnet calculator** for the HP Prime, running as an app. Enter one or more IP addresses with netmasks (or prefix lengths) to see which ones share a subnet, and get the wildcard mask, network address, host range, broadcast address and host count.

Based on *A simple IPv4 calculator* v0.3 by Massimo A. Santin.

---

## Contents

1. [Installation](#1-installation)
2. [Input](#2-input)
3. [Screens](#3-screens)
4. [Stored Values](#4-stored-values)
5. [Notes](#5-notes)

---

## 1. Installation

1. Open the **HP Connectivity Kit** and connect the calculator (or start the emulator).
2. Drag the `IP Caculator.hpappdir` folder onto the calculator's **Application Library**. Replace the old version if asked.
3. On the calculator, press **Apps** and select **IP Caculator**.

> Use the app from **Home view**.

### Source files

| File | Purpose |
|------|---------|
| `src/ipcalc.py` | All the code (Python) |
| `src/build_prgm.py` | Builds `IP Caculator.hpappdir/IP Caculator.hpappprgm` from `ipcalc.py` |
| `src/make_icon.py` | Generates the 38×38 `icon.png` |

After editing `ipcalc.py`, run `python3 src/build_prgm.py`, then drag the app folder onto the calculator again. The build wraps the code in `#PYTHON IPApp … #END` and adds `EXPORT START()` with `PYTHON(IPApp)`.

------|---------|
| `src/main.py` | The app's main program. It only starts the app: `from ipcalc import main; main()` |
| `src/ipcalc.py` | All the code |
| `IP Caculator.hpappdir/icon.png` | 38×38 app icon |

1. On the calculator, press **Apps**, highlight **Python**, tap **Save** and name the new app (for example `IPCalc`).
2. In the **HP Connectivity Kit**, find the new app under the calculator's **Application Library**.
3. Right-click it → **Add file** → add `src/main.py` and `src/ipcalc.py`. Replace the app's existing `main.py` if it has one.
4. Right-click it → **Add app icon** → choose `IP Caculator.hpappdir/icon.png`.
5. On the calculator, press **Apps**, highlight the app and tap **Start**.

> Use the app from **Home view**.

---

## 2. Input

The code is Python. Screens and the soft menu are drawn with PPL commands sent through `hpprime.eval`.

When the app opens, it asks for the first IP in the terminal. Each IP has two prompts:

| Prompt | Format | Example |
|--------|--------|---------|
| **IP** | Dotted IPv4 address | `192.168.1.10` |
| **Mask** | Dotted mask **or** prefix length | `255.255.255.0`, `24` or `/24` |

- Pressing **Enter** on an empty prompt keeps the default shown in `[brackets]`. For example, a new IP reuses the previous mask. If there is no default, an empty prompt cancels.
- Invalid input (octet outside 0–255, wrong number of parts, non-contiguous mask such as `255.0.255.0`) is rejected and asked again.

-------|--------|---------|
| **IP address** | Dotted IPv4 address | `192.168.1.10` |
| **Mask** | Dotted mask **or** prefix length | `255.255.255.0`, `24` or `/24` |

| Key | Action |
|-----|--------|
| `0`–`9`, `.`, `÷` (for `/`) | Type |
| **Del** | Delete one character |
| **Enter** | Next field / OK |
| **Up/Down** or tap a field | Switch field |
| **Esc** / **Cancel** | Cancel |

- A grey value is a default (for example the previous mask). Typing replaces it, and Enter keeps it.
- On the main screen, pressing a **number key** starts a new IP with that digit already typed.
- Invalid input (octet outside 0–255, wrong number of parts, non-contiguous mask such as `255.0.255.0`) shows a red message on the form.

--------|--------|---------|
| **IP** | Dotted IPv4 address | `192.168.1.10` |
| **Mask** | Dotted mask **or** prefix length | `255.255.255.0`, `24` or `/24` |

- Pressing **Enter** on an empty prompt keeps the default shown in `[brackets]`. For example, a new IP reuses the previous mask. If there is no default, an empty prompt cancels.
- Invalid input (octet outside 0–255, wrong number of parts, non-contiguous mask such as `255.0.255.0`) is rejected and asked again.

-------|--------|---------|
| **IP** | List of four octets | `{192,168,1,1}` |
| **Mask** | List of four octets, **or** a prefix length (number of bits) | `{255,255,255,0}` or `24` |

Invalid input (octet outside 0–255, wrong list size, non-contiguous mask such as `{255,0,255,0}`) is rejected and you can correct it.

---

## 3. Screens

### Main screen (IP list)

```
IP Calculator                 3 IP(s)
#  IP / prefix          Network
1  192.168.1.10/24      192.168.1.0
2  192.168.1.20/24      192.168.1.0
3  10.0.0.5/8           10.0.0.0
[ + ][Edit][ Del][Info][Calc][Quit]
```

| Menu / key | Action |
|------------|--------|
| **+** (or the `+` key) | Add another IP + mask (pre-filled with the last mask) |
| **Edit** | Edit the selected IP |
| **Del** (or `Del` key) | Delete the selected IP |
| **Info** (or `Enter`) | Full details of the selected IP |
| **Calc** | Show which IPs are in the same subnet |
| **Quit** (or `Esc`) | Leave the app |

Tap a row or use **Up/Down** to select it.

### Calc: Same Subnet

IPs are grouped by **network address + prefix length**. Groups with two or more IPs are listed first, then the IPs that are alone in their subnet:

```
3 IPs in 2 subnet(s)

192.168.1.0/24   (2 IPs)
    #1   192.168.1.10
    #2   192.168.1.20

Alone in their subnet:
    #3   10.0.0.5/8  → 10.0.0.0
```

Use **Up/Down** to scroll, **Back**/`Esc` to return.

### Info: IP details

```
Address       192.168.1.1
Netmask       255.255.255.0 → 24
Wildcard      0.0.0.255

Network       192.168.1.0/24
First usable  192.168.1.1
Last usable   192.168.1.254
Broadcast     192.168.1.255
Usable hosts  254

Saved to L0. After exit, type in Home:
L0(5) Network  L0(8) Bcast  L0(9) Hosts
```

| Line | Meaning |
|------|---------|
| **Address** | The IP address entered |
| **Netmask** | Subnet mask and its prefix length |
| **Wildcard** | Inverse of the netmask |
| **Network** | Network address with prefix length (`IP AND mask`) |
| **First usable** | First usable host address (network + 1) |
| **Last usable** | Last usable host address (broadcast − 1) |
| **Broadcast** | Broadcast address (`IP OR wildcard`) |
| **Usable hosts** | Number of usable hosts, 2^(32 − prefix) − 2 |

---

## 4. Stored Values

Opening **Info** for an IP also saves its results to list **L0**:

```
L0 = {ip, mask, prefix, wildcard, network, first_usable, last_usable, broadcast, usable_hosts}
       1   2     3       4         5        6             7            8          9
```

Examples in Home view, after leaving the app:

| Input | Result |
|-------|--------|
| `L0(5)` | Network address, e.g. `{192,168,1,0}` |
| `L0(9)` | Number of usable hosts, e.g. `254` |
| `L0(1,4)` | Last octet of the IP, e.g. `2` |
| `L0(9) ≥ 50` | `1` if the subnet has room for 50 hosts |

L0 is overwritten each time you open **Info**. Copy it to another list (`L0▶L1`) to keep it.

---

## 5. Notes

- Two IPs count as being in the same subnet only if they have the same network address **and** the same prefix length. For example, `10.1.1.1/16` and `10.2.2.2/8` are in different groups.
- For `/31` (point-to-point, RFC 3021) the app shows 2 hosts. For `/32` it shows 1 host. First/Last usable are then the network and broadcast addresses.
- The IP list is kept only while the app is running.
- The icon is `IP Caculator.hpappdir/icon.png` (38×38). Regenerate it with `python3 src/make_icon.py icon.png`.
