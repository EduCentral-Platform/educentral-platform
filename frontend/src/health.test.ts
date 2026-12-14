import { afterEach, expect, it, vi } from "vitest";
import { isServiceReady } from "./health";

afterEach(() => vi.unstubAllGlobals());

it("comprueba el estado de la API", async () => {
  const fetchMock = vi.fn().mockResolvedValue(Response.json({ status: "ok" }));
  vi.stubGlobal("fetch", fetchMock);
  expect(await isServiceReady()).toBe(true);
  expect(fetchMock).toHaveBeenCalledWith("/api/v1/health", { cache: "no-store" });
});

it("detecta una base no disponible", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 503 })));
  expect(await isServiceReady()).toBe(false);
});

it("detecta una API inaccesible", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
  expect(await isServiceReady()).toBe(false);
});
