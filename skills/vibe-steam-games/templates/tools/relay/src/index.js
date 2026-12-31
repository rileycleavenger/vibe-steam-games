// {{NAME}}'s relay: a Cloudflare Worker (free plan) between the game and where its reports go, so no key is ever in the game.
//
//   POST /v1/report                  a player's bug report (JSON, 16 KB): a work item in Azure DevOps; answers its id and a
//                                    key for its two files
//   PUT  /v1/report/<id>/screenshot  a JPEG, 1 MB at most, with X-Upload-Key; once
//   PUT  /v1/report/<id>/log         the log's last part, text, 256 KB at most, the same way
//   POST /v1/session                 one run's numbers (JSON, 8 KB), from a player who agreed: a row in D1
//   GET  /v1/config                  what the game reads at its start
//
// Once a day (the cron): old counts and rows deleted, reports past 90 days deleted from Azure DevOps for good, that token
// checked, and a reminder filed and emailed 30 days, 7 days and 0 days before a token in tokens.json runs out. The email is
// a Sentry event in the environment "ops": make an alert there that mails you.
//
// Secrets (npx wrangler secret put <NAME>): SALT (32+ random characters), ADO_TOKEN (Work Items: read, write), SENTRY_DSN,
// and once the game has its own Steam app STEAM_WEB_API_KEY. Vars are in wrangler.toml.
//
// Privacy, by design: a player's address is never read, hashed or kept. Senders are counted by a random id the game makes on
// its PC (or the Steam ID Steam confirms), hashed with a secret salt and the day, and the hashes are deleted after a day.

import TOKENS from "./tokens.json";

const CATEGORIES = ["Gameplay", "Visual", "Audio", "Network", "Performance", "Crash", "Other"];
const LIMITS = { report: 16 * 1024, session: 8 * 1024, screenshot: 1024 * 1024, log: 256 * 1024, text: 4000, contact: 200 };
const STATE_KEYS = ["version", "map", "net_mode", "match_id", "ping_ms", "loss_pct", "fps", "cpu", "gpu", "memory_gb", "os", "graphics", "resolution"];
// (n a number, b a yes or no, s a short text; anything else in a summary is dropped. Add your game's own here)
const SESSION_KEYS = { version: "s", minutes: "n", closed_well: "b", crashed: "b", matches_hosted: "n", matches_joined: "n", net_failures: "n", ensures: "n", errors: "n", fps_avg: "n", fps_low: "n", quality: "s" };

export default {
	async fetch(request, env) {
		try {
			return await route(request, env);
		} catch (e) {
			console.log("relay error", e && e.stack ? e.stack : String(e));
			return json({ error: "relay failed" }, 500);
		}
	},
	// (each part fails alone, and the reminders come before the deletes: nothing that goes wrong stops the emails)
	async scheduled(event, env) {
		await safely("old rows", () => tidyRows(env));
		const old = (await safely("old reports", () => oldReports(env))) || { works: null, ids: [] };
		await safely("reminders", () => remind(env, old.works));
		await safely("deletes", () => deleteReports(env, old.ids));
	},
};

async function route(request, env) {
	if (!env.SALT || !env.ADO_TOKEN) return json({ error: "the relay isn't set up" }, 503);
	const path = new URL(request.url).pathname.replace(/\/+$/, "");
	if (request.method === "GET" && path === "/v1/config") return json({ crash_sample_rate: Number(env.CRASH_SAMPLE_RATE ?? 1) });
	if (request.method === "POST" && path === "/v1/report") return report(request, env);
	if (request.method === "POST" && path === "/v1/session") return session(request, env);
	const part = path.match(/^\/v1\/report\/(R-[0-9A-Z]{8})\/(screenshot|log)$/);
	if (request.method === "PUT" && part) return upload(request, env, part[1], part[2]);
	return json({ error: "not found" }, 404);
}

