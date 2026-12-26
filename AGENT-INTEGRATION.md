# Next Workshop for CAD agents

| Listing field | Value |
|---|---|
| Name | Next Workshop |
| Publisher | Next Everything Inc. |
| Purpose | Check parts, tools and reservations before committing to a CAD design or an assembly batch. |
| Categories | Hardware, CAD, 3D printing, bills of materials, workshop inventory |
| Client | [Next Workshop 0.1.0](https://nexteverything-workshop.vercel.app/downloads/next-workshop-0.1.0.tgz) · [SHA-256 checksums](https://nexteverything-workshop.vercel.app/downloads/SHA256SUMS) |
| Runtime | Node.js 22.14 or newer and npm on macOS or Linux |
| Transport | Local MCP over stdio with a hosted inventory service |
| Configuration | [Demo MCP entry](integrations/mcp.json) · [Agent skill](skills/next-workshop/SKILL.md) |
| Example tasks | [Six frames](https://nexteverything-workshop.vercel.app/start?example=frame) · [Four magnet holders](https://nexteverything-workshop.vercel.app/start?example=magnet) |

The host starts `npx` with separate arguments as shown in the configuration file. Merge only the `next-workshop` entry. Some clients use a different key for their server list. Keep the executable and arguments unchanged. Start with a trusted package and a private profile directory. The default origin is `https://nexteverything-workshop.vercel.app`.

## Four tools

| Tool | Purpose | Effect |
|---|---|---|
| `workshop_open` | Create or reopen the selected online trial when requested. An optional name applies at creation. | Can register a workspace |
| `read_workshop` | Find matching parts with `query` or request a complete export using `history` set to true and no query. | Read |
| `plan_build` | Estimate capacity after reservations. Use [frame.json](examples/frame.json) or [magnet.json](examples/magnet.json) as the arguments. | Read |
| `change_workshop` | Maintain stock and project allocations with an authorized editor identity. | Write |

For a parts-only trial, start with planning access when attaching a second agent. The server remains the authority for access. Hosts should confirm writes when the user has not already authorized them.

## Reproduce the frame calculation

Run these commands from the repository root in a POSIX shell. The first command deliberately starts a fictional demo. The next two perform a lookup and an estimate.

```sh
client=https://nexteverything-workshop.vercel.app/downloads/next-workshop-0.1.0.tgz
npx --yes "$client" demo frame
npx --yes "$client" read --demo '{"query":"M3-08"}'
npx --yes "$client" plan --demo "$(cat examples/frame.json)"
```

On fresh demo stock, check for `canBuild` equal to false, `maxCopies` equal to 5 and a `missing` count of 2 for `M3-08`. A valid shortage is a successful query. A line with `kind` equal to `unknown` requires a confirmed mapping. For tools, send the number needed simultaneously. For project revisions, supply `project` only when referring to the exact existing reservation. The planner credits its own allocation once.

## Start with an empty workshop

The example MCP configuration uses `--demo`. Remove that flag to select the empty profile. Use the same profile when switching between terminal and MCP. Run the following only if you intend to create or reopen an online trial.

```sh
npx --yes https://nexteverything-workshop.vercel.app/downloads/next-workshop-0.1.0.tgz init
```

The two profiles live under `~/.next-workshop/demo/` and `~/.next-workshop/live/`. The profile called `live` is also a seven-day trial. Separate projects can select a fresh private parent with `WORKSHOP_HOME` set to an absolute path. Keep the parent and profile directories at mode 0700 and their files at 0600. These permissions do not prevent access by other programs running under your own OS account.

A human owner opens the one-use URL from the chosen profile's `owner.url` privately in a trusted browser and confirms the claim. Preserve access in that browser. Never paste the claim link or contents of `agent.json` into a prompt, ticket or shared file. A used claim link cannot recover the workspace again. Use only non-sensitive test data. Registration and requests go to the online service. Export any information you need before the seven-day expiry.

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
