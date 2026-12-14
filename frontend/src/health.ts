export async function isServiceReady(): Promise<boolean> {
  try {
    const response = await fetch("/api/v1/health", { cache: "no-store" });
    return response.ok && (await response.json()).status === "ok";
  } catch {
    return false;
  }
}
