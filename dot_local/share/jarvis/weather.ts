// Weather slash command: read the public forecast JSON used by
// https://weather-kevinm.vercel.app and format it for Discord.

const DEFAULT_API_URL = "https://weather-kevinm.vercel.app/api/weather";
const DEFAULT_POSTAL = "M1E4V4";
const DEFAULT_HOURS = 6;
const MAX_HOURS = 12;
const FETCH_TIMEOUT_MS = 15_000;

export type WeatherPoint = {
  time: string;
  temp: number | null;
  feelsLike: number | null;
  condition: string | null;
  windSpeed: number | null;
  windDirection: string | null;
  windGust: number | null;
  humidity: number | null;
  precipProb: number | null;
  precip: number | null;
  conditionCode: number | null;
};

export type WeatherSnapshot = {
  location: { name: string; timezone: string };
  current: WeatherPoint;
  hourly: WeatherPoint[];
  hourlySource: string | null;
};

export type WeatherFetchOptions = {
  hours?: number;
  postal?: string;
  apiUrl?: string;
  fetchImpl?: typeof fetch;
};

type UnknownRecord = Record<string, unknown>;

function record(value: unknown): value is UnknownRecord {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function metric(value: unknown): number | null {
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

function text(value: unknown, max = 200): string | null {
  if (typeof value !== "string") return null;
  const trimmed = value.trim();
  return trimmed && trimmed.length <= max ? trimmed : null;
}

const TIME_PATTERN = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/;

function point(value: unknown): WeatherPoint | null {
  if (!record(value)) return null;
  const time = text(value.time);
  if (!time || !TIME_PATTERN.test(time)) return null;
  return {
    time,
    temp: metric(value.temp),
    feelsLike: metric(value.feelsLike),
    condition: text(value.condition),
    windSpeed: metric(value.windSpeed),
    windDirection: text(value.windDirection, 8),
    windGust: metric(value.windGust),
    humidity: metric(value.humidity),
    precipProb: metric(value.precipProb),
    precip: metric(value.precip),
    conditionCode: metric(value.conditionCode),
  };
}

export function parseWeatherPayload(value: unknown): WeatherSnapshot | null {
  if (!record(value)) return null;
  const location = value.location;
  const name = record(location) ? text(location.name) : null;
  if (!name) return null;
  const timezone = record(location) ? text(location.timezone) ?? "" : "";
  const current = point(value.current);
  if (!current) return null;
  const hourly: WeatherPoint[] = [];
  for (const raw of Array.isArray(value.hourly) ? value.hourly : []) {
    const parsed = point(raw);
    if (parsed) hourly.push(parsed);
  }
  if (!hourly.length) return null;
  return {
    location: { name, timezone },
    current,
    hourly,
    hourlySource: text(value.hourlySource, 40),
  };
}

export function clampHours(value: unknown): number {
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) return DEFAULT_HOURS;
  return Math.min(MAX_HOURS, Math.max(1, Math.floor(parsed)));
}

export async function fetchWeather(options: WeatherFetchOptions = {}): Promise<WeatherSnapshot | null> {
  const hours = clampHours(options.hours ?? DEFAULT_HOURS);
  const postal = options.postal?.trim() || process.env.JARVIS_WEATHER_POSTAL || DEFAULT_POSTAL;
  const apiUrl = options.apiUrl ?? process.env.JARVIS_WEATHER_API_URL ?? DEFAULT_API_URL;
  const doFetch = options.fetchImpl ?? fetch;
  let url: URL;
  try {
    url = new URL(apiUrl);
  } catch {
    console.error("weather api url is invalid:", apiUrl);
    return null;
  }
  url.searchParams.set("postal", postal);
  url.searchParams.set("hours", String(hours));
  try {
    const response = await doFetch(url, { signal: AbortSignal.timeout(FETCH_TIMEOUT_MS) });
    if (!response.ok) {
      console.error(`weather api returned ${response.status}`);
      return null;
    }
    return parseWeatherPayload(await response.json());
  } catch (err) {
    console.error("weather lookup failed:", err);
    return null;
  }
}

function formatNumber(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

function celsius(value: number | null): string | null {
  return value === null ? null : `${formatNumber(value)}°C`;
}

function hourOf(time: string): number | null {
  const match = /T(\d{2}):(\d{2})/.exec(time);
  if (!match) return null;
  return Number(match[1]);
}

function clockEmoji(hour: number): string {
  const faces = ["🕛", "🕐", "🕑", "🕒", "🕓", "🕔", "🕕", "🕖", "🕗", "🕘", "🕙", "🕚"];
  if (hour === 12) return faces[0];
  return faces[hour % 12];
}

function conditionEmoji(condition: string | null, code: number | null, hour: number | null): string {
  if (code !== null) {
    if (code === 0) return hour !== null && (hour < 6 || hour >= 20) ? "🌙" : "☀️";
    if (code <= 2) return "⛅";
    if (code === 3) return "☁️";
    if (code === 45 || code === 48) return "🌫️";
    if (code >= 51 && code <= 57) return "🌦️";
    if (code >= 61 && code <= 67) return "🌧️";
    if (code >= 71 && code <= 77) return "🌨️";
    if (code >= 80 && code <= 82) return "🌦️";
    if (code >= 85 && code <= 86) return "🌨️";
    if (code >= 95) return "⛈️";
  }
  const label = (condition ?? "").toLowerCase();
  if (label.includes("thunder")) return "⛈️";
  if (label.includes("snow") || label.includes("flurr") || label.includes("ice")) return "🌨️";
  if (label.includes("shower") || label.includes("drizzle")) return "🌦️";
  if (label.includes("rain")) return "🌧️";
  if (label.includes("fog") || label.includes("mist") || label.includes("haze")) return "🌫️";
  if (label.includes("cloud") || label.includes("overcast")) return "☁️";
  if (label.includes("mainly") || label.includes("partly") || label.includes("cloudy")) return "⛅";
  if (label.includes("sun") || label.includes("clear")) {
    return hour !== null && (hour < 6 || hour >= 20) ? "🌙" : "☀️";
  }
  return "🌡️";
}

function wind(point: WeatherPoint): string | null {
  if (point.windSpeed === null) return null;
  const direction = point.windDirection ? `${point.windDirection} ` : "";
  return `${direction}${formatNumber(point.windSpeed)} km/h`;
}

function hourlyLine(point: WeatherPoint): string {
  const hour = hourOf(point.time);
  const clock = hour === null ? "🕐" : clockEmoji(hour);
  const time = hour === null ? point.time : point.time.slice(11, 16);
  const icon = conditionEmoji(point.condition, point.conditionCode, hour);
  const parts = [`${clock} **${time}**`];
  const temp = celsius(point.temp);
  parts.push(temp ? `${icon} ${temp}` : icon);
  const feels = celsius(point.feelsLike);
  if (feels) parts.push(`feels ${feels}`);
  if (point.condition) parts.push(point.condition);
  if (point.precipProb !== null) parts.push(`${formatNumber(point.precipProb)}% rain`);
  return parts.join(" · ");
}

export function formatWeatherReport(snapshot: WeatherSnapshot | null, hours: unknown = DEFAULT_HOURS): string {
  if (!snapshot) return "weather unavailable: the weather service returned no data";
  const limit = clampHours(hours);
  const lines = [`🌤 **Weather** · ${snapshot.location.name}`];

  const now: string[] = [];
  const temp = celsius(snapshot.current.temp);
  if (temp) now.push(temp);
  const feels = celsius(snapshot.current.feelsLike);
  if (feels) now.push(`feels ${feels}`);
  if (snapshot.current.condition) now.push(snapshot.current.condition);
  const speed = wind(snapshot.current);
  if (speed) now.push(speed);
  if (snapshot.current.windGust !== null) now.push(`gust ${formatNumber(snapshot.current.windGust)}`);
  if (snapshot.current.precipProb !== null) now.push(`${formatNumber(snapshot.current.precipProb)}% rain`);
  const nowIcon = conditionEmoji(snapshot.current.condition, snapshot.current.conditionCode, hourOf(snapshot.current.time));
  lines.push(now.length ? `${nowIcon} **Now** · ${now.join(" · ")}` : `${nowIcon} **Now**`);

  for (const point of snapshot.hourly.slice(0, limit)) lines.push(hourlyLine(point));
  return lines.join("\n");
}
