# Next Workshop

**Plan a build with the hardware you actually have.** Next Workshop helps a CAD agent check stock, account for other projects’ reservations and calculate how many complete assemblies you can make.

[Try the frame example](https://workshop.nexteverything.io/start?example=frame) · [Try the magnet example](https://workshop.nexteverything.io/start?example=magnet) · [Agent integration](AGENT-INTEGRATION.md)

> Can I build six card frames today? Each needs four M3 × 8 mm screws, four nuts and a shared hex key.

There are 32 screws in the drawer. Another job has 10 set aside. The remaining 22 cover **five frames** with two screws left over. To finish the sixth, get **two more screws**. One hex key serves the whole batch when you work at one station.

## Save shopping preferences

[Set up your profile](https://workshop.nexteverything.io/shopping) and [compare delivered prices](https://workshop.nexteverything.io/cart). A browser profile stays in that browser until removed or its site data is cleared. For local agents on macOS and Linux, run the editor below in your own terminal. Open the private address it prints within 15 minutes. Keep that address out of chat. The editor saves directly to this computer.

```sh
npx --yes --ignore-scripts https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz shopping edit
```

Local agents share preferences within the same OS account and Workshop home. This feature is independent of the seven-day pilot. No account or network is needed after installation. Browser and agent profiles are separate. To transfer preferences, download the profile and import it in the other editor. Delete copies you no longer need. Never provide an address, login, card or key.

- Use `next-workshop shopping show` or non-demo MCP `read_shopping_profile` only for authorized shopping work. No file is created by a lookup. The file is stored in the user's private Workshop home, outside demo and live credentials.
- With explicit permission, use `next-workshop shopping save workshop-shopping.json` for first setup. For replacement append the current revision. MCP `save_shopping_profile` takes the entire `profile` plus `expectedRevision`. Merge unchanged settings first. Stop and re-read on conflict. Use `next-workshop shopping clear REVISION` to remove local preferences when asked.
- Valid fields are a two-letter `destination`, verified `memberships` for PL, exact `preferredSellers`, allowed `deliveryMethods` (locker, point, courier) and `maxDeliveryDays` in calendar days. Leave unconfirmed benefits unset. No subscription is bought or renewed.
- The [Next Everything cart skill](https://github.com/NextEverything/skills) reads the same local profile. Store preferences break price ties. Allowed methods and deadlines filter offers. Use confirmed delivery estimates including dispatch time. Never book forecasts or order automatically.

## Compare PartCAD build and buy options

[Run the PartCAD example](examples/partcad-frame/) · [Download the adapter ZIP](https://github.com/NextRealStudio/next-workshop/releases/download/partcad-v0.1.0/partcad-frame-demo.zip) · [Instructions for agents](examples/partcad-frame/AGENT.md)

In the PartCAD example, building two brackets takes ten screws. With five on hand, setting aside one screw for another job doubles the order from one bag to two. Run `python3 frame.py` in the example folder to see why. The example uses fictional stock and runs offline. For your own build, pass a `pc bom --json` export to the adapter and plan against a local snapshot or an existing Workshop profile.

## Start with a drawer

Take a photo of one drawer. Add close-ups of labels and tell your AI agent which views overlap. [Copy the photo request](https://workshop.nexteverything.io/start#photos) and attach the photos to your agent. Review the proposed list once. Your vision provider sees the attachments. Workshop receives structured stock data only. Location labels are optional.

> These are the same six servos in two photos. The screwdriver is a shared tool. Save new items in Drawer B3 after I review them. Check for matches first.

[Track orders and builds](https://workshop.nexteverything.io/start#orders) as you go. An agent with permission can record a purchase from a confirmation. It can show what is in transit, how much is already promised and which parts are inside older builds. Parts are counted back in stock after a confirmed recovery. The pilot has no checkout and does not monitor mail in the background. Use non-sensitive test data. Save a private export before the seven-day expiry.

## Run a seven-day demo

Use Node.js 22.14 or newer and npm on macOS or Linux. Review the [versioned client](https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz) and [SHA-256 checksums](https://workshop.nexteverything.io/downloads/SHA256SUMS) before running downloaded software. Both commands explicitly create or reopen the same private online demo on this profile. They plan against fictional stock and leave quantities unchanged.

```sh
npx --yes --ignore-scripts https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz demo frame
npx --yes --ignore-scripts https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz demo magnet
```

| Example | Fresh demo result | Input for plan_build | CAD files |
|---|---|---|---|
| Six card frames | Five complete sets. Two screws short. | [frame.json](examples/frame.json) | [Frame ZIP](https://workshop.nexteverything.io/downloads/frame-cad-0.3.0.zip) |
| Four magnet holders | Three complete sets. One block magnet short. | [magnet.json](examples/magnet.json) | [Holder ZIP](https://workshop.nexteverything.io/downloads/magnet-cad-0.3.0.zip) |

The holder needs two 10 × 3 × 2 mm magnets. Seven of the twelve in stock are available. The examples in this repository are direct planning requests using demo SKUs. The CAD projects describe requirements in physical units. Map those specifications to stock identifiers in your own workshop before planning.

## Check your own parts

[Plan a batch](https://workshop.nexteverything.io/start#my-parts) with your own inventory. Pick a project and quantity, then give your agent the request. You can point it at a local CSV, Excel workbook or text list.

The [frame](examples/frame-stock.csv) and [magnet holder](examples/magnet-stock.csv) templates leave quantities blank. Enter the physical counts, including any units already reserved. Keep the filled file outside this repository. For Excel, use a single .xlsx sheet with values only and Python 3.9+.

```sh
npx --yes --ignore-scripts https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz import /path/to/parts.csv
```

The client previews the rows locally. [Review and save](AGENT-INTEGRATION.md#bring-a-parts-list) to your own seven-day trial if you want to use these items for planning. Existing SKUs are skipped. Use the [own inventory MCP configuration](integrations/mcp-live.json) for this profile.

## Connect your agent

1. Review the [MCP configuration](integrations/mcp.json). Merge its server entry into a compatible client. It runs locally over stdio and communicates with the online Next Workshop service. The example uses the separate demo profile.
2. Run an example above, or ask the agent to set up a seven-day demo using `workshop_open`. Merely starting MCP, reading stock or planning a batch does not register a workspace.
3. Optionally install the [Next Workshop skill](skills/next-workshop/SKILL.md) with the [Skills CLI](https://www.skills.sh/docs/cli).

```sh
npx skills add NextRealStudio/next-workshop --skill next-workshop
```

The skill provides instructions. The MCP connection provides the four tools. Once both are available, try a normal design request.

> Check how many holders I can make with two 10 × 3 × 2 mm magnets each. Account for other projects and leave inventory unchanged.

## Start with an OpenSCAD project

The [magnetic badge](examples/badge/) combines screws, nuts, magnets and a shared tool. Its parts list, empty inventory template and six-copy plan use the same codes. You can try it from the [project ZIP](https://workshop.nexteverything.io/downloads/badge-cad-0.3.0.zip). Keep filled inventory sheets outside the project. Verify both magnet paths before fitting the cover.

## Check the shape separately

If the only available magnet is longer, the holder may need a wider pocket. For local assembly checks use the **full print-check-kit-0.5.0-beta.1.zip** from [Print Check 0.5.0-beta.1](https://github.com/NextRealStudio/print-check/releases/tag/v0.5.0-beta.1). Follow the ZIP’s assembly setup instructions. Check the actual hardware, seating and retention on a physical test piece before committing to a batch.

## Owner access and data

The public pilot is free for 90 days. Each workspace lasts seven days from registration, even after the owner links it. [Data and access limits](https://workshop.nexteverything.io/start#privacy). Use non-sensitive test data. Registration and operations send data to the hosted service. A human owner can privately open the one-time link in `~/.next-workshop/demo/owner.url` to claim the demo. Keep that file and `agent.json` out of chat, source control and shared folders. The [integration guide](AGENT-INTEGRATION.md) covers an empty trial, additional agents and inventory changes.

© Next Everything Inc. These materials help users configure and use the Next Workshop client. This repository contains the guides, skill and examples.
