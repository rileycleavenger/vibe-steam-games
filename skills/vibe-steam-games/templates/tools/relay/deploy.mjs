// `npm run deploy`: wrangler deploy, after the tests, with game.json's Steam app id. Not a bare `npx wrangler deploy`: that
// would leave the id out, and the relay would stop checking Steam tickets without a word.
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const here = fileURLToPath(new URL(".", import.meta.url));
const left = readFileSync(new URL("wrangler.toml", import.meta.url), "utf8").match(/FILL_IN_\w+/g);
if (left) {
	console.error("wrangler.toml still has", left.join(", "));
	process.exit(1);
}
if (spawnSync(process.execPath, ["test_relay.mjs"], { cwd: here, stdio: "inherit" }).status !== 0) process.exit(1);
const app = Number(JSON.parse(readFileSync(new URL("../../game.json", import.meta.url), "utf8")).steam_app_id);
const args = ["wrangler", "deploy", ...(app && app !== 480 ? ["--var", `STEAM_APP_ID:${app}`] : []), ...process.argv.slice(2)];
process.exit(spawnSync("npx", args, { cwd: here, stdio: "inherit", shell: process.platform === "win32" }).status ?? 1);
