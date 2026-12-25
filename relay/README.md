# Sentinel prices

The connection that brings live perpetuals prices into Sentinel's private page, from **Bitunix** and **Hyperliquid**.

The page may only talk to the connectors in your Claude account, and Bitunix has none, so this is a small one of your own. It reads public prices and nothing else. It holds no key, knows no account and has no way to place an order.

## Set it up, about five minutes

**1. Put it online with Vercel (free)**

1. Open [this link](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Ffolahanduh%2Fsentinel%2Ftree%2Fmain%2Frelay&project-name=sentinel-prices&repository-name=sentinel-prices) and sign in to Vercel. It copies this folder into a new repository of yours called `sentinel-prices`.
2. Press **Create** or **Deploy**, and wait until it says it is done.
3. Open the project and copy the address under **Domains**, such as `sentinel-prices.vercel.app`. The longer address with random letters may ask visitors to sign in, so do not use that one.

If the link does not work: open https://vercel.com/new, choose the `sentinel` repository, press **Edit** next to **Root Directory**, choose `relay`, and press **Deploy**.

Open the address in your browser. You should see `"name":"Sentinel prices","ok":true`.

**2. Add it to Claude**

1. Open https://claude.ai/customize/connectors and choose to add a custom connector.
2. Name: `Sentinel prices`, spelled exactly like that, because the page looks for this name.
3. Address: the one you copied with `/mcp` at the end, such as `https://sentinel-prices.vercel.app/mcp`.
4. If it asks about signing in, choose that no sign-in is needed.

**3. Allow it on the page**

Open Sentinel, go to **Trading**, press **Try again**, and allow it when Claude asks.

Claude's free plan has room for one custom connector.

## Good to know

- Anyone who finds the address can read the same public prices, and nothing more.
- Without it the desk still works: the morning run gets Bitunix's prices by itself and catches up on every candle.
- Bitunix sends finished candles only, so the live price comes separately, in `now`.
- To try it on your computer: `node relay/server.js`, then http://localhost:8140. The tests are in `tests/relay.test.js`.

| File | What it does |
|---|---|
| `perps.js` | Reads the exchanges. The morning run uses the same file, so both see the same prices |
| `api/mcp.js` | The connector: one tool, `get_candles` |
| `vercel.json` | Tells Vercel where the connector is |
| `server.js` | Runs it on your own computer |
