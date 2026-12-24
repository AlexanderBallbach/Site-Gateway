# Prototype plan

## Goal

Show that one small gateway can hide a private network from the internet, let the right person in, and stop them changing anything without a second approval.

The first worked example is a pump station. The pump is simulated, so nothing real can be damaged.

The prototype is finished when every test below passes in a lab. It will still not be ready for a real site, which would need an outside security review first.

## Core and add-ons

The gateway is split so that it can serve any small network, not only water systems.

| Part | What it covers | Build steps |
| --- | --- | --- |
| Core | Closed front door, encrypted tunnel, personal logins, status page, installer | 1, 2, 3, 5, 7, 8 |
| Equipment add-ons | Read-only access and approved changes, for one kind of equipment at a time | 4, 6 |

The core treats whatever sits behind it as a list of addresses each person may reach. An add-on understands one protocol well enough to tell reading from changing. Modbus comes first, for the pump. Without a matching add-on, a person who is let through can do anything that equipment allows, and the status page must say so.

## Lab layout

Two isolated networks, with the gateway as the only link between them:

```mermaid
flowchart LR
  subgraph outside [Simulated internet]
    A[Untrusted machine]
    O[Operator laptop]
    L[Login server]
  end
  G[Site gateway<br/>tunnel, filter, log]
  subgraph plant [Simulated plant]
    P[Pump controller]
    S[Local control screen]
  end
  A -. refused and logged .-> G
  O --> G
  G -- outbound only --> L
  G --> P
  S --> P
```

The simulated plant has no route to the real internet or to any home or office network. The local control screen talks to the pump directly, so operators on site keep control if the gateway fails.

## Parts to reuse

| Job | Choice | Why, and what to watch |
| --- | --- | --- |
| Router software | [OpenWrt](https://docs.netbird.io/get-started/install/openwrt) | Runs on cheap routers and in a virtual machine. NetBird is in its package feed, but the program is large, so low-storage routers may not fit it. |
| Private access and logins | [NetBird](https://docs.netbird.io/selfhosted/identity-providers/enable-local-mfa), self-hosted | Supports a second login factor and forced re-login after [1 hour to 180 days](https://docs.netbird.io/manage/settings/enforce-periodic-user-authentication). Its [default policy lets every device reach every other](https://docs.netbird.io/manage/access-control/manage-network-access), so that is deleted first. |
| Read-only filter | [conduitgate](https://github.com/jkobierczynski/conduitgate) | Refuses writes in the Modbus control protocol and answers with a proper error. Its author states it has never run against production hardware. It enforces by network address, not by person. |
| Simulated pump | A small script, then [CybICS](https://github.com/mniedermaier/CybICS) | The script models a tank, a pump and a level alarm. CybICS adds a more realistic controller and screen, though it simulates gas pressure instead of water. |

### A gap: PCCC

The controllers named in the July 2026 notice, [Rockwell MicroLogix 1100 and 1400](https://www.ic3.gov/PSA/2026/PSA260730.pdf), use an older Rockwell command set called PCCC. conduitgate covers only Modbus. [containd](https://github.com/tonylturner/containd), an open industrial firewall designed for Docker-based labs, documents PCCC commands as unknown to its inspector.

A gateway can still hide those controllers completely. A read-only filter for them would be new work.

## Build steps

Each step ends in something that can be shown working. Steps 1 and 2 are done in the [lab](lab/), using plain Linux firewall rules in place of OpenWrt. The rest is not started.

1. **Show the problem.** Build the simulated pump with no protection, and show it can be reached from outside.
2. **Close the door.** Add the gateway, block everything inbound, and show the pump can no longer be reached.
3. **Let one person in.** Connect the operator laptop through an encrypted tunnel, and nothing else.
4. **Make access read-only.** Put the filter between the tunnel and the pump, so readings work and changes are refused.
5. **Add real logins.** Add a second factor, forced re-login, and an end date for each contractor.
6. **Allow approved changes.** Build a separate path that opens for a short time after a second person approves it, then closes itself.
7. **Add the status page.** Show who can get in, who did, what was refused, and what is wrong, in plain sentences.
8. **Package it.** Produce one installable image and a setup guide, then watch someone who has never seen it install it.

## Tests

| Test | Pass means |
| --- | --- |
| Check the gateway from outside | No pump or login service answers |
| Untrusted machine tries to reach the pump | Refused and logged, and the pump's settings do not change |
| Operator reads the tank level | The reading arrives and matches the local screen |
| Operator tries to change a setting without approval | Refused, with a clear reason |
| Approved change | Works during the approved window, and fails after it closes |
| Expired contractor connects | Refused |
| Login server goes down | The local screen still works, and no new access is granted |
| Internet link is cut | The pump and local screen carry on |
| Gateway loses power | The local screen still controls the pump, and remote access stays closed after restart |
| A newcomer installs it | They finish using only the guide |

## Limits and open questions

- **Not checked yet.** This plan comes from reading documentation and parts of the source code. None of the projects in the parts table has been run for it. The lab uses only its own scripts and the pymodbus library.
- **Login server address.** NetBird's standard setup expects [a publicly reachable server and domain name](https://docs.netbird.io/selfhosted/selfhosted-quickstart). The lab will try a private address first.
- **Hardware.** A real router is needed for step 8, and a real MicroLogix controller only for PCCC work.
