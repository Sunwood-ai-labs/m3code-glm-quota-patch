import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const file = resolve(process.argv[2], "apps/server/src/provider/Drivers/zaiQuota.ts");
const { quotaZaiV4 } = await import(pathToFileURL(file));
const env = { ANTHROPIC_BASE_URL: "https://api.z.ai/api/anthropic", ANTHROPIC_AUTH_TOKEN: "fixture-only" };
const environment = Object.entries(env).map(([name, value]) => ({ name, value }));
const scope = { instanceId: "claude_glm", enabled: true, environment };
const clock = () => Date.UTC(2026, 11, 30);
const url = "https://api.z.ai/api/monitor/usage/quota/limit";
let count = 0;
let attempts = 0;
const rows = [
  { type: "TOKENS_LIMIT", unit: 3, number: 5, percentage: 28, nextResetTime: clock() + 3600000 },
  { type: "CREDIT_LIMIT", unit: 6, number: 1, percentage: 39 },
  { type: "TIME_LIMIT", unit: 5, number: 1, percentage: 12 },
];
async function probe(limits, options = {}, source = scope) {
  const requests = [];
  const result = await quotaZaiV4(source, env, {}, async (address, init) => {
    requests.push([address, init.method, init.redirect, init.credentials, init.headers.Authorization]);
    attempts++;
    return {
      url, status: 200, headers: new Headers({ "content-type": "application/json" }),
      json: async () => ({ data: { limits } }), ...options,
    };
  }, clock);
  for (const request of requests) {
    assert.deepEqual(request, [url, "GET", "error", "omit", env.ANTHROPIC_AUTH_TOKEN]);
  }
  assert(!JSON.stringify(result).includes(env.ANTHROPIC_AUTH_TOKEN));
  count++;
  return result;
}
const first = await probe(rows);
assert.deepEqual(first.windows.map(w => [w.kind, 100 - w.usedPercent]),
  [["session", 72], ["weekly", 61], ["monthly", 88]]);
assert.equal(first.windows[0].resetsAt, "2026-12-30T01:00:00.000Z");
assert.equal(first.windows[1].resetsAt, undefined);
for (const percentage of [0, 54, 100]) {
  assert.equal((await probe([{ ...rows[0], percentage }])).windows[0].usedPercent, percentage);
}
for (const percentage of [null, undefined, -1, 101, "0", NaN]) {
  assert.equal((await probe([{ ...rows[0], percentage }])).unavailable.reason, "probeFailed");
}
for (const bad of [[], [rows[0], rows[0]], [{ ...rows[0], nextResetTime: clock() }]]) {
  assert.equal((await probe(bad)).unavailable.reason, "probeFailed");
}
for (const options of [{ status: 503 }, { redirected: true }, { url: "https://example.invalid/" },
  { headers: new Headers({ "content-type": "text/plain" }) }, { json: async () => null }]) {
  assert.equal((await probe(rows, options)).unavailable.reason, "probeFailed");
}
const before = attempts;
for (const overrides of [{ enabled: false }, { instanceId: "other" }, { environment: [] },
  { environment: [...environment, environment[0]] }]) {
  assert.equal((await probe(rows, {}, { ...scope, ...overrides })).unavailable.reason, "unsupported");
}
assert.equal(attempts, before);
console.log(count, "offline probes passed");
import { readFileSync } from "node:fs";
const fixture = JSON.parse(readFileSync(new URL("./cases.json", import.meta.url), "utf8"));
for (const item of fixture.cases) {
  const now = Date.parse(fixture.clock) + (item.clockOffsetMs ?? 0);
  const limits = item.limits.map(({ resetOffsetMs, ...row }) => ({
    ...row,
    ...(resetOffsetMs === undefined ? {} : { nextResetTime: resetOffsetMs === null ? null : now + resetOffsetMs }),
  }));
  const spec = item.response ?? {};
  const request = async () => {
    if (spec.reject) throw new Error(spec.reject);
    return {
      status: spec.status ?? 200,
      redirected: spec.redirected ?? false,
      url: spec.url ?? url,
      headers: new Headers({ "content-type": spec.contentType ?? "application/json" }),
      json: async () => spec.body ?? { code: 200, success: true, data: { limits } },
    };
  };
  const source = key => ({ ...fixture.base[key], ...item.overrides?.[key] });
  const actual = await quotaZaiV4(source("scope"), source("env"), source("settings"), request, () => now);
  assert.equal(actual.checkedAt, new Date(now).toISOString(), item.id);
  assert.deepEqual({
    unavailable: actual.unavailable?.reason ?? null,
    windows: actual.windows.map(w => [w.id, w.usedPercent, w.resetsAt ?? null, w.windowDurationMins ?? null]),
  }, item.expect, item.id);
}
console.log(fixture.cases.length, "fixture reads passed");
