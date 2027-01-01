export type ServiceState = "ok" | "unavailable";

export type ApiStatus =
  | { reachable: true; checks: Record<string, ServiceState> }
  | { reachable: false };

const UNREACHABLE: ApiStatus = { reachable: false };

function parseChecks(body: unknown): Record<string, ServiceState> | null {
  if (typeof body !== "object" || body === null || !("checks" in body)) return null;
  const { checks } = body;
  if (typeof checks !== "object" || checks === null) return null;
  const valid = Object.values(checks).every(
    (state) => state === "ok" || state === "unavailable",
  );
  return valid ? (checks as Record<string, ServiceState>) : null;
}

/** Ask the API what it can reach. A 503 is still an answer: the API is up, a dependency is not. */
export async function getApiStatus(
  baseUrl: string,
  fetcher: typeof fetch = fetch,
): Promise<ApiStatus> {
  try {
    const response = await fetcher(new URL("/ready", baseUrl), {
      cache: "no-store",
      // Longer than the API's own 3-second limit, so a slow dependency is not shown as a dead API.
      signal: AbortSignal.timeout(6000),
    });
    if (response.status !== 200 && response.status !== 503) return UNREACHABLE;
    const checks = parseChecks(await response.json());
    return checks ? { reachable: true, checks } : UNREACHABLE;
  } catch {
    return UNREACHABLE;
  }
}
