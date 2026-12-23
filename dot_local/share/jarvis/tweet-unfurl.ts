/**
 * SaucyBot-style Twitter/X unfurl for the Jarvis Discord bridge.
 *
 * Behavior ported from SaucyBot (Sn0wCrack/saucybot-discord, branch v2, commit
 * 3fe150a7d6), MIT licensed: SaucyBot/Site/Twitter/FxTwitter.cs,
 * SaucyBot/Library/Sites/Twitter/FxTwitterClient.cs,
 * SaucyBot/Services/MessageManager.cs and SaucyBot/Library/Constants.cs.
 *
 * Adds English auto-translation on top of the SaucyBot rules. Tweet data comes
 * only from the key-less FxEmbed status API. No X credentials, no scraping, no
 * cookies.
 */

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

/** SaucyBot's Twitter embed color, #1DA1F2. */
export const TWEET_EMBED_COLOR = 0x1da1f2;

/** SaucyBot's Twitter footer icon (Constants.cs). */
export const TWITTER_ICON_URL =
  "https://images-ext-1.discordapp.net/external/bXJWV2Y_F3XSra_kEqIYXAAsI3m1meckfLhYuWzxIfI/https/abs.twimg.com/icons/apple-touch-icon-192x192.png";

/** Discord embed limits. */
export const MAX_EMBEDS_PER_MESSAGE = 4;
export const MAX_EMBED_BODY_CHARS = 4096;
export const MAX_EMBED_TOTAL_CHARS = 6000;

/** SaucyBot assumes 10 MB; Discord tiers 0 and 1 match that. */
export const DEFAULT_MAX_UPLOAD_BYTES = 10_485_760;

const FX_API_BASE = "https://api.fxtwitter.com";
const FX_USER_AGENT =
  "JarvisDiscordBridge/1.0 (tweet-unfurl; +https://github.com/Kevin-Mok/linux-config)";
const TRANSLATION_MODEL = "opencode-go/deepseek-v4.1-flash#low";
const TRANSLATION_TIMEOUT_MS = 30_000;
const TRANSLATION_INSTRUCTION =
  "Translate this X post from {language} to English. Keep line breaks, @mentions, #hashtags, URLs and emojis unchanged. Output only the translation.";
export const DENY_ALL_PERMISSIONS = JSON.stringify({
  permissions: [{ action: "*", resource: "*", effect: "deny" }],
});

// ---------------------------------------------------------------------------
// Link parsing
// ---------------------------------------------------------------------------

export type TweetLink = {
  /** Matched URL exactly as it appeared in the message. */
  url: string;
  screenName: string;
  id: string;
};

/**
 * SaucyBot's pattern, with `\d+` for the media index and the optional
 * `/<lang>` suffix. Domains: twitter, x, nitter on .com or .net.
 */
