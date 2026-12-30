// The relay's whole behaviour in a second, with nothing installed: Node's own SQLite stands in for D1, and fetch is replaced
// by stand-ins for Azure DevOps, Sentry and Steam, so no test ever reaches a real service.   node test_relay.mjs   (Node 22.13+)
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { DatabaseSync } from "node:sqlite";

// (Wrangler takes `import TOKENS from "./tokens.json"` as it is and Node doesn't: the file's text put in its place)
const read = (name) => readFileSync(new URL(name, import.meta.url), "utf8");
const source = read("src/index.js").replace(/^import TOKENS from .*$/m, () => `const TOKENS = ${read("src/tokens.json")};`);
const relay = (await import("data:text/javascript;base64," + Buffer.from(source).toString("base64"))).default;

function database() {
	const db = new DatabaseSync(":memory:");
	db.exec(read("schema.sql"));
	const bound = (sql, args) => ({
		bind: (...a) => bound(sql, a),
		first: async () => db.prepare(sql).get(...args) ?? null,
		run: async () => db.prepare(sql).run(...args),
	});
	return { prepare: (sql) => bound(sql, []), rows: (sql) => db.prepare(sql).all(), exec: (sql) => db.exec(sql) };
}

let calls, answer;
globalThis.fetch = async (url, init = {}) => {
	const body = typeof init.body === "string" ? init.body : init.body ? Buffer.from(await new Response(init.body).arrayBuffer()) : "";
	const call = { url: String(url), method: init.method || "GET", headers: init.headers || {}, body };
	calls.push(call);
	const [status, value] = answer(call) || [200, { id: 41, url: "https://files.invalid/1", workItems: [] }];
	return new Response(JSON.stringify(value), { status, headers: { "Content-Type": "application/json" } });
};
const quiet = console.log;
const env = (more = {}) => {
	calls = [];
	answer = () => null;
	return { DB: database(), SALT: "test", ADO_TOKEN: "test", ADO_ORG: "org", ADO_PROJECT: "proj", SENTRY_DSN: "https://abc123@sentry.invalid/7", TOKENS_TEST: "[]", ...more };
};
const SENDER = "0123456789abcdef".repeat(2);
const send = (e, method, path, body, headers = {}) => {
	const text = typeof body === "string" ? body : JSON.stringify(body);
	return relay.fetch(new Request("https://relay.invalid" + path, { method, body: method === "GET" ? undefined : text, duplex: "half",
		headers: { "X-Sender": SENDER, ...(method === "GET" ? {} : { "Content-Length": String(Buffer.byteLength(text)) }), ...headers } }), e);
};
const good = { category: "Visual", text: "The door <b>flickers</b>\nsecond line", contact: "me", state: { version: "0.1.0 (abc)", fps: 60, home: "C:/Users/someone" } };
const inDays = (n) => new Date(Date.now() + n * 86400000).toISOString().slice(0, 10);

