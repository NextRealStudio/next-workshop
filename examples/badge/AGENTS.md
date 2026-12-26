# Magnetic badge example

- Start with the requested quantity and `bom.csv`. The two printed pieces are separate from the hardware plan. Blank stock is unknown. A single hex key serves one station.
- For an authorized inventory lookup, use an already connected [Next Workshop](https://github.com/NextRealStudio/next-workshop) profile. Verify SKU mappings and pass `plan.json` to `plan_build`, adjusting copies in memory. Report capacity after reservations, shortages and unknowns. Without a connection, use supplied local counts and state any missing reservation data.
- If asked to verify insertion, use the configured [Print Check kit](https://github.com/NextRealStudio/print-check/releases/tag/v0.5.0-beta.1) on `left.json` and `right.json` separately. Report scope and actual results. Distinguish dimensional estimates from executed checks.
- Do not install software, register, upload files, change stock, reserve parts, edit files or print without authorization. Keep private profiles and owner links out of the project.
