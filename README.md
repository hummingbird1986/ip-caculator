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

1. Open the **HP Connectivity Kit** and connect the calculator.
2. Drag the `IP Caculator.hpappdir` folder onto the calculator's **Application Library**.
3. On the calculator, press **Apps** and select **IP Caculator**.

To update the program from source: in the Connectivity Kit, open **Application Library → IP Caculator → Program**, replace its contents with `src/IP Caculator.txt`, and save (Ctrl+S). The calculator checks the syntax when it receives the program.

> The app must be used from **Home view**. It does not work correctly in CAS view.

---

## 2. Input

When the app opens, it asks for the first IP. Each IP has two fields:

| Field | Format | Example |
|-------|--------|---------|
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
| **+** (or the `+` key) | Add another IP + mask (pre-filled with the last one) |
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
Address   192.168.1.1
Netmask   255.255.255.0 → 24
Wildcard  0.0.0.255

Network   192.168.1.0/24
HostMin   192.168.1.1
HostMax   192.168.1.254
Broadcast 192.168.1.255
Hosts     254

Result in L0
```

| Line | Meaning |
|------|---------|
| **Address** | The IP address entered |
| **Netmask** | Subnet mask and its prefix length |
| **Wildcard** | Inverse of the netmask |
| **Network** | Network address with prefix length (`IP AND mask`) |
| **HostMin** | First usable host (network + 1) |
| **HostMax** | Last usable host (broadcast − 1) |
| **Broadcast** | Broadcast address (`IP OR wildcard`) |
| **Hosts** | Number of usable hosts, 2^(32 − prefix) − 2 |

---

## 4. Stored Values

Opening **Info** for an IP also saves its results to list **L0**:

```
L0 = {ip, mask, cidr, wildcard, network, hostmin, hostmax, broadcast, numhosts}
```

The app temporarily sets the integer settings to hexadecimal, 32 bits, unsigned while it calculates, and restores your previous **Base**, **Bits** and **Signed** settings afterwards.

---

## 5. Notes

- Two IPs count as being in the same subnet only if they have the same network address **and** the same prefix length. For example, `10.1.1.1/16` and `10.2.2.2/8` are in different groups.
- For `/31` (point-to-point, RFC 3021) the app shows 2 hosts. For `/32` it shows 1 host. HostMin/HostMax are then the network and broadcast addresses.
- The IP list is kept only while the app is running.
- After changing the source, update the app's program as described in [Installation](#1-installation).
