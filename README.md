# IP Caculator

An **IPv4 subnet calculator** for the HP Prime, running as an app. Enter one or more IP addresses with netmasks (or prefix lengths) to see which ones share a subnet, and get the wildcard mask, network address, host range, broadcast address and host count.

Based on *A simple IPv4 calculator* v0.3 by Massimo A. Santin.

---

## Contents

1. [Installation](#1-installation)
2. [Input](#2-input)
3. [Screens](#3-screens)
4. [Notes](#4-notes)

---

## 1. Installation

1. Open the **HP Connectivity Kit** and connect the calculator (or start the emulator).
2. Drag the `IP Caculator.hpappdir` folder onto the calculator's **Application Library**. Replace the old version if asked.
3. On the calculator, press **Apps** and select **IP Caculator**.

> Use the app from **Home view**.

### Source files

| File | Purpose |
|------|---------|
| `src/IP Caculator.ppl` | All the code (HP PPL) |

After editing `IP Caculator.ppl`, run `python3 ../tools/build_prgm.py .` (the shared builder in `Content/tools/`), then drag the app folder onto the calculator again.

---

## 2. Input

The app is written in HP PPL. All calculations use ordinary real numbers, so your Base/Bits settings are not touched.

When the app opens, it shows the input screen for the first IP:

```
 IP address
 ┃192.168.1.10_                 ┃   ← active field (light blue)
 Mask  (255.255.255.0 or 24)
 │24                            │   ← no cursor = default, first key replaces it
                    [Cancel][ OK ]
```

| Field | Format | Example |
|-------|--------|---------|
| **IP address** | Dotted IPv4 address | `192.168.1.10` |
| **Mask** | Dotted mask **or** prefix length | `255.255.255.0` or `24` |

| Key | Action |
|-----|--------|
| `0`–`9`, `.` | Type |
| **Del** | Delete one character |
| **Enter** | Next field / OK |
| **Up/Down** or tap a field | Switch field |
| **Esc** / **Cancel** | Cancel |
| **Help** | Open the manual |

- A grey value is a default (the previous mask, or the IP when editing). Typing replaces it, **Del** edits it, **Enter** keeps it.
- On the main screen, pressing a **number key** opens this screen with that digit already typed. For example, **5** gives `5_`.
- Invalid input (octet outside 0–255, wrong number of parts, non-contiguous mask such as `255.0.255.0`) shows a red message on the screen.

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
| **+**, the `+` key, or a number key | Add another IP. A number key types its digit into the IP field. The mask defaults to the previous one. |
| **Edit** | Edit the selected IP |
| **Del** (or `Del` key) | Delete the selected IP |
| **Info** (or `Enter`) | Full details of the selected IP |
| **Calc** | Show which IPs are in the same subnet |
| **Help** | Open the manual |
| **Quit** | Leave the app (Esc, Apps and Home do nothing here, to avoid quitting by accident) |

Tap a row or use **Up/Down** to select it.

### Calc: Same Subnet

IPs are grouped by **network address + prefix length**. Every subnet is listed with its own heading. Subnets with two or more IPs come first, then subnets with a single IP:

```
3 IPs in 2 subnet(s)

192.168.1.0/24   (2 IPs)
    #1   192.168.1.10
    #2   192.168.1.20

10.0.0.0/8   (1 IP)
    #3   10.0.0.5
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

### Help and Info

- **Help** opens the built-in manual from the main screen or the input screen. **Up/Down** scroll one line, **Left/Right** one page, and **Esc**, **Help** or **Back** closes it.
- **Shift Apps (Info)** shows the app note: a one-page overview with the main keys.

---

## 4. Notes

- Two IPs count as being in the same subnet only if they have the same network address **and** the same prefix length. For example, `10.1.1.1/16` and `10.2.2.2/8` are in different groups.
- For `/31` (point-to-point, RFC 3021) the app shows 2 hosts. For `/32` it shows 1 host. First/Last usable are then the network and broadcast addresses.
- The IP list is kept only while the app is running.
- The icon is `IP Caculator.hpappdir/icon.png` (38×38).
