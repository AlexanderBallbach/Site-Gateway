# Site Gateway

A planned open-source kit that turns a small, cheap router into a locked front door for one pump station or water plant.

> **Status: early lab prototype.** Build steps 1 and 2 of 8 work against a simulated pump. Nobody can get in remotely yet, not even an approved operator. Do not use anything in this repository to protect a real site.

## Why

In July 2026, [more than 100 internet-exposed US water systems were targeted](https://www.secureworld.io/industry-news/cisa-100-water-utilities-targeted). Most commonly, a pump controller was connected directly to a cellular modem. Attackers [changed addresses and passwords](https://www.ic3.gov/PSA/2026/PSA260730.pdf) and locked operators out.

Many small utilities have only a few staff and nobody working on security. Good open-source tools exist, but most are built for network engineers. This project aims to package them so an operator can install and run the result.

## What it should do

- Block every inbound connection and make only outbound encrypted ones.
- Give each person their own login, with a second factor and an end date.
- Allow reading by default. Changing anything needs a separate, time-limited approval.
- Keep the site working locally when the internet, the login server or the gateway itself is down.
- Show one plain-language page: who can get in, who did, and what is wrong.

## Where to look

- [lab/](lab/): a test you can run on one Linux machine, with a simulated pump.
- [PLAN.md](PLAN.md): the prototype, its build steps and its tests.
- [RESEARCH.md](RESEARCH.md): the evidence, other missing tools, and how sure we are.

## Feedback we need most

Please open an issue, especially if you run a small utility or work with industrial controllers.

1. Does something like this already exist as open source?
2. What would stop a utility with two or three staff from using it?
3. Do you know of an open-source read-only filter for PCCC, the older Rockwell command set used by MicroLogix controllers?
4. What is missing from the [tests](PLAN.md#tests)?

Please do not post addresses, passwords or network details of a real site.

## License

[Apache License 2.0](LICENSE). The research, drafts and code were written with substantial help from AI (Claude).
