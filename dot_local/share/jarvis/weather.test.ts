import { describe, expect, test } from "bun:test";
import { clampHours, fetchWeather, formatWeatherReport, parseWeatherPayload } from "./weather";

const point = (over: Record<string, unknown> = {}) => ({
  time: "2026-12-21T12:00:00-05:00",
  temp: 4,
  feelsLike: 0,
  condition: "A few showers",
  windSpeed: 22,
  windDirection: "W",
  windGust: 44,
  humidity: 69,
  precipProb: 40,
  precip: null,
  conditionCode: null,
  ...over,
});

const payload = (over: Record<string, unknown> = {}) => ({
  location: {
    name: "Scarborough, Toronto, Ontario, Canada",
    latitude: 43.7729744,
    longitude: -79.2576479,
    timezone: "America/Toronto",
  },
  current: point({ time: "2026-12-21T11:30:00-05:00", temp: 3.7, feelsLike: -1.9, condition: null, conditionCode: 0, precipProb: null }),
  currentSource: "open-meteo",
  hourly: [
    point(),
    point({ time: "2026-12-21T13:00:00-05:00", temp: 4, feelsLike: -1 }),
    point({ time: "2026-12-21T15:00:00-05:00", temp: 3, feelsLike: 3, condition: "Mainly sunny", precipProb: 20, conditionCode: null }),
  ],
  hourlySource: "the-weather-network",
  hourlyFetchedAt: "2026-12-21T11:30:13Z",
  hourlyFallbackReason: null,
  ...over,
});

describe("weather command formatting", () => {
  test("formats title, current line and one line per hour", () => {
    const snapshot = parseWeatherPayload(payload());
    expect(snapshot).not.toBeNull();
    const report = formatWeatherReport(snapshot);
    expect(report).toBe(
      [
        "🌤 **Weather** · Scarborough, Toronto, Ontario, Canada",
        "☀️ **Now** · 3.7°C · feels -1.9°C · W 22 km/h · gust 44",
        "🕛 **12:00** · 🌦️ 4°C · feels 0°C · A few showers · 40% rain",
        "🕐 **13:00** · 🌦️ 4°C · feels -1°C · A few showers · 40% rain",
        "🕒 **15:00** · ⛅ 3°C · feels 3°C · Mainly sunny · 20% rain",
      ].join("\n"),
    );
    expect(report.split("\n")).toHaveLength(5);
    expect(report.split("\n").every((line) => line.length <= 100)).toBe(true);
    expect(report).not.toContain("```");
  });

  test("keeps only the requested number of hours and defaults to six", () => {
    const many = Array.from({ length: 12 }, (_, i) =>
      point({ time: `2026-12-21T${String(12 + i).padStart(2, "0")}:00:00-05:00`, temp: 4 - i }),
    );
    const report = formatWeatherReport(parseWeatherPayload(payload({ hourly: many })));
    expect(report.split("\n")).toHaveLength(8);
    expect(report).toContain("**12:00**");
    expect(report).toContain("**17:00**");
    expect(report).not.toContain("**18:00**");
  });

  test("labels the open-meteo fallback source and omits missing fields", () => {
    const snapshot = parseWeatherPayload(
      payload({
        hourlySource: "open-meteo",
        hourlyFetchedAt: null,
        hourlyFallbackReason: "unavailable",
        hourly: [point({ condition: null, temp: null, feelsLike: null, windSpeed: null, windDirection: null, windGust: null, humidity: null, precipProb: null, conditionCode: 61 })],
        current: point({ condition: null, temp: null, feelsLike: null, windSpeed: null, windDirection: null, windGust: null, humidity: null, precipProb: null, precip: null, conditionCode: 61 }),
      }),
    );
    const lines = formatWeatherReport(snapshot).split("\n");
    expect(lines[0]).toBe("🌤 **Weather** · Scarborough, Toronto, Ontario, Canada");
    expect(lines[1]).toBe("🌧️ **Now**");
    expect(lines[2]).toBe("🕛 **12:00** · 🌧️");
    expect(formatWeatherReport(snapshot)).not.toContain("Open-Meteo");
  });

  test("handles missing or malformed service data without throwing", () => {
    expect(formatWeatherReport(null)).toBe("weather unavailable: the weather service returned no data");
    expect(parseWeatherPayload(null)).toBeNull();
    expect(parseWeatherPayload({})).toBeNull();
    expect(parseWeatherPayload({ location: { name: "" }, current: point(), hourly: [] })).toBeNull();
    expect(parseWeatherPayload(payload({ hourly: [{ time: "not-a-time", temp: "hot" }] }))).toBeNull();
  });

  test("drops invalid hourly points but keeps valid ones", () => {
    const snapshot = parseWeatherPayload(payload({ hourly: [{ time: "x" }, point()] }));
    expect(snapshot?.hourly).toHaveLength(1);
    expect(formatWeatherReport(snapshot)).toContain("12:00");
  });
});

describe("weather fetch", () => {
  const respond = (body: unknown, status = 200) =>
    ({ ok: status < 400, status, json: async () => body }) as unknown as Response;

  test("requests the public endpoint with postal and clamped hours", async () => {
    let requested: URL | null = null;
    const snapshot = await fetchWeather({
      hours: 99,
      apiUrl: "https://weather.example.test/api/weather",
      fetchImpl: (async (input: any) => {
        requested = new URL(String(input));
        return respond(payload());
      }) as unknown as typeof fetch,
    });
    expect(snapshot?.location.name).toBe("Scarborough, Toronto, Ontario, Canada");
    expect(requested!.host).toBe("weather.example.test");
    expect(requested!.pathname).toBe("/api/weather");
    expect(requested!.searchParams.get("hours")).toBe("12");
    expect(requested!.searchParams.get("postal")).toBe("M1E4V4");
    expect(clampHours(undefined)).toBe(6);
    expect(clampHours("3")).toBe(3);
    expect(clampHours(0)).toBe(1);
    expect(clampHours(-5)).toBe(1);
  });

  test("returns null on HTTP failure, bad JSON and network errors", async () => {
    const failing = (async () => respond({}, 502)) as unknown as typeof fetch;
    expect(await fetchWeather({ fetchImpl: failing })).toBeNull();
    const garbage = (async () => respond({ unexpected: true })) as unknown as typeof fetch;
    expect(await fetchWeather({ fetchImpl: garbage })).toBeNull();
    const thrown = (async () => {
      throw new Error("offline");
    }) as unknown as typeof fetch;
    expect(await fetchWeather({ fetchImpl: thrown })).toBeNull();
  });
});
