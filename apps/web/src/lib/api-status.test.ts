import assert from "node:assert/strict";
import { test } from "node:test";

import { getApiStatus } from "./api-status.ts";

const reply = (status: number, body: string) => async () => new Response(body, { status });

test("reports every dependency when the API is ready", async () => {
  const body = JSON.stringify({ status: "ok", checks: { database: "ok", queue: "ok" } });
  assert.deepEqual(await getApiStatus("http://api.test", reply(200, body)), {
    reachable: true,
    checks: { database: "ok", queue: "ok" },
  });
});

test("a 503 means the API is up but a dependency is not", async () => {
  const body = JSON.stringify({ status: "unavailable", checks: { database: "unavailable" } });
  assert.deepEqual(await getApiStatus("http://api.test", reply(503, body)), {
    reachable: true,
    checks: { database: "unavailable" },
  });
});

for (const [name, fetcher] of Object.entries({
  "a server error": reply(500, "{}"),
  "a page that is not JSON": reply(200, "<html>"),
  "an unexpected shape": reply(200, JSON.stringify({ checks: { database: "maybe" } })),
  "a network failure": async () => {
    throw new TypeError("fetch failed");
  },
})) {
  test(`${name} counts as unreachable`, async () => {
    assert.deepEqual(await getApiStatus("http://api.test", fetcher), { reachable: false });
  });
}
