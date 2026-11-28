# IP Caculator

An **IPv4 subnet calculator** for the HP Prime, running as an app. Enter an IP address and a netmask (or a prefix length) to get the wildcard mask, network address, host range, broadcast address and host count.

Based on *A simple IPv4 calculator* v0.3 by Massimo A. Santin.

---

## Contents

1. [Installation](#1-installation)
2. [Input](#2-input)
3. [Results Screen](#3-results-screen)
4. [Stored Values](#4-stored-values)
5. [Notes](#5-notes)

---

## 1. Installation

1. Open the **HP Connectivity Kit** and connect the calculator.
2. Drag the `IP Caculator.hpappdir` folder onto the calculator's **Application Library**.
3. On the calculator, press **Apps** and select **IP Caculator**.

> The app must be used from **Home view**. It does not work correctly in CAS view.

---

## 2. Input

The app opens with an input form that has two fields:

| Field | Format | Example |
|-------|--------|---------|
| **IP** | List of four octets | `{192,168,1,1}` |
| **Mask** | List of four octets, **or** a prefix length (number of bits) | `{255,255,255,0}` or `24` |

Press **OK** to calculate.

---

## 3. Results Screen

```
IP Calculator

Address   {192,168,1,1}
Netmask   {255,255,255,0} → 24
Wildcard  {0,0,0,255}

Network   {192,168,1,0}/24
HostMin   {192,168,1,1}
HostMax   {192,168,1,254}
Broadcast {192,168,1,255}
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

Press any key to leave the results screen.

---

## 4. Stored Values

The results are also saved to list **L0**:

```
L0 = {ip, mask, cidr, wildcard, network, hostmin, hostmax, broadcast, numhosts}
```

The app temporarily sets the integer settings to hexadecimal, 32 bits, unsigned while it calculates, and restores your previous **Base**, **Bits** and **Signed** settings afterwards.

---

## 5. Notes

- The host count assumes ordinary subnets. For a `/31` or `/32` the formula gives 0 and −1, and HostMin/HostMax are not meaningful.
- Each octet must be an integer from 0 to 255. The input is not validated.
