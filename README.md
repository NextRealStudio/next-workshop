# Next Workshop

**Plan a build with the hardware you actually have.** Next Workshop helps a CAD agent check stock, account for other projects’ reservations and calculate how many complete assemblies you can make.

[Try the frame example](https://nexteverything-workshop.vercel.app/start?example=frame) · [Try the magnet example](https://nexteverything-workshop.vercel.app/start?example=magnet) · [Agent integration](AGENT-INTEGRATION.md)

> Can I build six card frames today? Each needs four M3 × 8 mm screws, four nuts and a shared hex key.

There are 32 screws in the drawer. Another job has 10 set aside. The remaining 22 cover **five frames** with two screws left over. To finish the sixth, get **two more screws**. One hex key serves the whole batch when you work at one station.

## Run a seven-day demo

Use Node.js 22.14 or newer and npm on macOS or Linux. Review the [versioned client](https://nexteverything-workshop.vercel.app/downloads/next-workshop-0.1.0.tgz) and [SHA-256 checksums](https://nexteverything-workshop.vercel.app/downloads/SHA256SUMS) before running downloaded software. Both commands explicitly create or reopen the same private online demo on this profile. They plan against fictional stock and leave quantities unchanged.

```sh
npx --yes https://nexteverything-workshop.vercel.app/downloads/next-workshop-0.1.0.tgz demo frame
npx --yes https://nexteverything-workshop.vercel.app/downloads/next-workshop-0.1.0.tgz demo magnet
```

| Example | Fresh demo result | Input for plan_build | CAD files |
|---|---|---|---|
| Six card frames | Five complete sets. Two screws short. | [frame.json](examples/frame.json) | [Frame ZIP](https://nexteverything-workshop.vercel.app/downloads/frame-cad.zip) |
| Four magnet holders | Three complete sets. One block magnet short. | [magnet.json](examples/magnet.json) | [Holder ZIP](https://nexteverything-workshop.vercel.app/downloads/magnet-cad.zip) |

The holder needs two 10 × 3 × 2 mm magnets. Seven of the twelve in stock are available. The examples in this repository are direct planning requests using demo SKUs. The CAD projects describe requirements in physical units. Map those specifications to stock identifiers in your own workshop before planning.

## Connect your agent

1. Review the [MCP configuration](integrations/mcp.json). Merge its server entry into a compatible client. It runs locally over stdio and communicates with the online Next Workshop service. The example uses the separate demo profile.
2. Run an example above, or ask the agent to set up a seven-day demo using `workshop_open`. Merely starting MCP, reading stock or planning a batch does not register a workspace.
3. Optionally install the [Next Workshop skill](skills/next-workshop/SKILL.md) with the [Skills CLI](https://www.skills.sh/docs/cli).

```sh
npx skills add NextRealStudio/next-workshop --skill next-workshop
```

The skill provides instructions. The MCP connection provides the four tools. Once both are available, try a normal design request.

> Check how many holders I can make with two 10 × 3 × 2 mm magnets each. Account for other projects and leave inventory unchanged.

## Check the shape separately

If the only available magnet is longer, the holder may need a wider pocket. For local assembly checks use the **full print-check-kit-0.5.0-beta.1.zip** from [Print Check 0.5.0-beta.1](https://github.com/NextRealStudio/print-check/releases/tag/v0.5.0-beta.1). Follow the ZIP’s assembly setup instructions. Check the actual hardware, seating and retention on a physical test piece before committing to a batch.

## Owner access and data

The public pilot is free for 90 days. Each workspace lasts seven days from registration, even after the owner links it. [Data and access limits](https://nexteverything-workshop.vercel.app/start#privacy). Use non-sensitive test data. Registration and operations send data to the hosted service. A human owner can privately open the one-time link in `~/.next-workshop/demo/owner.url` to claim the demo. Keep that file and `agent.json` out of chat, source control and shared folders. The [integration guide](AGENT-INTEGRATION.md) covers an empty trial, additional agents and inventory changes.

© Next Everything Inc. These materials help users configure and use the Next Workshop client. This repository contains the guides, skill and examples.
