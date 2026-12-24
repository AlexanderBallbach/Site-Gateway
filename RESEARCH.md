# Research notes

Searches were done on 24 December 2026.

## Why water systems are so exposed

A programmable logic controller (PLC) is the small computer that runs pumps and valves. The July 2026 attacks mostly used controllers that were reachable from the open internet.

- **Scale:** CISA, the US cybersecurity agency, saw [more than 100 internet-exposed water systems targeted in July](https://www.secureworld.io/industry-news/cisa-100-water-utilities-targeted), most commonly PLCs connected directly to a cellular modem.
- **Effects:** The FBI received reports of [loss of pressure and flooding](https://www.ic3.gov/PSA/2026/PSA260730.pdf).
- **No exploit needed:** Forescout said the effects [could be achieved without exploiting a vulnerability](https://thehackernews.com/2026/08/over-4400-rockwell-plcs-exposed-online.html?m=0). It counted 2,844 exposed Rockwell controllers in the US on August 3, across all industries.
- **Hidden connections:** CISA warned that modems fitted by vendors or installers [may be undocumented and missed by routine scans](https://content.govdelivery.com/accounts/USDHSCISA/bulletins/422e63c).
- **Few staff:** Utilities serving under 10,000 people are [more than 90% of about 50,000 US community water systems](https://www.facilitiesdive.com/news/water-cybersecurity-mdr-services-def-con-franklin/827804/).
- **Unusable help:** A DEF CON Franklin report found that most free vendor offers to small utilities [came with expensive hardware or a consultant](https://www.cybersecuritydive.com/news/water-cybersecurity-def-con-franklin-outcomes/826517/).

## Tools that seem to be missing

The order is a judgment, weighing harm prevented against what a small project could build.

| Rank | Missing tool | What exists today | What is missing |
| --- | --- | --- | --- |
| 1 | Site gateway kit | [OpenZiti](https://github.com/openziti/ziti), [NetBird](https://github.com/netbirdio/netbird), [Pangolin](https://github.com/fosrl/pangolin), [NethSecurity](https://nethsecurity.org/), [conduitgate](https://github.com/jkobierczynski/conduitgate) | One installable package for a cheap router, made for people who are not network engineers, with changes refused until approved |
| 2 | Controller backup and change alarm | Commercial products such as [Copia](https://www.copia.io/git-based-source-control); a new project, [plc-backup-and-version-manager](https://github.com/zenvosoft/plc-backup-and-version-manager) | A proven open tool that keeps an offline copy of the program and warns when the running one differs |
| 3 | Federation between private networks | Single-network tools such as [Headscale](https://github.com/juanfont/headscale) | A way for two independently run networks to share one service without merging |
| 4 | Forgotten-modem finder | Shodan, Censys and CISA's free scanning | A guided site walk and bill check that finds modems nobody wrote down, then tests only those the owner confirms |
| 5 | Small-site monitor | [Malcolm](https://cisagov.github.io/Malcolm/docs/system-requirements.html), which needs at least 8 processor cores and 24 GB of memory | A low-power box that reports changes in plain sentences |
| 6 | Home device rulebook | [IoT Inspector](https://github.com/nyu-mlab/iot-inspector-client); [MUD Manager](https://github.com/CiscoDevNet/MUD-Manager) | Shared, community-checked rules that a home router applies, so a camera reaches only what it needs |

## An internet of intranets

The longer-term idea is that each site is its own private network, and shares only chosen services with others. The missing piece is federation between networks run by different people.

- Headscale deliberately supports [a single private network](https://github.com/juanfont/headscale).
- An OpenZiti developer said in February 2025 that linking separate networks was [not supported or being worked on](https://openziti.discourse.group/t/connecting-openziti-controllers/4034).
- [headmesh](https://github.com/headmesh-dev/headmesh), a pre-release project, offers temporary sharing between separate organizations on one server. Its documentation does not mention linking separately run servers.

Private networks reduce exposure but do not make the devices inside safe. A stolen laptop is already past the door.

## How sure this is

- The attack facts come from government notices and news reports, linked above.
- "Missing" means it was not found in web and GitHub searches on one day. Corrections are welcome.
- Pangolin overlaps most with the site gateway. It already offers outbound-only site connections and access for outside contractors. The README lists what still seems to be missing.
- For conduitgate, containd and headmesh, the documentation was read but nothing was run. Most other small projects were judged from their GitHub listings.
- Whether NetBird or OpenZiti has since added federation was not confirmed.
