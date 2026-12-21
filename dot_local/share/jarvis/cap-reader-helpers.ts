export function validSavedId(value: unknown): string | null {
  if (typeof value === "string" && /^\d+$/.test(value) && BigInt(value) > 0n && BigInt(value) < 1n << 64n) {
    return value;
  }
  if (typeof value === "bigint" && value > 0n && value < 1n << 64n) return value.toString();
  return null;
}

export function isNetworkish(error: unknown): boolean {
  const e = error as any;
  return Boolean(
    e && (e.code || e.status || e.httpStatus || e.name === "HTTPError" || e.name === "NotFound" || e instanceof TypeError),
  );
}
