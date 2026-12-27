# What do I still need to buy?

Compare PartCAD bills of materials against Next Workshop. See what fits on today's shelf, what is already coming and how many supplier packs cover the rest. The adapter runs after `pc bom`. It leaves your Build vs Buy choices and inventory alone.

### Try it in 30 seconds

Unzip, open the `frame-demo` folder and run with Python 3.9+ (standard library only). These commands stay offline.

```sh
python3 frame.py
python3 partcad_workshop.py buy.json build.json --same-sku --stock shelf.json
```

The first command reproduces four decisions. The second shows each line for the first row below. Each alternative starts from the same fictional shelf with one bracket kit, four plates, one beam and five screws.

| Other jobs | Buy both brackets | Build both brackets |
|---|---|---|
| No reservations | Get one more kit | Get five screws in one bag |
| One screw set aside | Get one more kit | Get six screws in two bags, four left over |

The two BOMs retain the purchasing fields from [PartCAD feature_bvb](https://github.com/partcad/partcad/tree/a0cfbead967d5120f6bbc8f1dd2562484af57187/examples/feature_bvb), exported with PartCAD 0.10.152. You can also pass the two original files to `frame.py`, buy first, build second.

### Try a kit with two different parts

```sh
python3 partcad_workshop.py mount.json --map mount-map.json --copies 2 --stock mount-stock.json
```

Two mounts need eight screws, eight nuts and two pins. Two screws are free and two nuts are free. Two more nuts are in transit and unallocated. Six screws and four nuts remain to source. **One Maker F-10 kit covers both.** Other sells a pin under the same F-10 code. The pins are already on hand. Two screws installed in an older mount remain a recovery option.

Try three copies. The answer changes to two Maker kits and one Other pin. The kit contents are calculated only for components listed in the BOM.

### Use your own project

1. Export a BOM from a trusted PartCAD project using `pc -q bom --json :my_assembly`. Save the output in a private folder. Export a second variant separately if needed. The adapter never runs CAD code.
2. Generate a map with the first command below. Fill each `workshop` field with a verified stock code, following [mount-map.json](mount-map.json). Check vendor, dimensions, material and pack contents. Use `--same-sku` instead of a map only for verified one-to-one codes without mixed kits.
3. Choose an offline snapshot, MCP or an existing online profile. Use the same reviewed map and copy count throughout. Replace the sample paths below.

```sh
python3 partcad_workshop.py /private/bom.json --inspect > /private/new-map.json
python3 partcad_workshop.py /private/bom.json --map /private/new-map.json --copies 2 --stock /private/stock.json
```

For offline stock, use a fresh, complete, unfiltered JSON response from Workshop 0.3.0 `read` with reservations, installed parts and orders. A filtered response can omit dependencies. Protect exports and results as private. A dash in place of one input file reads JSON from stdin.

### Connect an AI agent

With the existing Next Workshop MCP connection, generate a request locally. Pass the JSON directly to `plan_build` on the intended profile with permission. Feed the matching tool response or its `structuredContent` back to the adapter. See the [agent guide](AGENT.md).

```sh
python3 partcad_workshop.py mount.json --map mount-map.json --copies 2 --request
python3 partcad_workshop.py mount.json --map mount-map.json --copies 2 --result /private/plan.json
```

The example requires NUT, PIN and BOLT in that profile. For the standard online demo, use the separate sample below. Saved responses must come from the same request and profile. They cannot establish freshness or profile identity on their own.

### Use the Workshop CLI directly

Optional. Requires an existing authorized profile and the trusted Next Workshop 0.3.0 CLI on PATH (Node.js 22.14+, macOS or Linux). See [client setup and profiles](https://github.com/NextRealStudio/next-workshop/blob/main/AGENT-INTEGRATION.md). To install in a private tools directory, verify the [client tarball](https://workshop.nexteverything.io/downloads/next-workshop-0.3.0.tgz) against the [published checksum](https://workshop.nexteverything.io/downloads/SHA256SUMS), then run `npm install --ignore-scripts --prefix "$HOME/.local/workshop-tools" ./next-workshop-0.3.0.tgz` and add `$HOME/.local/workshop-tools/node_modules/.bin` to PATH.

```sh
python3 partcad_workshop.py workshop-demo.json --same-sku --copies 6 --workshop demo
python3 partcad_workshop.py /private/bom.json --map /private/new-map.json --workshop live
```

The first command uses a synthetic card-frame BOM matching the standard Workshop demo. On fresh demo stock, five frames fit and two screws are missing for the sixth. One shared tool covers all six. The second uses your own profile. Both use the CLI's read-only `plan` command. Only mapped codes, counts and an optional project label are sent as planning inputs. These arguments can be visible to local process monitors. Credentials stay with the client. No automatic registration, writes, orders, stock transfers or installation. An expired or missing profile fails the request.

### Read the result

- Alternatives follow input order. For an online comparison, use the same profile throughout. A version change stops the comparison. Two alternatives are independent, never a combined order.
- `maxCopies` and `canBuild` use stock available today. Tools count simultaneous workstations. Use `--project` only for the exact existing reservation or assigned delivery, and request only remaining work.
- `missing` is today's gap. `purchaseNeeded` assumes allocated and currently free deliveries arrive. Check dates before relying on them. `shopping` groups packs by vendor and SKU. `spare` counts extra pieces from those packs. Recovery never reduces a purchase automatically.
- Exit 0 means a valid plan (`ready`, `await_delivery`, or `source`) or a successful conversion. Exit 3 means verify unknown codes. The affected alternative has null capacity and shopping. Exit 2 means invalid input or a failed call. Never interpret either error as an empty shopping list.
- Supported hardware rows have vendor, SKU, positive integer count and count_per_sku. Software is counted separately and excluded. Mixed kits need item_in_sku labels and distinct Workshop codes. No substitution between suppliers, currency estimates or compatibility checks. Up to 100 mapped lines, 100,000 units per line per copy and 100,000 copies. Each local JSON input is limited to 4 MiB.

Run `python3 test_adapter.py` for offline regression tests. This standalone adapter does not install a supplier plugin in PartCAD.

© Next Everything Inc.