const TWEET_LINK_RE =
  /https?:\/\/(?:www\.|mobile\.)?(?:twitter|x|nitter)\.(?:com|net)\/([A-Za-z0-9_]+)\/status\/(\d+)(?:\/(?:video|photo)\/\d+)?(?:\/(?:\w{2}|\w{5}|original))?(?:[?#][^\s]*)?/gi;

/** Distinct tweets in message order. */
export function extractTweetLinks(content: string): TweetLink[] {
  const text = String(content ?? "");
  const links: TweetLink[] = [];
  const seen = new Set<string>();
  TWEET_LINK_RE.lastIndex = 0;
  let match: RegExpExecArray | null;
  while ((match = TWEET_LINK_RE.exec(text)) !== null) {
    const [url, screenName, id] = match;
    const key = id;
    if (seen.has(key)) continue;
    seen.add(key);
    links.push({ url, screenName, id });
  }
  return links;
}

/** True only when the content is one or more tweet links plus whitespace. */
export function isOnlyTweetLinks(content: string): boolean {
  const text = String(content ?? "");
  if (extractTweetLinks(text).length === 0) return false;
  TWEET_LINK_RE.lastIndex = 0;
  return text.replace(TWEET_LINK_RE, "").trim() === "";
}

export function fxtwitterUrl(screenName: string, id: string, suffix?: string): string {
  const base = `https://fxtwitter.com/${screenName}/status/${id}`;
  return suffix ? `${base}/${suffix}` : base;
}

/** The tweet a reply answers, when the main tweet is not also a quote tweet. */
export function replyParentRef(tweet: any): { screenName: string; id: string } | null {
  if (tweet?.quote) return null;
  const id = String(tweet?.replying_to_status ?? "").trim();
  const screenName = String(tweet?.replying_to ?? "")
    .replace(/^@/, "")
    .trim();
  if (!id || !screenName) return null;
  return { screenName, id };
}

function tweetUrl(tweet: any): string {
  if (typeof tweet?.url === "string" && tweet.url) return tweet.url;
  const screen = tweet?.author?.screen_name ?? "";
  return `https://x.com/${screen}/status/${tweet?.id ?? ""}`;
}

export function getOriginalResolutionPhotoUrl(url: string): string {
  try {
    const parsed = new URL(url);
    parsed.searchParams.set("name", "orig");
    return parsed.toString();
  } catch {
    return url;
  }
}

// ---------------------------------------------------------------------------
// Text composition
// ---------------------------------------------------------------------------

const MENTION_RE =
  /(?<![\w])(?<!https?:\/\/[\w.\-_%$@&?!:;/'()*]+)@([\p{L}\p{N}_]+)(?=\W|$)/gu;
const HASHTAG_RE =
  /(?<![\w])(?<!https?:\/\/[\w.\-_%$@&?!:;/'()*]+)#([\p{L}\p{N}_]+)(?=\W|$)/gu;

/** SaucyBot links @mentions and #hashtags to twitter.com before escaping. */
export function linkifyTwitterContent(text: string): string {
  return String(text ?? "")
    .replace(MENTION_RE, (_match, username: string) => `[@${username}](https://twitter.com/${username})`)
    .replace(
      HASHTAG_RE,
      (_match, hashtag: string) => `[#${hashtag}](https://twitter.com/hashtag/${hashtag})`,
    );
}

/** Markdown links and bare URLs that must survive escaping untouched. */
const URL_OR_LINK_RE = /(\[[^\]\n]*\]\(https?:\/\/[^)\s]+\)|https?:\/\/[^\s]+)/g;

function escapeSegment(segment: string): string {
  return segment.replace(/\\/g, "\\\\").replace(/([>*_~`|])/g, "\\$1");
}

/**
 * Ports SaucyBot's Helper.EscapeDiscordMarkdown (backslash, >, *, _, ~, `, |)
 * but skips URLs and the markdown links created by linkifyTwitterContent, so a
 * URL is never mangled and never escaped twice.
 */
export function escapeDiscordMarkdown(text: string): string {
  return String(text ?? "")
    .split(URL_OR_LINK_RE)
    .map((segment, index) => (index % 2 === 1 ? segment : escapeSegment(segment)))
    .join("");
}

const languageNames = new Intl.DisplayNames(["en"], { type: "language" });

export function languageName(code: string | null | undefined): string {
  const value = String(code ?? "").trim();
  if (!value) return "unknown";
  try {
    return languageNames.of(value) ?? value;
  } catch {
    return value;
  }
}

/** Translation trigger: lang present and neither en nor und. */
export function needsTranslation(lang: string | null | undefined): boolean {
  const value = String(lang ?? "").trim().toLowerCase();
  if (!value) return false;
  return value !== "en" && value !== "und";
}

export type ComposeDescriptionOptions = {
  /** Already-translated main tweet text. */
  translated?: string;
  /** Already-translated quoted tweet text. */
  quoteTranslated?: string;
  /**
   * The tweet the main tweet answers, fetched by the unfurler. Rendered as a
   * `Replying to` quote block only when the main tweet is not a quote tweet.
   */
  replyParent?: any;
  /** Already-translated reply parent text. */
  replyParentTranslated?: string;
};

/**
 * One quoted block: header, optional translated line, then every body line
 * prefixed with `> `, matching the quote-tweet block.
 */
function composeQuoteBlock(
  label: "Quoting" | "Replying to",
  source: any,
  translated: string | undefined,
): string {
  const body = translated != null ? String(translated) : String(source?.text ?? "");
  const lines = escapeDiscordMarkdown(linkifyTwitterContent(body))
    .split("\n")
    .map((line) => `> ${line}`)
    .join("\n");
  const name = escapeDiscordMarkdown(String(source?.author?.name ?? ""));
  const handle = escapeDiscordMarkdown(String(source?.author?.screen_name ?? ""));
  const header = `> **${label} ${name} (@${handle})**`;
  const translatedLine =
    translated != null && needsTranslation(source?.lang)
      ? `\n> *Translated from ${languageName(source.lang)}*`
      : "";
  return `${header}${translatedLine}\n${lines}`;
}

export function composeDescription(tweet: any, opts: ComposeDescriptionOptions = {}): string {
  const useTranslated = opts.translated != null;
  const rawText = useTranslated ? String(opts.translated) : String(tweet?.text ?? "");
  let description = escapeDiscordMarkdown(linkifyTwitterContent(rawText));
  if (useTranslated && needsTranslation(tweet?.lang)) {
    description = `*Translated from ${languageName(tweet.lang)}*\n${description}`;
  }

  const quote = tweet?.quote;
  if (quote) {
    return `${description}\n\n${composeQuoteBlock("Quoting", quote, opts.quoteTranslated)}`;
  }

  const parent = opts.replyParent;
  if (!parent) return description;
  return `${description}\n\n${composeQuoteBlock("Replying to", parent, opts.replyParentTranslated)}`;
}

// ---------------------------------------------------------------------------
// Classification and embeds
// ---------------------------------------------------------------------------

export type TweetMediaKind = "video" | "photos" | "quote-video" | "quote-photos" | "text";

export type TweetMediaClass = {
  kind: TweetMediaKind;
  mainPhotos: any[];
  mainVideos: any[];
  quotePhotos: any[];
  quoteVideos: any[];
};

function photosOf(tweet: any): any[] {
  const photos = tweet?.media?.photos;
  if (Array.isArray(photos)) return photos.filter((item: any) => !item?.type || item.type === "photo");
  const all = tweet?.media?.all;
  if (Array.isArray(all)) return all.filter((item: any) => item?.type === "photo");
  return [];
}

function videosOf(tweet: any): any[] {
  const videos = tweet?.media?.videos;
  const source = Array.isArray(videos) && videos.length > 0 ? videos : tweet?.media?.all;
  if (!Array.isArray(source)) return [];
  return source.filter((item: any) => item?.type === "video" || item?.type === "gif");
}

/** Ports SaucyBot's Process() branching, including quote fallbacks. */
export function classifyResponse(tweet: any): TweetMediaClass {
  const mainPhotos = photosOf(tweet);
  const mainVideos = videosOf(tweet);
  const quotePhotos = photosOf(tweet?.quote);
  const quoteVideos = videosOf(tweet?.quote);

  let kind: TweetMediaKind = "text";
  if (mainVideos.length > 0) kind = "video";
  else if (mainPhotos.length > 0) kind = "photos";
  else if (quoteVideos.length > 0) kind = "quote-video";
  else if (quotePhotos.length > 0) kind = "quote-photos";

  return { kind, mainPhotos, mainVideos, quotePhotos, quoteVideos };
}

export type BuildEmbedOptions = ComposeDescriptionOptions & {
  /** Pre-composed description; skips composeDescription when set. */
  description?: string;
};

export function buildEmbed(tweet: any, description: string, photoUrl?: string): any {
  const author = tweet?.author ?? {};
  const screenName = String(author.screen_name ?? "");
  const embed: any = {
    url: tweetUrl(tweet),
    color: TWEET_EMBED_COLOR,
    description,
    author: {
      name: `${author.name ?? ""} (@${screenName})`,
      icon_url: author.avatar_url ?? undefined,
      url: author.url ?? `https://twitter.com/${screenName}`,
    },
    fields: [
      { name: "Replies", value: String(tweet?.replies ?? 0), inline: true },
      { name: "Retweets", value: String(tweet?.retweets ?? 0), inline: true },
      { name: "Likes", value: String(tweet?.likes ?? 0), inline: true },
      { name: "Views", value: String(tweet?.views ?? 0), inline: true },
    ],
    footer: { text: "Twitter", icon_url: TWITTER_ICON_URL },
  };

  const timestamp = Number(tweet?.created_timestamp);
  if (Number.isFinite(timestamp) && timestamp > 0) {
    embed.timestamp = new Date(timestamp * 1000).toISOString();
  }
  if (photoUrl) embed.image = { url: getOriginalResolutionPhotoUrl(photoUrl) };
  return embed;
}

/**
 * Photo embeds use the main tweet's photos when it has any, otherwise the
 * quoted tweet's photos (SaucyBot's HandlePhoto). Non-media tweets get one
 * embed without an image.
 */
export function buildEmbeds(tweet: any, opts: BuildEmbedOptions = {}): any[] {
  const description = opts.description ?? composeDescription(tweet, opts);
  const media = classifyResponse(tweet);
  const photos = media.mainPhotos.length > 0 ? media.mainPhotos : media.quotePhotos;
  if (photos.length === 0) return [buildEmbed(tweet, description)];
  return photos.map((photo: any) => buildEmbed(tweet, description, photo?.url));
}

/** Rough Discord embed character accounting (description, fields, author, footer). */
export function embedCharCount(embed: any): number {
  let total = 0;
  total += String(embed?.title ?? "").length;
  total += String(embed?.description ?? "").length;
  total += String(embed?.footer?.text ?? "").length;
  total += String(embed?.author?.name ?? "").length;
  for (const field of embed?.fields ?? []) {
    total += String(field?.name ?? "").length + String(field?.value ?? "").length;
  }
  return total;
}

export type PartitionOptions = {
  maxPerMessage?: number;
  maxTotalChars?: number;
};

/** At most 4 embeds and 6,000 characters per message. */
export function partitionEmbeds(embeds: any[], opts: PartitionOptions = {}): any[][] {
  const maxPerMessage = opts.maxPerMessage ?? MAX_EMBEDS_PER_MESSAGE;
  const maxTotalChars = opts.maxTotalChars ?? MAX_EMBED_TOTAL_CHARS;
  const parts: any[][] = [];
  let current: any[] = [];
  let total = 0;

  for (const embed of embeds) {
    const cost = embedCharCount(embed);
    const full = current.length >= maxPerMessage;
    const overChars = current.length > 0 && total + cost > maxTotalChars;
    if (full || overChars) {
      parts.push(current);
      current = [];
      total = 0;
    }
    current.push(embed);
    total += cost;
  }
  if (current.length > 0) parts.push(current);
  return parts;
}

// ---------------------------------------------------------------------------
// FxTwitter client
// ---------------------------------------------------------------------------

export type FxTweetResult =
  | { ok: true; tweet: any }
  | {
      ok: false;
      code: "NOT_FOUND" | "PRIVATE_TWEET" | "API_FAIL" | "TIMEOUT" | "NETWORK" | "INVALID";
    };

export type FxFetchResponse = {
  ok: boolean;
  status: number;
  headers: { get(name: string): string | null };
  text(): Promise<string>;
};

export type FxFetch = (
  url: string,
  init: { headers: Record<string, string>; signal: AbortSignal },
) => Promise<FxFetchResponse>;

export type FxClientDeps = {
  fetchImpl?: FxFetch;
  attempts?: number;
  timeoutMs?: number;
  userAgent?: string;
  cache?: Map<string, FxTweetResult>;
};

export type FxTwitterClient = {
  getTweet(screenName: string, id: string): Promise<FxTweetResult>;
  cache: Map<string, FxTweetResult>;
};

const CACHEABLE_FAILURES = new Set(["NOT_FOUND", "PRIVATE_TWEET"]);

export function createFxTwitterClient(deps: FxClientDeps = {}): FxTwitterClient {
  const fetchImpl: FxFetch =
    deps.fetchImpl ?? ((url, init) => (globalThis.fetch as any)(url, init));
  const attempts = Math.max(1, deps.attempts ?? 3);
  const timeoutMs = deps.timeoutMs ?? 15_000;
  const userAgent = deps.userAgent ?? FX_USER_AGENT;
  const cache = deps.cache ?? new Map<string, FxTweetResult>();

  async function fetchOnce(url: string): Promise<FxTweetResult> {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout> | undefined;
    const timeout = new Promise<never>((_resolve, reject) => {
      timer = setTimeout(() => {
        controller.abort();
        reject(new DOMException("timeout", "AbortError"));
      }, timeoutMs);
    });

    try {
      const response = await Promise.race([
        fetchImpl(url, {
          headers: { "User-Agent": userAgent, Accept: "application/json" },
          signal: controller.signal,
        }),
        timeout,
      ]);

      const status = Number(response.status);
      const contentType = String(response.headers.get("content-type") ?? "").toLowerCase();

      if (status === 404) return { ok: false, code: "NOT_FOUND" };
      if (status === 401) return { ok: false, code: "PRIVATE_TWEET" };
      if (status >= 500) return { ok: false, code: "API_FAIL" };
      if (!response.ok) return { ok: false, code: "API_FAIL" };

      if (!contentType.includes("application/json")) {
        // FxEmbed serves an HTML page with HTTP 200 for missing tweets.
        return { ok: false, code: contentType.includes("text/html") ? "NOT_FOUND" : "INVALID" };
      }

      let body: any;
      try {
        body = JSON.parse(await response.text());
      } catch {
        return { ok: false, code: "INVALID" };
      }

      const code = Number(body?.code);
      if (code === 200) {
        return body?.tweet ? { ok: true, tweet: body.tweet } : { ok: false, code: "NOT_FOUND" };
      }
      if (code === 401) return { ok: false, code: "PRIVATE_TWEET" };
      if (code === 404) return { ok: false, code: "NOT_FOUND" };
      return { ok: false, code: "API_FAIL" };
    } catch (error) {
      if (controller.signal.aborted || (error as any)?.name === "AbortError") {
        return { ok: false, code: "TIMEOUT" };
      }
      return { ok: false, code: "NETWORK" };
    } finally {
      if (timer) clearTimeout(timer);
    }
  }

  return {
    cache,
    async getTweet(screenName: string, id: string): Promise<FxTweetResult> {
      const key = `${String(screenName).toLowerCase()}/${String(id)}`;
      const cached = cache.get(key);
      if (cached) return cached;

      let last: FxTweetResult = { ok: false, code: "API_FAIL" };
      for (let attempt = 1; attempt <= attempts; attempt += 1) {
        const result = await fetchOnce(`${FX_API_BASE}/${screenName}/status/${id}`);
        if (result.ok) {
          cache.set(key, result);
          return result;
        }
        if (CACHEABLE_FAILURES.has(result.code)) {
          cache.set(key, result);
          return result;
        }
        if (result.code === "INVALID") return result;
        last = result;
      }
      return last;
    },
  };
}

// ---------------------------------------------------------------------------
// Translation
// ---------------------------------------------------------------------------

export function buildTranslationPrompt(language: string, text: string): string {
  return `${TRANSLATION_INSTRUCTION.replace("{language}", language)}\n\n${text}`;
}

export type TranslatorRunner = (
  prompt: string,
  opts: { timeoutMs: number },
) => Promise<string | null>;

export type TranslatorDeps = {
  run?: TranslatorRunner;
  cache?: Map<string, string>;
  timeoutMs?: number;
};

export type Translator = (
  tweetId: string,
  text: string,
  langCode: string,
) => Promise<string | null>;

function parseOpencodeJsonl(stdout: string): string | null {
  const parts: string[] = [];
  for (const line of stdout.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed.startsWith("{")) continue;
    try {
      const event = JSON.parse(trimmed);
      if (event?.type === "text" && typeof event?.part?.text === "string") {
        parts.push(event.part.text);
      } else if (event?.type === "text" && typeof event?.text === "string") {
        parts.push(event.text);
      }
    } catch {
      // Ignore non-JSON log lines.
    }
  }
  const text = parts.join("").trim();
  return text.length > 0 ? text : null;
}

/**
 * Default runner: one-shot opencode run on the 1214 low path, archived session,
 * every tool denied through OPENCODE_CONFIG_CONTENT.
 */
async function runOpencode(prompt: string, opts: { timeoutMs: number }): Promise<string | null> {
  const argv = [
    "opencode",
    "run",
    "--standalone",
    prompt,
    "-m",
    TRANSLATION_MODEL,
    "--format",
    "json",
    "--archived",
  ];
  const proc = Bun.spawn(argv, {
    env: { ...process.env, OPENCODE_CONFIG_CONTENT: DENY_ALL_PERMISSIONS },
    stdout: "pipe",
    stderr: "pipe",
  });

  let timer: ReturnType<typeof setTimeout> | undefined;
  const timeout = new Promise<"timeout">((resolve) => {
    timer = setTimeout(() => {
      try {
        proc.kill();
      } catch {
        // Process already gone.
      }
      resolve("timeout");
    }, opts.timeoutMs);
  });

  try {
    const winner = await Promise.race([proc.exited.then(() => "exit" as const), timeout]);
    if (winner === "timeout") return null;
    const stdout = await new Response(proc.stdout).text();
    if ((await proc.exited) !== 0) return null;
    return parseOpencodeJsonl(stdout);
  } finally {
    if (timer) clearTimeout(timer);
  }
}

/** Caches successful translations by tweet ID for the process lifetime. */
export function createTranslator(deps: TranslatorDeps = {}): Translator {
  const cache = deps.cache ?? new Map<string, string>();
  const run = deps.run ?? runOpencode;
  const timeoutMs = deps.timeoutMs ?? TRANSLATION_TIMEOUT_MS;

  return async function translate(
    tweetId: string,
    text: string,
    langCode: string,
  ): Promise<string | null> {
    const source = String(text ?? "");
    if (!source.trim()) return null;
    const key = String(tweetId);
    const cached = cache.get(key);
    if (cached) return cached;

    let result: string | null = null;
    try {
      result = await run(buildTranslationPrompt(languageName(langCode), source), { timeoutMs });
    } catch {
      result = null;
    }
    if (typeof result !== "string") return null;
    const trimmed = result.trim();
    if (!trimmed) return null;
    cache.set(key, trimmed);
    return trimmed;
  };
}

// ---------------------------------------------------------------------------
// High-level handler
// ---------------------------------------------------------------------------

export type TweetUnfurlLog = (event: string, data?: Record<string, unknown>) => void;

export type TweetUnfurlerDeps = {
  /** Owner check; owner messages only unfurl when the content is links only. */
  isOwner: (userId: string) => boolean;
  /** Capability gate. Defaults to enabled. */
  hasCapability?: (message: any, channel: any) => boolean | Promise<boolean>;
  /** Tweet fetch, injectable. Defaults to createFxTwitterClient(). */
  fetchTweet?: (screenName: string, id: string) => Promise<FxTweetResult>;
  /** Translation, injectable. Defaults to no translation. */
  translate?: Translator;
  /** Bridge safeOutbound; first chunk is the sanitized text. */
  safeOutbound?: (text: string) => Promise<string[]>;
  log?: TweetUnfurlLog;
  /** Upload limit for the guild's boost tier. Defaults to 10 MB. */
  maxUploadBytes?: (guildId: string | null) => number;
  /** HEAD probe for video variants. Defaults to global fetch HEAD. */
  headContentLength?: (url: string) => Promise<number | null>;
  /** Downloads the chosen MP4. Defaults to global fetch. */
  downloadVideo?: (url: string) => Promise<Uint8Array>;
  /** Age-restricted check; must look at the thread parent. */
  isAgeRestricted?: (channel: any) => boolean | Promise<boolean>;
  translationCache?: Map<string, string>;
  maxEmbedsPerMessage?: number;
  maxEmbedBodyChars?: number;
  maxTotalEmbedChars?: number;
};

export type TweetUnfurlHandleOptions = {
  guildId?: string | null;
};

export type TweetUnfurler = {
  /**
   * Returns true when the message was consumed (a reply was sent or the tweet
   * failed silently) and the caller must stop handling it. Returns false when
   * the message is not a tweet-unfurl candidate.
   */
  handle(message: any, channel: any, opts?: TweetUnfurlHandleOptions): Promise<boolean>;
};

/** Discord upload limits by guild boost tier (0/1: 10 MB, 2: 50 MB, 3: 100 MB). */
export function discordUploadLimitBytes(tier: number | null | undefined): number {
  switch (Number(tier)) {
    case 2:
      return 52_428_800;
    case 3:
      return 104_857_600;
    default:
      return DEFAULT_MAX_UPLOAD_BYTES;
  }
}

function defaultAgeRestricted(channel: any): boolean {
  if (!channel) return false;
  if (channel.nsfw === true) return true;
  if (channel.parent && channel.parent.nsfw === true) return true;
  return false;
}

function isBlockedChunk(text: string | undefined): boolean {
  return typeof text === "string" && /blocked by privacy filter/i.test(text);
}

function mp4Variants(video: any): Array<{ url: string; bitrate: number }> {
  const raw = [
    ...(Array.isArray(video?.variants) ? video.variants : []),
    ...(Array.isArray(video?.formats) ? video.formats : []),
  ];
  const seen = new Set<string>();
  const out: Array<{ url: string; bitrate: number }> = [];
  for (const item of raw) {
    const url = typeof item?.url === "string" ? item.url : "";
    if (!url || seen.has(url)) continue;
    const type = String(item?.content_type ?? item?.container ?? "").toLowerCase();
    const isMp4 = type.includes("mp4") || /\.mp4(?:$|\?)/i.test(url);
    if (!isMp4) continue;
    seen.add(url);
    out.push({ url, bitrate: Number(item?.bitrate ?? 0) });
  }
  return out.sort((a, b) => b.bitrate - a.bitrate);
}

export function createTweetUnfurler(deps: TweetUnfurlerDeps): TweetUnfurler {
  const fetchTweet =
    deps.fetchTweet ??
    ((screenName: string, id: string) =>
      createFxTwitterClient().getTweet(screenName, id));
  const translate = deps.translate ?? (async () => null);
  const safeOutbound = deps.safeOutbound ?? (async (text: string) => [text]);
  const log: TweetUnfurlLog = deps.log ?? (() => {});
  const maxUploadBytes = deps.maxUploadBytes ?? (() => DEFAULT_MAX_UPLOAD_BYTES);
  const maxEmbedBodyChars = deps.maxEmbedBodyChars ?? MAX_EMBED_BODY_CHARS;
  const maxTotalEmbedChars = deps.maxTotalEmbedChars ?? MAX_EMBED_TOTAL_CHARS;
  const maxEmbedsPerMessage = deps.maxEmbedsPerMessage ?? MAX_EMBEDS_PER_MESSAGE;
  const translationCache = deps.translationCache ?? new Map<string, string>();
  const isAgeRestricted = deps.isAgeRestricted ?? defaultAgeRestricted;

  const headContentLength =
    deps.headContentLength ??
    (async (url: string): Promise<number | null> => {
      try {
        const response = await fetch(url, { method: "HEAD" });
        const length = response.headers.get("content-length");
        return length ? Number(length) : null;
      } catch {
        return null;
      }
    });

  const downloadVideo =
    deps.downloadVideo ??
    (async (url: string): Promise<Uint8Array> => {
      const response = await fetch(url);
      return new Uint8Array(await response.arrayBuffer());
    });

  function replyPayload(message: any, base: Record<string, any>): Record<string, any> {
    return {
      ...base,
      reply: { messageReference: message?.id, failIfNotExists: false },
      allowedMentions: { parse: [], repliedUser: false },
    };
  }

  async function sendLink(message: any, channel: any, url: string): Promise<boolean> {
    await channel.send(replyPayload(message, { content: url }));
    return true;
  }

  async function suppressOriginalEmbeds(message: any): Promise<void> {
    if (typeof message?.suppressEmbeds !== "function") return;
    try {
      await message.suppressEmbeds(true);
    } catch (error) {
      log("tweet_suppress_failed", {
        message_id: message?.id,
        reason: error instanceof Error ? error.message : "unknown",
      });
    }
  }

  /**
   * Runs a translation through the outbound privacy filter. Any block, error,
   * or unexpected chunking is a failure: log translation_failed, use original.
   */
  async function sanitizeTranslation(
    tweet: any,
    text: string,
    cacheKey: string,
  ): Promise<string | null> {
    try {
      const parts = await safeOutbound(text);
      if (!Array.isArray(parts) || parts.length !== 1 || isBlockedChunk(parts[0])) {
        log("translation_failed", { tweet_id: tweet?.id, reason: "privacy_filter" });
        return null;
      }
      const cleaned = String(parts[0] ?? "").trim();
      if (!cleaned) {
        log("translation_failed", { tweet_id: tweet?.id, reason: "empty" });
        return null;
      }
      translationCache.set(cacheKey, cleaned);
      return cleaned;
    } catch (error) {
      log("translation_failed", {
        tweet_id: tweet?.id,
        reason: error instanceof Error ? error.message : "safe_outbound_error",
      });
      return null;
    }
  }

  async function translateTweet(tweet: any): Promise<string | undefined> {
    if (!needsTranslation(tweet?.lang)) return undefined;
    const key = String(tweet?.id ?? "");
    const cached = translationCache.get(key);
    if (cached) return cached;

    let translated: string | null = null;
    try {
      translated = await translate(key, String(tweet?.text ?? ""), String(tweet.lang));
    } catch {
      translated = null;
    }
    if (typeof translated !== "string" || !translated.trim()) {
      log("translation_failed", { tweet_id: tweet?.id, reason: "translator" });
      return undefined;
    }
    return (await sanitizeTranslation(tweet, translated, key)) ?? undefined;
  }

  async function pickVideoVariant(tweet: any, guildId: string | null): Promise<string | null> {    const media = classifyResponse(tweet);
    const video = media.mainVideos[0] ?? media.quoteVideos[0];
    if (!video) return null;
    const variants = mp4Variants(video);
    if (variants.length === 0) return null;
    const limit = Number(maxUploadBytes(guildId)) || DEFAULT_MAX_UPLOAD_BYTES;

    const probed = await Promise.all(
      variants.map(async (variant) => ({
        variant,
        length: await headContentLength(variant.url),
      })),
    );
    let best: { url: string; length: number } | null = null;
    for (const entry of probed) {
      const length = Number(entry.length);
      if (!Number.isFinite(length) || length <= 0 || length > limit) continue;
      if (!best || length > best.length) best = { url: entry.variant.url, length };
    }
    return best?.url ?? null;
  }

  /**
   * Fetches the post a reply answers so the embed can quote it like a quote
   * tweet. Failures and sensitive parents fail open: no block, one log event.
   */
  async function fetchReplyParent(tweet: any, channel: any): Promise<any | null> {
    const ref = replyParentRef(tweet);
    if (!ref) return null;
    const result = await fetchTweet(ref.screenName, ref.id);
    if (!result.ok) {
      log("tweet_reply_parent_failed", {
        tweet_id: tweet?.id,
        parent_id: ref.id,
        code: result.code,
      });
      return null;
    }
    const parent = result.tweet;
    if (parent?.possibly_sensitive === true && !(await isAgeRestricted(channel))) {
      log("tweet_reply_parent_sensitive_skipped", {
        tweet_id: tweet?.id,
        parent_id: ref.id,
      });
      return null;
    }
    return parent;
  }

  /** Description plus the reply's parent quoted when one is available. */
  async function composeWithReplyParent(
    tweet: any,
    channel: any,
    opts: ComposeDescriptionOptions,
  ): Promise<string> {
    const parent = await fetchReplyParent(tweet, channel);
    const replyParentTranslated =
      parent && needsTranslation(parent?.lang) ? await translateTweet(parent) : undefined;
    return composeDescription(tweet, {
      ...opts,
      replyParent: parent ?? undefined,
      replyParentTranslated,
    });
  }

  async function unfurlOne(link: TweetLink, message: any, channel: any): Promise<boolean> {
    const result = await fetchTweet(link.screenName, link.id);
    if (!result.ok) {
      log("tweet_fetch_failed", { tweet_id: link.id, code: result.code });
      return false;
    }

    const tweet = result.tweet;
    const sensitive = tweet?.possibly_sensitive === true;
    if (sensitive && !(await isAgeRestricted(channel))) {
      log("tweet_sensitive_skipped", { tweet_id: link.id });
      return false;
    }

    const media = classifyResponse(tweet);
    const mainNeedsTranslation = needsTranslation(tweet?.lang);
    const quoteNeedsTranslation =
      !!tweet?.quote && needsTranslation(tweet.quote.lang);

    if (media.kind === "video" || media.kind === "quote-video") {
      if (!mainNeedsTranslation && !quoteNeedsTranslation) {
        return await sendLink(
          message,
          channel,
          fxtwitterUrl(
            tweet?.author?.screen_name ?? link.screenName,
            tweet?.id ?? link.id,
          ),
        );
      }

      // Non-English video (main or quoted): embed the translation and attach
      // the largest MP4 variant that fits the guild upload limit.
      const translated = await translateTweet(tweet);
      const quoteTranslated =
        tweet?.quote && needsTranslation(tweet.quote.lang)
          ? await translateTweet(tweet.quote)
          : undefined;
      const description = await composeWithReplyParent(tweet, channel, {
        translated,
        quoteTranslated,
      });
      if (description.length > maxEmbedBodyChars) {
        await sendLink(
          message,
          channel,
          fxtwitterUrl(tweet?.author?.screen_name ?? link.screenName, tweet?.id ?? link.id, "en"),
        );
        log("translation_fallback", { tweet_id: link.id, reason: "description_too_long" });
        return true;
      }

      const variantUrl = await pickVideoVariant(tweet, message?.guildId ?? null);
      if (!variantUrl) {
        await sendLink(
          message,
          channel,
          fxtwitterUrl(tweet?.author?.screen_name ?? link.screenName, tweet?.id ?? link.id, "en"),
        );
        log("translation_fallback", { tweet_id: link.id, reason: "no_variant_fits" });
        return true;
      }

      const bytes = await downloadVideo(variantUrl);
      const embed = buildEmbed(tweet, description);
      await channel.send(
        replyPayload(message, {
          embeds: [embed],
          files: [{ attachment: Buffer.from(bytes), name: "tweet.mp4" }],
        }),
      );
      return true;
    }

    const translated = await translateTweet(tweet);
    const quoteTranslated =
      tweet?.quote && needsTranslation(tweet.quote.lang)
        ? await translateTweet(tweet.quote)
        : undefined;
    const description = await composeWithReplyParent(tweet, channel, {
      translated,
      quoteTranslated,
    });
    if (description.length > maxEmbedBodyChars) {
      await sendLink(
        message,
        channel,
        fxtwitterUrl(tweet?.author?.screen_name ?? link.screenName, tweet?.id ?? link.id),
      );
      return true;
    }

    const embeds = buildEmbeds(tweet, { description });
    const parts = partitionEmbeds(embeds, {
      maxPerMessage: maxEmbedsPerMessage,
      maxTotalChars: maxTotalEmbedChars,
    });
    for (const part of parts) {
      await channel.send(replyPayload(message, { embeds: part }));
    }
    return true;
  }

  return {
    async handle(
      message: any,
      channel: any,
      opts: TweetUnfurlHandleOptions = {},
    ): Promise<boolean> {
      if (!message || message?.author?.bot) return false;

      const content = String(message?.content ?? "");
      const links = extractTweetLinks(content);
      if (links.length === 0) return false;

      if (deps.hasCapability) {
        const allowed = await deps.hasCapability(message, channel);
        if (!allowed) return false;
      }

      const authorId = String(message?.author?.id ?? "");
      const owner = deps.isOwner(authorId);
      if (owner && !isOnlyTweetLinks(content)) return false;

      const guildId = opts.guildId ?? message?.guildId ?? null;
      let replied = false;
      for (const link of links) {
        try {
          if (await unfurlOne(link, { ...message, guildId }, channel)) replied = true;
        } catch (error) {
          log("tweet_unfurl_failed", {
            tweet_id: link.id,
            reason: error instanceof Error ? error.message : "unknown",
          });
        }
      }
      if (replied) await suppressOriginalEmbeds(message);
      return true;
    },
  };
}
