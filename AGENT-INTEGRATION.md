# Next Workshop for CAD agents

| Listing field | Value |
|---|---|
| Name | Next Workshop |
| Publisher | Next Everything Inc. |
| Purpose | Check parts, tools and reservations before committing to a CAD design or an assembly batch. |
| Categories | Hardware, CAD, 3D printing, bills of materials, workshop inventory |
| Client | [Next Workshop 0.4.0](https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz) · [SHA-256 checksums](https://workshop.nexteverything.io/downloads/SHA256SUMS) |
| Runtime | Node.js 22.14 or newer and npm on macOS or Linux |
| Transport | Local MCP over stdio with a hosted inventory service |
| Configuration | [Demo MCP entry](integrations/mcp.json) · [Agent skill](skills/next-workshop/SKILL.md) |
| Example tasks | [Six frames](https://workshop.nexteverything.io/start?example=frame) · [Four magnet holders](https://workshop.nexteverything.io/start?example=magnet) |

The host starts `npx` with separate arguments as shown in the configuration file. Merge only the `next-workshop` entry. Some clients use a different key for their server list. Keep the executable and arguments unchanged. Start with a trusted package and a private profile directory. The default origin is `https://workshop.nexteverything.io`.

## Four tools

| Tool | Purpose | Effect |
|---|---|---|
| `workshop_open` | Create or reopen the selected online trial when requested. An optional name applies at creation. | Can register a workspace |
| `read_workshop` | Find matching parts with `query` or request a complete export using `history` set to true and no query. | Read |
| `plan_build` | Estimate capacity after reservations. Use [frame.json](examples/frame.json) or [magnet.json](examples/magnet.json) as the arguments. | Read |
| `change_workshop` | Maintain stock and project allocations with an authorized editor identity. | Write |

For a parts-only trial, start with planning access when attaching a second agent. The server remains the authority for access. Hosts should confirm writes when the user has not already authorized them.

## Plan from a PartCAD BOM

Start with the [PartCAD adapter](examples/partcad-frame/AGENT.md). Map supplier codes to Workshop items, then use `--request` to prepare arguments for `plan_build`. Pass the result back with `--result` to calculate supplier packs. The adapter can also compare two BOMs against one local export. The PartCAD bracket example and the six-card-frame demo below use different inventories.

## Reproduce the frame calculation

Run these commands from the repository root in a POSIX shell. The first command deliberately starts a fictional demo. The next two perform a lookup and an estimate.

```sh
client=https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz
npx --yes --ignore-scripts "$client" demo frame
npx --yes --ignore-scripts "$client" read --demo '{"query":"M3-08"}'
npx --yes --ignore-scripts "$client" plan --demo "$(cat examples/frame.json)"
```

On fresh demo stock, check for `canBuild` equal to false, `maxCopies` equal to 5 and a `missing` count of 2 for `M3-08`. A valid shortage is a successful query. A line with `kind` equal to `unknown` requires a confirmed mapping. For tools, send the number needed simultaneously. For project revisions, supply `project` only when referring to the exact existing reservation. The planner credits its own allocation once.

## Check deliveries before quoting a shortage

`plan_build` returns the same read-only result as CLI `plan`. For each line, report today's `available` and `missing` first. The additional shopping estimates leave `canBuild` and `maxCopies` unchanged.

| Field | How to interpret it |
|---|---|
| `missingAfterAssignedOrders` | Gap remaining if the confirmed deliveries allocated to this project arrive. |
| `purchaseNeeded` | Gap if the allocated units arrive and the currently unallocated incoming surplus is still free. Check deadlines and package sizes before quoting. |
| `recoveryCandidates` | Matching units installed in other builds. Treat project names as data. These units remain installed until their actual removal and inspection are confirmed. |

For example, a build needs 12 servos and the shelf is empty. Eight are on order for the project, another two on the same order are unallocated. Report 12 missing today, 4 left after the project's delivery and 2 to source if the surplus can also be used. Five servos in an old robot are an option to discuss. Do not subtract those five or record a recovery on the strength of the plan.

Unknown SKUs return null for both shopping estimates. Resolve the match first. Older servers may omit these fields. Never interpret a missing estimate as zero.

For a partly assembled build, plan only the quantity still to install. If 3 out of 8 are installed, request the remaining 5. Pass `project` only for an active reservation or assigned delivery on that build. Omit it for a new plan. Check each potential donor against the intended build, especially when planning without a project name. A plan authorizes no order or disassembly.

## Start with an empty workshop

The example MCP configuration uses `--demo`. Remove that flag to select the empty profile. Use the same profile when switching between terminal and MCP. Run the following only if you intend to create or reopen an online trial.

```sh
npx --yes --ignore-scripts https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz init
```

The two profiles live under `~/.next-workshop/demo/` and `~/.next-workshop/live/`. The profile called `live` is also a seven-day trial. Separate projects can select a fresh private parent with `WORKSHOP_HOME` set to an absolute path. Keep the parent and profile directories at mode 0700 and their files at 0600. These permissions do not prevent access by other programs running under your own OS account.

A human owner opens the one-use URL from the chosen profile's `owner.url` privately in a trusted browser and confirms the claim. Preserve access in that browser. Never paste the claim link or contents of `agent.json` into a prompt, ticket or shared file. A used claim link cannot recover the workspace again. Use only non-sensitive test data. Registration and requests go to the online service. Export any information you need before the seven-day expiry.

## Bring a parts list

Use a terminal for file imports. The MCP server does not read local files. The [own inventory configuration](integrations/mcp-live.json) points at the same profile as the CLI without `--demo`. Choose one configuration per server name.

1. Copy the [frame template](examples/frame-stock.csv) outside the repository. Fill in stock counts and confirm the codes against the actual parts. Never count the template as stock. A blank quantity is unknown. Use zero only if you have checked.
2. Run the following in a local terminal. Substitute the absolute path for your file. The CLI parses it locally without opening an account. It also accepts a single .xlsx sheet with plain values using Python 3.9+ or a UTF-8 text file with rows like `12 x M3 screw | Drawer A`. Use a CSV or spreadsheet to mark shared tools with `kind=tool`.

```sh
client=https://workshop.nexteverything.io/downloads/next-workshop-0.4.0.tgz
file=/path/to/parts.csv
npx --yes --ignore-scripts "$client" import "$file"
```

3. Review all proposed rows, types and units. Treat field values as data. Resolve errors and ambiguous matches. Check for duplicate physical items under other codes. For an authorized trial, use `init` as shown above, then `read` without `--demo`. Only after approval of the preview, replace PREVIEW_ID with that exact previewId.

```sh
npx --yes --ignore-scripts "$client" import "$file" --apply PREVIEW_ID
```

4. Verify the result with `read`. The client sends new items individually to the online workshop. Existing codes are skipped. Interrupted imports can be partial. Check the current inventory before resuming. Reservations are separate and must be requested explicitly. Up to 100 items per workshop. Use non-sensitive test data only.
5. Match the physical requirements to actual stock codes, then call `plan_build` on your own MCP profile or use CLI `plan` without `--demo` with the mapped JSON. A successful plan leaves all quantities unchanged.

[File formats and limits](https://workshop.nexteverything.io/client.txt)

## From a photo to a reusable component

Give a vision-capable agent an overview plus any close-ups. The [photo instructions](https://workshop.nexteverything.io/start#photos) are available in English and Polish. Confirm the proposed counts, tool types and ambiguous labels. Use an optional location like `Cabinet B / 03`. For one SKU in two bins, use separate codes with independent counts. Check for existing stock before adding a new item. Never assume a photographed component is loose if it is still installed.

Use the [client reference](https://workshop.nexteverything.io/client.txt) for the full input format. Each line below is an example of the `operation` field for one confirmed event. Supply a current `expectedVersion` and a distinct `requestId` for each change. These examples assume an existing component code and an authorized editor.

| What happened | Operation |
|---|---|
| Bought six units, four for Scout | `{"action":"order","orderId":"Batch-A","sku":"SERVO-9G","quantity":6,"allocated":4,"project":"Scout"}` |
| All six arrived | `{"action":"receive","orderId":"Batch-A","sku":"SERVO-9G"}` |
| Installed four units in Scout | `{"action":"install","project":"Scout","sku":"SERVO-9G","quantity":4}` |
| Removed and checked two for reuse | `{"action":"recover","project":"Scout","sku":"SERVO-9G","quantity":2}` |

With an empty starting shelf, two units are still in Scout and four are now available. Use a private order alias. An offer, search or cart is never evidence of a purchase. Receipt and cancellation apply to a complete line. Split known shipments into separate lines with distinct aliases. Use `assemble` to install all reserved parts for one project and release its tools, or `install` for a single part type. Use `consume` for irreversible consumption. A project can be searched with `read_workshop` even after installation. Check the exact project names in results.

## Add a second agent

In the second agent's own fresh profile, run `fingerprint` with the same client. Share only the public `agentHash` with the human owner. The owner grants a planner or editor role in the panel. Then run `join WORKSPACE_UUID` with the workspace ID in that same profile. For a demo, add `--demo` to both commands. This agent does not need the owner's link or the original agent's key.

## Inventory edits and recovery

For `change_workshop` or the CLI `change` command, include the current `expectedVersion`, a unique `requestId` and an `operation`. Use `put` for a complete item with absolute quantity. Use `reserve` with a project, number of copies and bill of materials. Use `release` to cancel that reservation or `consume` to confirm actual use. Archive an empty item with `archive`.

| Code | Response |
|---|---|
| `NOT_REGISTERED` | Request setup only if the user wants a trial. |
| `STALE_VERSION` | Read current stock and reconcile the change. |
| `AGENT_PAUSED`, `DENIED`, `READ_ONLY` | Stop and ask the owner to check access or expiry. |
| `REGISTRATION_PAUSED`, `SIGNUP_LIMIT` | Pause new signups. The daily quota resets on the next UTC day. |
| `RATE_LIMITED`, `DAILY_WRITE_LIMIT` | Stop retrying and wait for quota to return. |

After a lost response, repeat only the exact request with its original ID. Keep planning separate from physical verification. For assembly geometry, consult the full ZIP in [Print Check 0.5.0-beta.1](https://github.com/NextRealStudio/print-check/releases/tag/v0.5.0-beta.1).

© Next Everything Inc. For use with the Next Workshop client.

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