// ------------------------------------------------------------------ who sent it, and the limits
const hex = (bytes) => [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
const today = () => new Date().toISOString().slice(0, 10);

async function sender(request, env) {
	let who;
	if (env.STEAM_WEB_API_KEY && env.STEAM_APP_ID) {
		const steamId = await checkSteamTicket(env, request.headers.get("X-Steam-Ticket") || "");
		if (!steamId) return null;
		who = "steam|" + steamId;
	} else {
		const id = request.headers.get("X-Sender") || "";
		if (!/^[0-9a-f]{32}$/.test(id)) return null;
		who = "pc|" + id;
	}
	return hex(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${env.SALT}|${who}|${today()}`))));
}

/** The Steam ID behind a ticket the game got from GetAuthTicketForWebApi("{{SLUG}}-relay"), or null. */
async function checkSteamTicket(env, ticket) {
	if (!/^[0-9a-fA-F]{16,5120}$/.test(ticket)) return null;
	const u = new URL("https://partner.steam-api.com/ISteamUserAuth/AuthenticateUserTicket/v1/");
	u.search = new URLSearchParams({ key: env.STEAM_WEB_API_KEY, appid: env.STEAM_APP_ID, ticket, identity: "{{SLUG}}-relay" });
	const r = await fetch(u);
	if (!r.ok) return null;
	const p = (await r.json())?.response?.params;
	return p && p.result === "OK" && !p.vacbanned && !p.publisherbanned ? p.steamid : null;
}

/** Counts it against the sender's day and everyone's day; false once either is full. */
async function admit(env, kind, code, perSender, perDay) {
	const day = today();
	const all = await env.DB.prepare("SELECT COALESCE(SUM(n), 0) AS n FROM counts WHERE day = ? AND kind = ?").bind(day, kind).first();
	const mine = await env.DB.prepare("SELECT n FROM counts WHERE day = ? AND kind = ? AND sender = ?").bind(day, kind, code).first();
	if (all.n >= perDay || (mine && mine.n >= perSender)) return false;
	await env.DB.prepare("INSERT INTO counts (day, kind, sender, n) VALUES (?, ?, ?, 1) ON CONFLICT (day, kind, sender) DO UPDATE SET n = n + 1")
		.bind(day, kind, code).run();
	return true;
}

async function readObject(request, max) {
	if (Number(request.headers.get("Content-Length") || 0) > max) return { refuse: json({ error: "too large" }, 413) };
	const text = await request.text();
	if (text.length > max) return { refuse: json({ error: "too large" }, 413) };
	try {
		const value = JSON.parse(text);
		if (value && typeof value === "object" && !Array.isArray(value)) return { value };
	} catch {}
	return { refuse: json({ error: "not a JSON object" }, 400) };
}

// ------------------------------------------------------------------ bug reports
const clean = (v, max) => (typeof v === "string" ? v.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").slice(0, max).trim() : "");
const escapeHtml = (t) => t.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

async function report(request, env) {
	const body = await readObject(request, LIMITS.report);
	if (body.refuse) return body.refuse;
	const r = body.value;
	const text = clean(r.text, LIMITS.text);
	if (!CATEGORIES.includes(r.category)) return json({ error: "no such category" }, 400);
	if (!text) return json({ error: "nothing written" }, 400);
	const code = await sender(request, env);
	if (!code) return json({ error: "sender not accepted" }, 403);
	if (!(await admit(env, "report", code, Number(env.REPORTS_PER_SENDER ?? 5), Number(env.REPORTS_PER_DAY ?? 300))))
		return json({ error: "too many reports today" }, 429);
	const state = {};
	for (const k of STATE_KEYS) if (r.state?.[k] !== undefined && r.state[k] !== null) state[k] = clean(String(r.state[k]), 200);
	const contact = clean(r.contact, LIMITS.contact);
	const alphabet = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
	const id = "R-" + [...crypto.getRandomValues(new Uint8Array(8))].map((b) => alphabet[b & 31]).join("");
	const line = text.split("\n")[0].slice(0, 80);
	const html = `<p><b>${id}</b>, a player's report (${escapeHtml(r.category)}).</p><pre>${escapeHtml(text)}</pre>` +
		(contact ? `<p>Contact, in the player's words: ${escapeHtml(contact)}</p>` : "") +
		`<table>${Object.entries(state).map(([k, v]) => `<tr><td>${k}</td><td>${escapeHtml(v)}</td></tr>`).join("")}</table>` +
		"<p>The relay deletes this item 90 days after it was made.</p>";
	const item = await createWorkItem(env, [env.WORK_ITEM_TYPE || "Bug", "Issue", "Task"], `[Player ${r.category}] ${line}`,
		`player-report; ${r.category}; ${(state.version || "unknown version").replace(/[;,]/g, " ")}`, html);
	if (!item) return json({ error: "the report couldn't be filed: try later" }, 502);
	const key = hex(crypto.getRandomValues(new Uint8Array(16)));
	await env.DB.prepare("INSERT INTO reports (id, created, work_item, upload_key, parts) VALUES (?, ?, ?, ?, '')").bind(id, Date.now(), item, key).run();
	return json({ id, upload_key: key });
}

const ado = (env) => `https://dev.azure.com/${encodeURIComponent(env.ADO_ORG)}/${encodeURIComponent(env.ADO_PROJECT)}/_apis/wit`;
const adoHeaders = (env, type) => ({ Authorization: "Basic " + btoa(":" + env.ADO_TOKEN), "Content-Type": type });

/** A work item of the first of `types` the project has: its id, or null. */
async function createWorkItem(env, types, title, tags, html) {
	const fields = [["System.Title", title], ["System.Tags", tags], ["System.Description", html], ["Microsoft.VSTS.TCM.ReproSteps", html]]
		.map(([name, value]) => ({ op: "add", path: "/fields/" + name, value }));
	for (const type of new Set(types)) {
		// (Repro Steps is what a Bug shows; a type without the field refuses the whole item: once more without it)
		for (const attempt of [fields, fields.slice(0, 3)]) {
			const r = await fetch(`${ado(env)}/workitems/$${encodeURIComponent(type)}?api-version=7.1`, {
				method: "POST", headers: adoHeaders(env, "application/json-patch+json"), body: JSON.stringify(attempt),
			});
			if (r.status === 200) return (await r.json()).id;  // (203 is a sign-in page: a dead token)
			const why = (await r.text()).slice(0, 200);
			console.log(`work item ${type}: ${r.status} ${why}`);
			if ([203, 401, 403].includes(r.status)) return null;
			if (!/field/i.test(why)) break;
		}
	}
	return null;
}

async function upload(request, env, id, part) {
	const row = await env.DB.prepare("SELECT work_item, upload_key, parts FROM reports WHERE id = ?").bind(id).first();
	if (!row || request.headers.get("X-Upload-Key") !== row.upload_key) return json({ error: "no such report" }, 403);
	if (row.parts.split(",").includes(part)) return json({ error: "already sent" }, 409);
	const length = Number(request.headers.get("Content-Length") || 0);
	if (!length) return json({ error: "length required" }, 411);
	if (length > LIMITS[part]) return json({ error: "too large" }, 413);
	if (!(request.headers.get("Content-Type") || "").startsWith(part === "log" ? "text/plain" : "image/jpeg")) return json({ error: "wrong type" }, 415);
	// (streamed through: the free plan's 10 ms of CPU isn't spent reading it)
	const file = await fetch(`${ado(env)}/attachments?fileName=${id}-${part}.${part === "log" ? "txt" : "jpg"}&api-version=7.1`, {
		method: "POST", headers: { ...adoHeaders(env, "application/octet-stream"), "Content-Length": String(length) }, body: request.body, duplex: "half",
	});
	if (!file.ok) return json({ error: "the file couldn't be filed" }, 502);
	const link = await fetch(`${ado(env)}/workitems/${row.work_item}?api-version=7.1`, {
		method: "PATCH", headers: adoHeaders(env, "application/json-patch+json"),
		body: JSON.stringify([{ op: "add", path: "/relations/-", value: { rel: "AttachedFile", url: (await file.json()).url } }]),
	});
	if (!link.ok) return json({ error: "the file couldn't be linked" }, 502);
	await env.DB.prepare("UPDATE reports SET parts = parts || ? WHERE id = ?").bind(part + ",", id).run();
	return json({ ok: true });
}

// ------------------------------------------------------------------ run summaries
async function session(request, env) {
	const body = await readObject(request, LIMITS.session);
	if (body.refuse) return body.refuse;
	const code = await sender(request, env);
	if (!code) return json({ error: "sender not accepted" }, 403);
	if (!(await admit(env, "session", code, Number(env.SESSIONS_PER_SENDER ?? 50), Number(env.SESSIONS_PER_DAY ?? 20000))))
		return json({ error: "too many today" }, 429);
	const kept = {};
	for (const [k, kind] of Object.entries(SESSION_KEYS)) {
		const v = body.value[k];
		if (kind === "n" && typeof v === "number" && Number.isFinite(v)) kept[k] = Math.max(-1e6, Math.min(1e6, v));
		if (kind === "b" && typeof v === "boolean") kept[k] = v;
		if (kind === "s" && typeof v === "string") kept[k] = clean(v, 80);
	}
	await env.DB.prepare("INSERT INTO sessions (received, data) VALUES (?, ?)").bind(Date.now(), JSON.stringify(kept)).run();
	return json({ ok: true });
}

// ------------------------------------------------------------------ once a day
async function safely(what, run) {
	try {
		return await run();
	} catch (e) {
		console.log(`${what} failed:`, e && e.stack ? e.stack : String(e));
		return null;
	}
}

const KEEP_MS = 90 * 86400000;

async function tidyRows(env) {
	await env.DB.prepare("DELETE FROM counts WHERE day < ?").bind(today()).run();
	await env.DB.prepare("DELETE FROM reports WHERE created < ?").bind(Date.now() - KEEP_MS).run();
	await env.DB.prepare("DELETE FROM sessions WHERE received < ?").bind(Date.now() - KEEP_MS).run();
}

/** Players' reports past 90 days, and whether Azure DevOps took the token: true, false, or null (not known today). */
async function oldReports(env) {
	const r = await fetch(`${ado(env)}/wiql?api-version=7.1`, {
		method: "POST", headers: adoHeaders(env, "application/json"),
		body: JSON.stringify({ query: "SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'player-report' AND [System.CreatedDate] < @Today - 90" }),
	});
	if ([203, 401, 403].includes(r.status)) return { works: false, ids: [] };
	if (!r.ok) return { works: null, ids: [] };
	return { works: true, ids: ((await r.json()).workItems || []).map((w) => w.id) };
}

/** 20 a day (the free plan allows 50 requests a run). A token that may not delete for good moves them to the recycle bin. */
async function deleteReports(env, ids) {
	for (const id of ids.slice(0, 20)) {
		const del = (query) => fetch(`${ado(env)}/workitems/${id}?${query}api-version=7.1`, { method: "DELETE", headers: adoHeaders(env, "application/json") });
		let r = await del("destroy=true&");
		if (r.status === 403) r = await del("");
		console.log(`old report ${id}: deleted (${r.status})`);
	}
}

async function remind(env, adoWorks) {
	const day = today();
	if (adoWorks === false)
		await toSentry(env, `The Azure DevOps token stopped working (${day}): players' reports aren't being filed`, "Renew it: tokens.json says how.", ["token-dead", day]);
	const done = async (key) => !!(await env.DB.prepare("SELECT key FROM reminders WHERE key = ?").bind(key).first());
	const mark = (key) => env.DB.prepare("INSERT OR IGNORE INTO reminders (key, sent) VALUES (?, ?)").bind(key, Date.now()).run();
	const tokens = env.TOKENS_TEST ? JSON.parse(env.TOKENS_TEST) : TOKENS.tokens;
	for (const t of tokens) {
		if (!t.expires) continue;
		const days = Math.round((Date.parse(t.expires + "T00:00:00Z") - Date.parse(day + "T00:00:00Z")) / 86400000);
		if (!/^\d{4}-\d\d-\d\d$/.test(t.expires) || Number.isNaN(days)) {
			await toSentry(env, `tokens.json: the date of "${t.name}" isn't YYYY-MM-DD`, String(t.expires), ["token-date", t.name, day]);
			continue;
		}
		const stage = days <= 0 ? "0" : days <= 7 ? "7" : days <= 30 ? "30" : null;
		if (!stage) continue;
		// (the board and the email each once per stage, on their own: one that fails is tried again tomorrow)
		const key = `${t.name}|${t.expires}|${stage}`;
		const title = days > 0 ? `Renew ${t.name}: it runs out ${t.expires}, in ${days} days` : `Renew ${t.name}: it ran out ${t.expires}`;
		await safely(key, async () => {
			if (adoWorks !== false && !(await done(key + "|board")) && (await createWorkItem(env, ["Issue", "Task"], title, "token-renewal", escapeHtml(t.renew || "")))) await mark(key + "|board");
			if (!(await done(key + "|mail")) && (await toSentry(env, title, t.renew || "", ["token-renewal", key]))) await mark(key + "|mail");
		});
	}
}

/** An event in Sentry's environment "ops". True once Sentry has it. */
async function toSentry(env, title, text, fingerprint) {
	const m = (env.SENTRY_DSN || "").match(/^https:\/\/([0-9a-f]+)@([^/]+)\/(\d+)$/);
	if (!m) {
		console.log("no SENTRY_DSN:", title);
		return false;
	}
	const id = hex(crypto.getRandomValues(new Uint8Array(16)));
	const event = { event_id: id, timestamp: Date.now() / 1000, platform: "other", level: "warning", logger: "relay", environment: "ops", message: { formatted: `${title}. ${text}` }, fingerprint };
	const r = await fetch(`https://${m[2]}/api/${m[3]}/envelope/?sentry_version=7&sentry_key=${m[1]}`, {
		method: "POST", headers: { "Content-Type": "application/x-sentry-envelope" },
		body: `${JSON.stringify({ event_id: id, sent_at: new Date().toISOString() })}\n{"type":"event"}\n${JSON.stringify(event)}\n`,
	});
	if (!r.ok) console.log("sentry:", r.status);
	return r.ok;
}

function json(value, status = 200) {
	return new Response(JSON.stringify(value), { status, headers: { "Content-Type": "application/json" } });
}
