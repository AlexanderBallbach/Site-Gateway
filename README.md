# Site Gateway

A planned open-source kit that turns a small, cheap router into a locked front door for a private network.

It is for places that have equipment to protect and nobody whose job is network security: a pump station, a farm, a workshop, a clinic, a small office or a homelab.

> **Status: early lab prototype.** Build steps 1 and 2 of 8 work against a simulated pump. Nobody can get in remotely yet, not even an approved operator. Do not use anything in this repository to protect a real site.

## Why

Things that were never meant to face the internet often do: controllers, cameras, storage boxes, building systems, admin pages. Usually someone needed remote access, and opening a port or adding a modem was the quick way to get it.

Water systems show where that leads. In July 2026, [more than 100 internet-exposed US water systems were targeted](https://www.secureworld.io/industry-news/cisa-100-water-utilities-targeted). Most commonly, a pump controller was connected directly to a cellular modem. Attackers [changed addresses and passwords](https://www.ic3.gov/PSA/2026/PSA260730.pdf) and locked operators out.

## What it should do

- Block every inbound connection and make only outbound encrypted ones.
- Give each person their own login, with a second factor and an end date, and let them reach only what they need.
- Keep the site working locally when the internet, the login server or the gateway itself is down.
- Show one plain-language page: who can get in, who did, and what is wrong.
- Where the equipment allows it, let people look by default, and require a separate, time-limited approval to change anything.

The first four are the core and should suit any small network. The last needs an add-on for each kind of equipment, because the gateway has to understand what a "change" is. The first add-on planned is for Modbus, a common industrial protocol. The pump station is the first worked example because it is the hardest case we know well enough to test.

## You may not need this

Good open-source tools already cover much of the core:

| Tool | Already does | Consider it if |
| --- | --- | --- |
| [Pangolin](https://github.com/fosrl/pangolin) | Reaches private networks with outbound tunnels and no open ports, and gives each person only what they are allowed | You can run a server. Its [comparison table](https://pangolin.net/llms-full.txt) lists access logs, session time limits and enforced two-factor login only in the Enterprise Edition, which has a commercial license that is free for personal use and for small businesses |
| [NetBird](https://github.com/netbirdio/netbird) | Private network with per-person rules, two-factor login and forced re-login | You are comfortable setting up a server and access rules. This project plans to build on it |
| [NethSecurity](https://nethsecurity.org/) | Firewall with VPN and a friendly interface, made for small and medium businesses | You want a general office firewall |

If one of those fits, use it today. This project is not trying to replace them. What we did not find in one open package is the combination of:

- a finished box that someone who is not a network engineer can install and check
- looking allowed, changing refused, until a second person approves it for a short time
- proof, through repeatable tests, that the site keeps running when the gateway fails

We looked on 24 December 2026, reading documentation and not running these tools, so please correct us.

## Where to look

- [lab/](lab/): a test you can run on one Linux machine, with a simulated pump.
- [PLAN.md](PLAN.md): the prototype, its build steps and its tests.
- [RESEARCH.md](RESEARCH.md): the evidence, other missing tools, and how sure we are.

## Feedback we need most

Please open an issue, especially if you look after a small site or work with the equipment on one.

1. Does something like this already exist as open source?
2. What would stop a place with two or three staff from using it?
3. What equipment would you put behind it, and how do people reach that equipment today? Please describe the kind of equipment only, never a real address, password or network layout.
4. Do you know of an open-source read-only filter for PCCC, the older Rockwell command set used by MicroLogix controllers?
5. What is missing from the [tests](PLAN.md#tests)?

## License

[Apache License 2.0](LICENSE). The research, drafts and code were written with substantial help from AI (Claude).