const tests = {
	async "not set up: 503"() {
		assert.equal((await send(env({ SALT: "" }), "POST", "/v1/report", good)).status, 503);
		assert.equal((await send(env({ ADO_TOKEN: "" }), "GET", "/v1/config")).status, 503);
	},
	async "config and unknown paths"() {
		const e = env({ CRASH_SAMPLE_RATE: "0.5" });
		assert.deepEqual(await (await send(e, "GET", "/v1/config")).json(), { crash_sample_rate: 0.5 });
		assert.equal((await send(e, "GET", "/v1/reports")).status, 404);
	},
	async "a report is filed, escaped, and only known state goes with it"() {
		const e = env();
		const r = await send(e, "POST", "/v1/report", good);
		assert.equal(r.status, 200);
		const { id, upload_key } = await r.json();
		assert.match(id, /^R-[0-9A-Z]{8}$/);
		assert.match(upload_key, /^[0-9a-f]{32}$/);
		assert.match(calls[0].url, /^https:\/\/dev\.azure\.com\/org\/proj\/_apis\/wit\/workitems\/\$Bug\?/);
		const sent = calls[0].body;
		const shown = JSON.parse(sent).find((f) => f.path.endsWith("System.Description")).value;
		assert.ok(shown.includes("&lt;b&gt;flickers") && !shown.includes("<b>flickers"), "the player's text isn't HTML");
		assert.ok(sent.includes("player-report; Visual; 0.1.0 (abc)"));
		assert.ok(!sent.includes("C:/Users"), "a state key that isn't known is dropped");
	},
	async "bad reports are refused and file nothing"() {
		const e = env();
		assert.equal((await send(e, "POST", "/v1/report", "not json")).status, 400);
		assert.equal((await send(e, "POST", "/v1/report", { ...good, category: "Nonsense" })).status, 400);
		assert.equal((await send(e, "POST", "/v1/report", { ...good, text: "  " })).status, 400);
		assert.equal((await send(e, "POST", "/v1/report", { ...good, text: "x".repeat(20000) })).status, 413);
		assert.equal((await send(e, "POST", "/v1/report", good, { "X-Sender": "me" })).status, 403);
		assert.equal(calls.length, 0);
	},
	async "each sender's and the day's limit"() {
		const e = env({ REPORTS_PER_SENDER: "2", REPORTS_PER_DAY: "3" });
		const other = { "X-Sender": "f".repeat(32) };
		assert.equal((await send(e, "POST", "/v1/report", good)).status, 200);
		assert.equal((await send(e, "POST", "/v1/report", good)).status, 200);
		assert.equal((await send(e, "POST", "/v1/report", good)).status, 429);
		assert.equal((await send(e, "POST", "/v1/report", good, other)).status, 200);
		assert.equal((await send(e, "POST", "/v1/report", good, other)).status, 429);
		assert.ok(!JSON.stringify(e.DB.rows("SELECT * FROM counts")).includes(SENDER), "the sender's id isn't kept as it is");
	},
	async "a project without Bugs gets an Issue, without the field it lacks"() {
		const e = env();
		answer = (c) => c.url.includes("$Bug") ? [404, { message: "no such type" }] : c.body.includes("ReproSteps") ? [400, { message: "Cannot find field ReproSteps" }] : null;
		assert.equal((await send(e, "POST", "/v1/report", good)).status, 200);
		assert.deepEqual(calls.map((c) => c.url.match(/\$(\w+)/)[1]), ["Bug", "Issue", "Issue"]);
	},
	async "Azure DevOps down or refusing: 502, so the game keeps the report"() {
		const e = env();
		for (const status of [203, 401, 500]) {
			answer = () => [status, { message: "no" }];
			assert.equal((await send(e, "POST", "/v1/report", good)).status, 502);
		}
	},
	async "the screenshot and log: with the key, once, of the right size and type"() {
		const e = env();
		const { id, upload_key } = await (await send(e, "POST", "/v1/report", good)).json();
		const put = (part, body, type, key = upload_key) => send(e, "PUT", `/v1/report/${id}/${part}`, body, { "Content-Type": type, "X-Upload-Key": key });
		assert.equal((await put("log", "hello", "text/plain", "wrong")).status, 403);
		assert.equal((await put("log", "hello", "image/jpeg")).status, 415);
		assert.equal((await put("log", "x".repeat(256 * 1024 + 1), "text/plain")).status, 413);
		calls = [];
		assert.equal((await put("log", "hello", "text/plain; charset=utf-8")).status, 200);
		assert.equal(String(calls[0].body), "hello");
		assert.equal(calls[1].method, "PATCH");
		assert.equal((await put("log", "again", "text/plain")).status, 409);
		assert.equal((await put("screenshot", "jpeg", "image/jpeg")).status, 200);
	},
	async "a run's summary: known keys of the right kind only"() {
		const e = env();
		assert.equal((await send(e, "POST", "/v1/session", { version: "0.1.0", minutes: 12.5, crashed: false, ensures: "3", name: "someone" })).status, 200);
		assert.deepEqual(JSON.parse(e.DB.rows("SELECT data FROM sessions")[0].data), { version: "0.1.0", minutes: 12.5, crashed: false });
	},
	async "with Steam's key, only a ticket Steam accepts"() {
		const e = env({ STEAM_WEB_API_KEY: "k", STEAM_APP_ID: "123" });
		assert.equal((await send(e, "POST", "/v1/session", {})).status, 403);
		answer = (c) => [200, { response: { params: { result: "OK", steamid: "1", vacbanned: false, publisherbanned: c.url.includes("bb") } } }];
		assert.equal((await send(e, "POST", "/v1/session", {}, { "X-Steam-Ticket": "aa".repeat(16) })).status, 200);
		assert.equal((await send(e, "POST", "/v1/session", {}, { "X-Steam-Ticket": "bb".repeat(16) })).status, 403);
	},
	async "daily: old rows go, old reports are deleted, new rows stay"() {
		const e = env();
		await send(e, "POST", "/v1/report", good);
		e.DB.exec("INSERT INTO counts VALUES ('2020-01-01', 'report', 'x', 1); INSERT INTO sessions VALUES (1, '{}'); INSERT INTO reports VALUES ('R-OLD', 1, 5, 'k', '')");
		calls = [];
		answer = (c) => c.url.includes("/wiql") ? [200, { workItems: [{ id: 5 }] }] : c.url.includes("destroy") ? [403, {}] : null;
		await relay.scheduled({}, e);
		assert.equal(e.DB.rows("SELECT * FROM counts").length, 1);
		assert.equal(e.DB.rows("SELECT * FROM sessions").length, 0);
		assert.equal(e.DB.rows("SELECT * FROM reports").length, 1);
		assert.deepEqual(calls.filter((c) => c.method === "DELETE").map((c) => c.url.includes("destroy")), [true, false]);
	},
	async "daily: a reminder once per stage, on the board and by email"() {
		const e = env({ TOKENS_TEST: JSON.stringify([{ name: "far", expires: inDays(60) }, { name: "near", expires: inDays(5), renew: "do this" }, { name: "none", expires: "" }]) });
		await relay.scheduled({}, e);
		await relay.scheduled({}, e);
		assert.equal(calls.filter((c) => c.url.includes("$Issue")).length, 1);
		const mails = calls.filter((c) => c.url.includes("sentry.invalid/api/7/envelope"));
		assert.equal(mails.length, 1);
		assert.ok(mails[0].body.includes("Renew near") && mails[0].body.includes("do this"));
	},
	async "daily: a dead token is emailed even so, and a bad date said"() {
		const e = env({ TOKENS_TEST: JSON.stringify([{ name: "typo", expires: "12/30/2027" }]) });
		answer = (c) => c.url.includes("dev.azure.com") ? [401, {}] : null;
		await relay.scheduled({}, e);
		const mails = calls.filter((c) => c.url.includes("sentry.invalid")).map((c) => c.body);
		assert.equal(mails.length, 2);
		assert.ok(mails[0].includes("stopped working") && mails[1].includes("typo"));
	},
	async "nothing of a player's address is read"() {
		assert.doesNotMatch(read("src/index.js"), /CF-Connecting-IP|X-Forwarded-For|X-Real-IP|request\.cf\b/i);
	},
	async "tokens.json reads"() {
		assert.ok(Array.isArray(JSON.parse(read("src/tokens.json")).tokens));
	},
};

let failed = 0;
for (const [name, run] of Object.entries(tests)) {
	console.log = () => {};
	let why = null;
	try {
		await run();
	} catch (e) {
		why = e;
	}
	console.log = quiet;
	console.log(why ? `FAIL ${name}\n     ${why.stack}` : `ok   ${name}`);
	failed += why ? 1 : 0;
}
console.log(`${Object.keys(tests).length} tests, ${failed} failed`);
process.exit(failed ? 1 : 0);
