import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { join } from "node:path";

import {
  TWITTER_ICON_URL,
  buildEmbeds,
  buildTranslationPrompt,
  classifyResponse,
  composeDescription,
  createFxTwitterClient,
  createTranslator,
  createTweetUnfurler,
  extractTweetLinks,
  fxtwitterUrl,
  getOriginalResolutionPhotoUrl,
  isOnlyTweetLinks,
  languageName,
  partitionEmbeds,
  type FxTweetResult,
  type TweetUnfurlerDeps,
} from "./tweet-unfurl";

function fixture(name: "ankan" | "dilo" | "lau" | "aryawastakenn"): any {
  const path = join(import.meta.dir, "tweet-unfurl.fixtures", `${name}.json`);
  return JSON.parse(readFileSync(path, "utf8"));
}

function tweetOf(name: "ankan" | "dilo" | "lau" | "aryawastakenn"): any {
  return fixture(name).tweet;
}

function photoTweet(count: number, overrides: Record<string, any> = {}): any {
  const photos = Array.from({ length: count }, (_, i) => ({
    type: "photo",
    id: `photo-${i}`,
    url: `https://pbs.twimg.com/media/photo${i}.jpg?name=small`,
    width: 1200,
    height: 800,
  }));
  return {
    id: "900000000000000001",
    url: "https://x.com/photouser/status/900000000000000001",
    text: "photos",
    created_timestamp: 1797507739,
    author: {
      name: "Photo User",
      screen_name: "photouser",
      avatar_url: "https://pbs.twimg.com/profile_images/x.jpg",
      url: "https://x.com/photouser",
    },
    replies: 1,
    retweets: 2,
    likes: 3,
    views: 4,
    possibly_sensitive: false,
    lang: "en",
    media: { all: photos, photos },
    ...overrides,
  };
}

function videoTweet(overrides: Record<string, any> = {}): any {
  const video = {
    id: "video-1",
    type: "video",
    url: "https://video.twimg.com/amplify_video/1/vid/avc1/1600x960/full.mp4?tag=29",
    thumbnail_url: "https://pbs.twimg.com/amplify_video_thumb/1/img/x.jpg",
    width: 1600,
    height: 960,
    format: "video/mp4",
    variants: [
      { url: "https://video.twimg.com/amplify_video/1/pl/x.m3u8?tag=29", bitrate: 0, content_type: "application/x-mpegURL" },
      { url: "https://video.twimg.com/amplify_video/1/vid/avc1/450x270/small.mp4?tag=29", bitrate: 256000, content_type: "video/mp4" },
      { url: "https://video.twimg.com/amplify_video/1/vid/avc1/1600x960/full.mp4?tag=29", bitrate: 2176000, content_type: "video/mp4" },
    ],
  };
  return {
    id: "900000000000000002",
    url: "https://x.com/videouser/status/900000000000000002",
    text: "video",
    created_timestamp: 1797507739,
    author: {
      name: "Video User",
      screen_name: "videouser",
      avatar_url: "https://pbs.twimg.com/profile_images/y.jpg",
      url: "https://x.com/videouser",
    },
    replies: 5,
    retweets: 6,
    likes: 7,
    views: 8,
    possibly_sensitive: false,
    lang: "en",
    media: { all: [video], videos: [video] },
    ...overrides,
  };
}

/** Live shape of https://x.com/witt_mantri/status/2135322198999257279 (a reply). */
function replyTweet(overrides: Record<string, any> = {}): any {
  return {
    id: "2135322198999257279",
    url: "https://x.com/witt_mantri/status/2135322198999257279",
    text: "@JoshHansen25 And Natasha Romanoff",
    created_timestamp: 1797935459,
    author: {
      name: "Maaru",
      screen_name: "witt_mantri",
      avatar_url: "https://pbs.twimg.com/profile_images/a.jpg",
      url: "https://x.com/witt_mantri",
    },
    replies: 6,
    retweets: 1,
    likes: 1177,
    views: 53437,
    possibly_sensitive: false,
    lang: "en",
    replying_to: "JoshHansen25",
    replying_to_status: "2135175396895150148",
    ...overrides,
  };
}

/** Live shape of the tweet above: the post the reply answers. */
function replyParent(overrides: Record<string, any> = {}): any {
  return {
    id: "2135175396895150148",
    url: "https://x.com/JoshHansen25/status/2135175396895150148",
    text:
      "It’s crazy how many people don’t understand one of the main rules of comic books. " +
      "Only people who stay dead are Uncle Ben and Batman’s Parents.",
    author: {
      name: "Dinkleberg",
      screen_name: "JoshHansen25",
      avatar_url: "https://pbs.twimg.com/profile_images/b.jpg",
      url: "https://x.com/JoshHansen25",
    },
    possibly_sensitive: false,
    lang: "en",
    ...overrides,
  };
}

function fakeChannel(opts: { nsfw?: boolean; parent?: any; trace?: string[] } = {}) {
  const sent: any[] = [];
  const channel = {
    id: "chan-1",
    nsfw: opts.nsfw ?? false,
    parent: opts.parent ?? null,
    isThread: () => !!opts.parent,
    async send(payload: any) {
      sent.push(payload);
      opts.trace?.push("send");
      return { id: `bot-${sent.length}` };
    },
  };
  return { channel, sent };
}

function fakeMessage(
  content: string,
  opts: {
    authorId?: string;
    bot?: boolean;
    id?: string;
    guildId?: string;
    trace?: string[];
    suppressCalls?: boolean[];
    suppressError?: Error;
  } = {},
) {
  const msg: any = {
    id: opts.id ?? "msg-1",
    content,
    guildId: opts.guildId ?? "guild-1",
    channelId: "chan-1",
    author: { id: opts.authorId ?? "user-1", bot: opts.bot ?? false },
    async suppressEmbeds(suppress = true) {
      opts.suppressCalls?.push(suppress);
      opts.trace?.push("suppress");
      if (opts.suppressError) throw opts.suppressError;
      return msg;
    },
  };
  return msg;
}

function unfurlerFor(tweet: any, extra: Partial<TweetUnfurlerDeps> = {}) {
  return createTweetUnfurler({
    isOwner: (id: string) => id === "owner-1",
    fetchTweet: async (): Promise<FxTweetResult> => ({ ok: true, tweet }),
    log: () => {},
    ...extra,
  });
}

function sentEvents(logs: Array<{ event: string; data?: any }>, event: string): number {
  return logs.filter((entry) => entry.event === event).length;
}

// ---------------------------------------------------------------- link parsing

describe("extractTweetLinks", () => {
  test("matches x, twitter, mobile and nitter hosts with suffixes", () => {
    const content =
      "look https://x.com/AnkanXplorer/status/2133528211921252795 and " +
      "https://mobile.twitter.com/foo/status/123456/video/1 plus " +
      "https://nitter.net/bar/status/234567/es and " +
      "https://twitter.com/baz/status/345678/photo/2";
    const links = extractTweetLinks(content);
    expect(links.map((link) => link.id)).toEqual([
      "2133528211921252795",
      "123456",
      "234567",
      "345678",
    ]);
    expect(links.map((link) => link.screenName)).toEqual(["AnkanXplorer", "foo", "bar", "baz"]);
    expect(links[0].url).toBe("https://x.com/AnkanXplorer/status/2133528211921252795");
  });

  test("matches real X share URLs with query parameters and video paths", () => {
    const links = extractTweetLinks(
      "https://x.com/WholesomeMeme/status/2133716177658507324?a=Gx6J6sfB74e7LkMhng8&s=33 " +
        "https://x.com/IShowSpeedHQ/status/2133800717580452341/video/1?a=FSsrt6p6fjuroONmNcU&s=33",
    );
    expect(links.map((link) => link.id)).toEqual(["2133716177658507324", "2133800717580452341"]);
  });

  test("returns distinct tweets in message order", () => {
    const content =
      "https://twitter.com/a/status/2 https://x.com/a/status/1 https://x.com/a/status/2";
    const links = extractTweetLinks(content);
    expect(links.map((link) => link.id)).toEqual(["2", "1"]);
  });

  test("ignores fxtwitter, non-status and malformed links", () => {
    const content =
      "https://fxtwitter.com/a/status/1 https://x.com/a/status/notanid https://x.com/a https://example.com/a/status/1";
    expect(extractTweetLinks(content)).toEqual([]);
  });
});

describe("isOnlyTweetLinks", () => {
  test("true for links plus whitespace", () => {
    expect(
      isOnlyTweetLinks("  https://x.com/a/status/1\nhttps://twitter.com/b/status/2/video/1  "),
    ).toBe(true);
  });

  test("true for real X share links with query strings or fragments", () => {
    expect(
      isOnlyTweetLinks(
        "  https://x.com/WholesomeMeme/status/2133716177658507324?a=Gx6J6sfB74e7LkMhng8&s=33\n" +
          "https://x.com/IShowSpeedHQ/status/2133800717580452341/video/1?a=FSsrt6p6fjuroONmNcU&s=33 " +
          "https://twitter.com/a/status/3#fragment  ",
      ),
    ).toBe(true);
  });

  test("false with extra text or no links", () => {
    expect(isOnlyTweetLinks("https://x.com/a/status/1 hello")).toBe(false);
    expect(isOnlyTweetLinks("https://x.com/a/status/1?a=1 hello")).toBe(false);
    expect(isOnlyTweetLinks("hello")).toBe(false);
    expect(isOnlyTweetLinks("")).toBe(false);
  });
});

// --------------------------------------------------------------- text compose

describe("composeDescription", () => {
  test("linkifies mentions and hashtags then escapes markdown, leaving URLs alone", () => {
    const tweet = {
      text: "hi @alice #cool *bold* _it_ https://example.com/a_b?x=1_2",
      lang: "en",
    };
    const description = composeDescription(tweet);
    expect(description).toContain("[@alice](https://twitter.com/alice)");
    expect(description).toContain("[#cool](https://twitter.com/hashtag/cool)");
    expect(description).toContain("\\*bold\\*");
    expect(description).toContain("\\_it\\_");
    expect(description).toContain("https://example.com/a_b?x=1_2");
    expect(description).not.toContain("https://example.com/a\\_b");
  });

  test("appends the exact Quoting block for quoted tweets", () => {
    const tweet = tweetOf("dilo");
    const description = composeDescription(tweet);
    expect(description).toContain("The amount of people thinking this is GTA VI");
    expect(description).toContain("\n\n> **Quoting Storm™ (@dilophosaurid)**\n> No fucking way");
  });

  test("uses translated text with an italic language line", () => {
    const tweet = tweetOf("lau");
    const description = composeDescription(tweet, { translated: "Hello world" });
    expect(description.startsWith("*Translated from Spanish*\nHello world")).toBe(true);
    expect(description).not.toContain("no teníamos");
  });

  test("marks translated quotes inside the quote block", () => {
    const tweet = {
      text: "main",
      lang: "en",
      quote: {
        text: "hola",
        lang: "es",
        author: { name: "Quote Person", screen_name: "quoteperson" },
      },
    };
    const description = composeDescription(tweet, { quoteTranslated: "hello" });
    expect(description).toContain(
      "> **Quoting Quote Person (@quoteperson)**\n> *Translated from Spanish*\n> hello",
    );
  });

  test("does not add a translated line for an English quote", () => {
    const description = composeDescription(tweetOf("dilo"), { quoteTranslated: "No way" });
    expect(description).toContain("> No way");
    expect(description).not.toContain("Translated from");
  });

  test("appends a Replying to block for a reply tweet", () => {
    const description = composeDescription(replyTweet(), { replyParent: replyParent() });
    expect(description).toContain("And Natasha Romanoff");
    expect(description).toContain(
      "\n\n> **Replying to Dinkleberg (@JoshHansen25)**\n> It’s crazy how many people don’t understand " +
        "one of the main rules of comic books. Only people who stay dead are Uncle Ben and Batman’s Parents.",
    );
  });

  test("marks a translated reply parent inside the block", () => {
    const description = composeDescription(replyTweet(), {
      replyParent: replyParent({ text: "hola", lang: "es" }),
      replyParentTranslated: "hello",
    });
    expect(description).toContain(
      "> **Replying to Dinkleberg (@JoshHansen25)**\n> *Translated from Spanish*\n> hello",
    );
    expect(description).not.toContain("> hola");
  });

  test("a quoted tweet takes precedence over a reply parent", () => {
    const tweet = { ...replyTweet(), quote: { text: "quoted", lang: "en", author: { name: "Q", screen_name: "q" } } };
    const description = composeDescription(tweet, { replyParent: replyParent() });
    expect(description).toContain("**Quoting Q (@q)**");
    expect(description).not.toContain("Replying to");
  });

  test("adds no block without a reply parent", () => {
    expect(composeDescription(replyTweet())).not.toContain("Replying to");
  });
});

describe("photo and link helpers", () => {
  test("forces name=orig while keeping other query params", () => {
    expect(getOriginalResolutionPhotoUrl("https://pbs.twimg.com/media/x.jpg?name=small&a=1")).toBe(
      "https://pbs.twimg.com/media/x.jpg?name=orig&a=1",
    );
    expect(getOriginalResolutionPhotoUrl("https://pbs.twimg.com/media/x.jpg")).toBe(
      "https://pbs.twimg.com/media/x.jpg?name=orig",
    );
  });

  test("builds fxtwitter urls with optional language suffix", () => {
    expect(fxtwitterUrl("AnkanXplorer", "123")).toBe(
      "https://fxtwitter.com/AnkanXplorer/status/123",
    );
    expect(fxtwitterUrl("lau__almaraz", "456", "en")).toBe(
      "https://fxtwitter.com/lau__almaraz/status/456/en",
    );
  });
});

// ---------------------------------------------------------------- classifying

describe("classifyResponse", () => {
  test("reference fixtures", () => {
    expect(classifyResponse(tweetOf("ankan")).kind).toBe("video");
    expect(classifyResponse(tweetOf("lau")).kind).toBe("video");
    const dilo = classifyResponse(tweetOf("dilo"));
    expect(dilo.kind).toBe("quote-photos");
    expect(dilo.quotePhotos).toHaveLength(1);
    expect(dilo.mainPhotos).toHaveLength(0);
  });

  test("gif counts as video, text as text", () => {
    const gif = videoTweet();
    gif.media.videos[0].type = "gif";
    expect(classifyResponse(gif).kind).toBe("video");
    expect(classifyResponse({ text: "plain", lang: "en" }).kind).toBe("text");
  });
});

describe("buildEmbeds", () => {
  test("photo embed matches SaucyBot shape", () => {
    const tweet = tweetOf("dilo");
    const embeds = buildEmbeds(tweet);
    expect(embeds).toHaveLength(1);
    const embed = embeds[0];
    expect(embed.url).toBe(tweet.url);
    expect(embed.color).toBe(0x1da1f2);
    expect(embed.timestamp).toBe(new Date(tweet.created_timestamp * 1000).toISOString());
    expect(embed.author).toEqual({
      name: "Storm™ (@dilophosaurid)",
      icon_url: tweet.author.avatar_url,
      url: tweet.author.url,
    });
    expect(embed.fields).toEqual([
      { name: "Replies", value: "204", inline: true },
      { name: "Retweets", value: "1503", inline: true },
      { name: "Likes", value: "53844", inline: true },
      { name: "Views", value: "483423", inline: true },
    ]);
    expect(embed.image.url).toBe("https://pbs.twimg.com/media/HZsyMI6agAAxpsv.jpg?name=orig");
    expect(embed.footer).toEqual({ text: "Twitter", icon_url: TWITTER_ICON_URL });
    expect(embed.description).toContain("> **Quoting Storm™ (@dilophosaurid)**");
  });

  test("no-media embed omits image", () => {
    const embeds = buildEmbeds({ ...tweetOf("ankan"), media: undefined });
    expect(embeds).toHaveLength(1);
    expect(embeds[0].image).toBeUndefined();
    expect(embeds[0].fields).toHaveLength(4);
  });

  test("one embed per photo", () => {
    const embeds = buildEmbeds(photoTweet(8));
    expect(embeds).toHaveLength(8);
    expect(embeds.map((embed: any) => embed.image.url)).toEqual(
      Array.from({ length: 8 }, (_, i) => `https://pbs.twimg.com/media/photo${i}.jpg?name=orig`),
    );
  });
});

describe("partitionEmbeds", () => {
  test("caps four embeds per message", () => {
    const embeds = Array.from({ length: 8 }, (_, i) => ({ description: `photo ${i}` }));
    const parts = partitionEmbeds(embeds);
    expect(parts.map((part) => part.length)).toEqual([4, 4]);
  });

  test("caps total characters per message", () => {
    const embeds = Array.from({ length: 4 }, () => ({ description: "x".repeat(3000) }));
    const parts = partitionEmbeds(embeds);
    expect(parts.map((part) => part.length)).toEqual([2, 2]);
  });

  test("single oversized embed still gets its own message", () => {
    const embeds = [{ description: "x".repeat(7000) }];
    expect(partitionEmbeds(embeds).map((part) => part.length)).toEqual([1]);
  });
});

// -------------------------------------------------------------- fx client

function jsonResponse(body: any, status = 200, contentType = "application/json") {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": contentType },
  });
}

describe("createFxTwitterClient", () => {
  test("fetches, parses and caches by screen name and id", async () => {
    const calls: string[] = [];
    const client = createFxTwitterClient({
      fetchImpl: async (url: string) => {
        calls.push(url);
        return jsonResponse(fixture("ankan"));
      },
    });
    const first = await client.getTweet("AnkanXplorer", "2133528211921252795");
    const second = await client.getTweet("AnkanXplorer", "2133528211921252795");
    expect(first.ok).toBe(true);
    expect(second.ok).toBe(true);
    expect(calls).toHaveLength(1);
    expect(calls[0]).toBe("https://api.fxtwitter.com/AnkanXplorer/status/2133528211921252795");
  });

  test("retries server errors then succeeds", async () => {
    let calls = 0;
    const client = createFxTwitterClient({
      attempts: 3,
      fetchImpl: async () => {
        calls += 1;
        if (calls < 3) return jsonResponse({ code: 500, message: "API_FAIL" }, 500);
        return jsonResponse(fixture("dilo"));
      },
    });
    const result = await client.getTweet("dilophosaurid", "2133598420334223462");
    expect(result.ok).toBe(true);
    expect(calls).toBe(3);
  });

  test("maps JSON codes", async () => {
    const make = (body: any, status = 200) =>
      createFxTwitterClient({ attempts: 1, fetchImpl: async () => jsonResponse(body, status) });
    expect(await make({ code: 401, message: "PRIVATE_TWEET" }).getTweet("a", "1")).toEqual({
      ok: false,
      code: "PRIVATE_TWEET",
    });
    expect(await make({ code: 404, message: "NOT_FOUND" }).getTweet("a", "1")).toEqual({
      ok: false,
      code: "NOT_FOUND",
    });
    expect(await make({ code: 500, message: "API_FAIL" }, 500).getTweet("a", "1")).toEqual({
      ok: false,
      code: "API_FAIL",
    });
  });

  test("treats an HTML 200 response as NOT_FOUND", async () => {
    const client = createFxTwitterClient({
      attempts: 1,
      fetchImpl: async () =>
        new Response("<html>nope</html>", {
          status: 200,
          headers: { "content-type": "text/html; charset=utf-8" },
        }),
    });
    expect(await client.getTweet("a", "1")).toEqual({ ok: false, code: "NOT_FOUND" });
  });

  test("times out an attempt", async () => {
    const client = createFxTwitterClient({
      attempts: 1,
      timeoutMs: 5,
      fetchImpl: (_url: string, init: any) =>
        new Promise((_resolve, reject) => {
          init.signal.addEventListener("abort", () =>
            reject(new DOMException("aborted", "AbortError")),
          );
        }),
    });
    expect(await client.getTweet("a", "1")).toEqual({ ok: false, code: "TIMEOUT" });
  });
});

// --------------------------------------------------------------- translator

describe("translation", () => {
  test("language names come from Intl.DisplayNames", () => {
    expect(languageName("es")).toBe("Spanish");
    expect(languageName("ja")).toBe("Japanese");
  });

  test("prompt is the exact instruction plus tweet text", () => {
    expect(buildTranslationPrompt("Spanish", "Hola")).toBe(
      "Translate this X post from Spanish to English. Keep line breaks, @mentions, #hashtags, URLs and emojis unchanged. Output only the translation.\n\nHola",
    );
  });

  test("translates and caches by tweet id", async () => {
    const prompts: string[] = [];
    const translate = createTranslator({
      run: async (prompt: string) => {
        prompts.push(prompt);
        return "Hello";
      },
    });
    expect(await translate("id-1", "Hola", "es")).toBe("Hello");
    expect(await translate("id-1", "Hola", "es")).toBe("Hello");
    expect(prompts).toHaveLength(1);
    expect(prompts[0]).toContain("Translate this X post from Spanish to English.");
    expect(prompts[0]).toContain("Hola");
  });

  test("fails open on runner error", async () => {
    const translate = createTranslator({
      run: async () => {
        throw new Error("timeout");
      },
    });
    expect(await translate("id-2", "Hola", "es")).toBeNull();
  });
});

// ---------------------------------------------------------------- handler

describe("handler: reference tweets", () => {
  test("Ankan English video becomes a fxtwitter link reply", async () => {
    const { channel, sent } = fakeChannel();
    const unfurler = unfurlerFor(tweetOf("ankan"));
    const handled = await unfurler.handle(
      fakeMessage("https://x.com/AnkanXplorer/status/2133528211921252795"),
      channel,
    );
    expect(handled).toBe(true);
    expect(sent).toHaveLength(1);
    expect(sent[0].content).toBe("https://fxtwitter.com/AnkanXplorer/status/2133528211921252795");
    expect(sent[0].embeds).toBeUndefined();
    expect(sent[0].reply).toEqual({ messageReference: "msg-1", failIfNotExists: false });
    expect(sent[0].allowedMentions).toEqual({ parse: [], repliedUser: false });
  });

  test("dilo quote photo tweet becomes a photo embed with Quoting block", async () => {
    const { channel, sent } = fakeChannel();
    const unfurler = unfurlerFor(tweetOf("dilo"));
    await unfurler.handle(
      fakeMessage("https://x.com/dilophosaurid/status/2133598420334223462"),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].embeds).toHaveLength(1);
    const embed = sent[0].embeds[0];
    expect(embed.image.url).toBe("https://pbs.twimg.com/media/HZsyMI6agAAxpsv.jpg?name=orig");
    expect(embed.description).toContain("> **Quoting Storm™ (@dilophosaurid)**");
    expect(embed.fields.map((field: any) => field.name)).toEqual([
      "Replies",
      "Retweets",
      "Likes",
      "Views",
    ]);
    expect(sent[0].reply.messageReference).toBe("msg-1");
    expect(sent[0].allowedMentions.parse).toEqual([]);
  });

  test("lau Spanish video becomes a translated embed with attached mp4", async () => {
    const { channel, sent } = fakeChannel();
    const logs: Array<{ event: string; data?: any }> = [];
    const unfurler = unfurlerFor(tweetOf("lau"), {
      translate: async () => "Reed Richards: we had no way of knowing Doom was a traitor",
      headContentLength: async (url: string) =>
        url.includes("1600x960") ? 5_000_000 : 1_000_000,
      maxUploadBytes: () => 10_485_760,
      downloadVideo: async () => new Uint8Array([1, 2, 3]),
      log: (event: string, data?: any) => logs.push({ event, data }),
    });
    await unfurler.handle(
      fakeMessage("https://x.com/lau__almaraz/status/2133594531492929788"),
      channel,
    );
    expect(sent).toHaveLength(1);
    const payload = sent[0];
    expect(payload.content).toBeUndefined();
    expect(payload.embeds).toHaveLength(1);
    expect(payload.embeds[0].description.startsWith("*Translated from Spanish*")).toBe(true);
    expect(payload.embeds[0].description).toContain("we had no way of knowing");
    expect(payload.embeds[0].description).not.toContain("no teníamos");
    expect(payload.files).toHaveLength(1);
    expect(payload.files[0].name).toBe("tweet.mp4");
    expect(Buffer.isBuffer(payload.files[0].attachment)).toBe(true);
    expect(payload.reply.messageReference).toBe("msg-1");
    expect(sentEvents(logs, "translation_failed")).toBe(0);
  });

  test("non-English quote-video translates main and quote and attaches the video", async () => {
    const { channel, sent } = fakeChannel();
    const prompts: string[] = [];
    const translations: Record<string, string> = {
      "2134594173655511103":
        "No joke, if they’d woken Wanda up and told her Doom kidnapped her kids, the movie would’ve been over in 3 minutes.",
      "2134076278349443132": "oh I forgot about that HAHAHAHAHAHAHA",
    };
    const unfurler = unfurlerFor(tweetOf("aryawastakenn"), {
      translate: async (id: string, text: string, lang: string) => {
        prompts.push(`${id}:${lang}:${text}`);
        return translations[id] ?? "unexpected";
      },
      headContentLength: async () => 1_000_000,
      maxUploadBytes: () => 10_485_760,
      downloadVideo: async () => new Uint8Array([1, 2, 3]),
    });
    await unfurler.handle(
      fakeMessage("https://x.com/aryawastakenn/status/2134594173655511103"),
      channel,
    );
    expect(prompts).toEqual([
      "2134594173655511103:tr:şaka maka wandayı uyandırıp doom senin çocukları kaçırdı deseydiler film 3 dakikada bitmiş olurdu",
      "2134076278349443132:pt:@filhodaWanda ai eu esqueci isso KKKKKKKKKKKK \n\n",
    ]);
    expect(sent).toHaveLength(1);
    const payload = sent[0];
    expect(payload.content).toBeUndefined();
    expect(payload.embeds).toHaveLength(1);
    const description = payload.embeds[0].description;
    expect(description).toContain(
      "*Translated from Turkish*\nNo joke, if they’d woken Wanda up and told her Doom kidnapped her kids, the movie would’ve been over in 3 minutes.",
    );
    expect(description).toContain("> **Quoting the amazing carlos (@tuitacarlos)**");
    expect(description).toContain(
      "> *Translated from Portuguese*\n> oh I forgot about that HAHAHAHAHAHAHA",
    );
    expect(description).not.toContain("şaka maka");
    expect(description).not.toContain("ai eu esqueci");
    expect(payload.files).toHaveLength(1);
    expect(payload.files[0].name).toBe("tweet.mp4");
  });

  test("English main video with a non-English quote translates the quote", async () => {
    const tweet = tweetOf("aryawastakenn");
    tweet.lang = "en";
    tweet.text = "They should have woken Wanda up";
    const { channel, sent } = fakeChannel();
    const translatedIds: string[] = [];
    const unfurler = unfurlerFor(tweet, {
      translate: async (id: string) => {
        translatedIds.push(id);
        return "oh I forgot about that HAHAHAHAHAHAHA";
      },
      headContentLength: async () => 1_000_000,
      maxUploadBytes: () => 10_485_760,
      downloadVideo: async () => new Uint8Array([1, 2, 3]),
    });
    await unfurler.handle(
      fakeMessage("https://x.com/aryawastakenn/status/2134594173655511103"),
      channel,
    );
    expect(translatedIds).toEqual(["2134076278349443132"]);
    expect(sent).toHaveLength(1);
    const description = sent[0].embeds[0].description;
    expect(description).toContain("They should have woken Wanda up");
    expect(description).not.toContain("*Translated from Turkish*");
    expect(description).toContain(
      "> *Translated from Portuguese*\n> oh I forgot about that HAHAHAHAHAHAHA",
    );
    expect(sent[0].files[0].name).toBe("tweet.mp4");
  });

  test("translated video falls back to /en link when no variant fits", async () => {
    const { channel, sent } = fakeChannel();
    const logs: Array<{ event: string; data?: any }> = [];
    const unfurler = unfurlerFor(tweetOf("lau"), {
      translate: async () => "Translated",
      headContentLength: async () => 50_000_000,
      maxUploadBytes: () => 10_485_760,
      log: (event: string, data?: any) => logs.push({ event, data }),
    });
    await unfurler.handle(
      fakeMessage("https://x.com/lau__almaraz/status/2133594531492929788"),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].content).toBe(
      "https://fxtwitter.com/lau__almaraz/status/2133594531492929788/en",
    );
    expect(sent[0].embeds).toBeUndefined();
    expect(sentEvents(logs, "translation_fallback")).toBe(1);
  });
});

describe("handler: reply parent", () => {
  test("a reply tweet quotes the post it answers", async () => {
    const { channel, sent } = fakeChannel();
    const fetched: string[] = [];
    const unfurler = createTweetUnfurler({
      isOwner: (id: string) => id === "owner-1",
      fetchTweet: async (screenName: string, id: string): Promise<FxTweetResult> => {
        fetched.push(`${screenName}/${id}`);
        const tweet = id === replyParent().id ? replyParent() : replyTweet();
        return { ok: true, tweet };
      },
    });
    await unfurler.handle(
      fakeMessage("https://x.com/witt_mantri/status/2135322198999257279"),
      channel,
    );
    expect(fetched).toEqual([
      "witt_mantri/2135322198999257279",
      "JoshHansen25/2135175396895150148",
    ]);
    expect(sent).toHaveLength(1);
    const description = sent[0].embeds[0].description;
    expect(description).toContain("And Natasha Romanoff");
    expect(description).toContain("> **Replying to Dinkleberg (@JoshHansen25)**");
    expect(description).toContain(
      "> It’s crazy how many people don’t understand one of the main rules of comic books. " +
        "Only people who stay dead are Uncle Ben and Batman’s Parents.",
    );
    expect(sent[0].reply.messageReference).toBe("msg-1");
    expect(sent[0].allowedMentions.parse).toEqual([]);
  });

  test("a failed parent fetch keeps the reply-only embed and logs", async () => {
    const { channel, sent } = fakeChannel();
    const logs: Array<{ event: string; data?: any }> = [];
    const unfurler = createTweetUnfurler({
      isOwner: (id: string) => id === "owner-1",
      fetchTweet: async (_screenName: string, id: string): Promise<FxTweetResult> =>
        id === replyTweet().id ? { ok: true, tweet: replyTweet() } : { ok: false, code: "NOT_FOUND" },
      log: (event: string, data?: any) => logs.push({ event, data }),
    });
    await unfurler.handle(
      fakeMessage("https://x.com/witt_mantri/status/2135322198999257279"),
      channel,
    );
    expect(sent).toHaveLength(1);
    const description = sent[0].embeds[0].description;
    expect(description).toContain("And Natasha Romanoff");
    expect(description).not.toContain("Replying to");
    expect(sentEvents(logs, "tweet_reply_parent_failed")).toBe(1);
  });

  test("a sensitive parent is skipped outside an age-restricted channel", async () => {
    const logs: Array<{ event: string; data?: any }> = [];
    const fetchTweet = async (_screenName: string, id: string): Promise<FxTweetResult> => ({
      ok: true,
      tweet: id === replyParent().id ? replyParent({ possibly_sensitive: true }) : replyTweet(),
    });

    const safe = fakeChannel();
    await createTweetUnfurler({
      isOwner: () => false,
      fetchTweet,
      log: (event: string, data?: any) => logs.push({ event, data }),
    }).handle(fakeMessage("https://x.com/witt_mantri/status/2135322198999257279"), safe.channel);
    expect(safe.sent[0].embeds[0].description).not.toContain("Replying to");
    expect(sentEvents(logs, "tweet_reply_parent_sensitive_skipped")).toBe(1);

    const adult = fakeChannel({ nsfw: true });
    await createTweetUnfurler({ isOwner: () => false, fetchTweet }).handle(
      fakeMessage("https://x.com/witt_mantri/status/2135322198999257279"),
      adult.channel,
    );
    expect(adult.sent[0].embeds[0].description).toContain(
      "> **Replying to Dinkleberg (@JoshHansen25)**",
    );
  });

  test("a non-English parent is translated inside the block", async () => {
    const { channel, sent } = fakeChannel();
    const translatedIds: string[] = [];
    const unfurler = createTweetUnfurler({
      isOwner: () => false,
      fetchTweet: async (_screenName: string, id: string): Promise<FxTweetResult> => ({
        ok: true,
        tweet:
          id === replyParent().id ? replyParent({ text: "hola", lang: "es" }) : replyTweet(),
      }),
      translate: async (id: string) => {
        translatedIds.push(id);
        return "hello";
      },
    });
    await unfurler.handle(
      fakeMessage("https://x.com/witt_mantri/status/2135322198999257279"),
      channel,
    );
    expect(translatedIds).toEqual([replyParent().id]);
    const description = sent[0].embeds[0].description;
    expect(description).toContain(
      "> **Replying to Dinkleberg (@JoshHansen25)**\n> *Translated from Spanish*\n> hello",
    );
    expect(description).not.toContain("> hola");
  });

  test("a quoted tweet is not replaced by a reply parent lookup", async () => {
    const { channel, sent } = fakeChannel();
    const fetched: string[] = [];
    const unfurler = createTweetUnfurler({
      isOwner: () => false,
      fetchTweet: async (screenName: string, id: string): Promise<FxTweetResult> => {
        fetched.push(`${screenName}/${id}`);
        return {
          ok: true,
          tweet: replyTweet({
            quote: { text: "quoted", lang: "en", author: { name: "Q", screen_name: "q" } },
          }),
        };
      },
    });
    await unfurler.handle(
      fakeMessage("https://x.com/witt_mantri/status/2135322198999257279"),
      channel,
    );
    expect(fetched).toEqual(["witt_mantri/2135322198999257279"]);
    expect(sent[0].embeds[0].description).toContain("**Quoting Q (@q)**");
    expect(sent[0].embeds[0].description).not.toContain("Replying to");
  });
});

describe("handler: media shapes", () => {
  test("eight photos become two messages of four embeds", async () => {
    const { channel, sent } = fakeChannel();
    const unfurler = unfurlerFor(photoTweet(8));
    await unfurler.handle(fakeMessage("https://x.com/photouser/status/900000000000000001"), channel);
    expect(sent).toHaveLength(2);
    expect(sent.map((payload) => payload.embeds.length)).toEqual([4, 4]);
    for (const payload of sent) {
      expect(payload.reply.messageReference).toBe("msg-1");
      expect(payload.allowedMentions).toEqual({ parse: [], repliedUser: false });
    }
  });

  test("four photos stay in one message", async () => {
    const { channel, sent } = fakeChannel();
    await unfurlerFor(photoTweet(4)).handle(
      fakeMessage("https://x.com/photouser/status/900000000000000001"),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].embeds).toHaveLength(4);
  });

  test("gif becomes a link reply", async () => {
    const tweet = videoTweet();
    tweet.media.videos[0].type = "gif";
    const { channel, sent } = fakeChannel();
    await unfurlerFor(tweet).handle(
      fakeMessage("https://x.com/videouser/status/900000000000000002"),
      channel,
    );
    expect(sent[0].content).toBe("https://fxtwitter.com/videouser/status/900000000000000002");
  });

  test("quote with photos builds photo embeds from the quoted tweet", async () => {
    const quoted = photoTweet(2, { id: "quote-1" });
    const tweet = {
      ...videoTweet(),
      media: undefined,
      quote: quoted,
      text: "look at this",
    };
    const { channel, sent } = fakeChannel();
    await unfurlerFor(tweet).handle(
      fakeMessage("https://x.com/videouser/status/900000000000000002"),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].embeds).toHaveLength(2);
    expect(sent[0].embeds[0].image.url).toBe("https://pbs.twimg.com/media/photo0.jpg?name=orig");
    expect(sent[0].embeds[0].description).toContain("> **Quoting Photo User (@photouser)**");
  });

  test("quote with video becomes a link reply", async () => {
    const tweet = {
      ...photoTweet(0),
      media: undefined,
      quote: videoTweet(),
      text: "look",
    };
    const { channel, sent } = fakeChannel();
    await unfurlerFor(tweet).handle(
      fakeMessage("https://x.com/photouser/status/900000000000000001"),
      channel,
    );
    expect(sent[0].content).toBe("https://fxtwitter.com/photouser/status/900000000000000001");
  });

  test("text over 4096 characters falls back to the link reply", async () => {
    const tweet = { ...photoTweet(1), media: undefined, text: "a".repeat(4097) };
    const { channel, sent } = fakeChannel();
    await unfurlerFor(tweet).handle(
      fakeMessage("https://x.com/photouser/status/900000000000000001"),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].content).toBe("https://fxtwitter.com/photouser/status/900000000000000001");
    expect(sent[0].embeds).toBeUndefined();
  });
});

describe("handler: suppress original message embeds", () => {
  const link = "https://x.com/photouser/status/900000000000000001";

  test("suppresses original message embeds after sending the reply", async () => {
    const trace: string[] = [];
    const { channel, sent } = fakeChannel({ trace });
    const suppressCalls: boolean[] = [];
    const handled = await unfurlerFor(photoTweet(1)).handle(
      fakeMessage(link, { trace, suppressCalls }),
      channel,
    );
    expect(handled).toBe(true);
    expect(sent).toHaveLength(1);
    expect(suppressCalls).toEqual([true]);
    expect(trace).toEqual(["send", "suppress"]);
  });

  test("suppresses after video link reply", async () => {
    const { channel, sent } = fakeChannel();
    const suppressCalls: boolean[] = [];
    await unfurlerFor(videoTweet()).handle(
      fakeMessage("https://x.com/videouser/status/900000000000000002", { suppressCalls }),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(suppressCalls).toEqual([true]);
  });

  test("does not suppress when tweet fetch fails", async () => {
    const { channel, sent } = fakeChannel();
    const suppressCalls: boolean[] = [];
    await createTweetUnfurler({
      isOwner: () => false,
      fetchTweet: async () => ({ ok: false, code: "NOT_FOUND" }),
    }).handle(fakeMessage(link, { suppressCalls }), channel);
    expect(sent).toHaveLength(0);
    expect(suppressCalls).toEqual([]);
  });

  test("does not suppress when sensitive tweet is skipped", async () => {
    const { channel, sent } = fakeChannel({ nsfw: false });
    const suppressCalls: boolean[] = [];
    const tweet = { ...photoTweet(1), possibly_sensitive: true };
    await unfurlerFor(tweet).handle(fakeMessage(link, { suppressCalls }), channel);
    expect(sent).toHaveLength(0);
    expect(suppressCalls).toEqual([]);
  });

  test("suppresses with multiple links when at least one reply succeeded", async () => {
    const { channel, sent } = fakeChannel();
    const suppressCalls: boolean[] = [];
    let calls = 0;
    const unfurler = createTweetUnfurler({
      isOwner: () => false,
      fetchTweet: async (): Promise<FxTweetResult> => {
        calls += 1;
        return calls === 1
          ? { ok: false, code: "NOT_FOUND" }
          : { ok: true, tweet: photoTweet(1) };
      },
    });
    await unfurler.handle(
      fakeMessage(`${link} https://x.com/photouser/status/900000000000000003`, { suppressCalls }),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(suppressCalls).toEqual([true]);
  });

  test("does not suppress when the channel capability rejects the message", async () => {
    const { channel, sent } = fakeChannel();
    const suppressCalls: boolean[] = [];
    const handled = await createTweetUnfurler({
      isOwner: () => false,
      hasCapability: async () => false,
      fetchTweet: async () => ({ ok: true, tweet: photoTweet(1) }),
    }).handle(fakeMessage(link, { suppressCalls }), channel);
    expect(handled).toBe(false);
    expect(sent).toHaveLength(0);
    expect(suppressCalls).toEqual([]);
  });

  test("does not suppress for owner link plus text", async () => {
    const { channel, sent } = fakeChannel();
    const suppressCalls: boolean[] = [];
    const handled = await createTweetUnfurler({
      isOwner: () => true,
      fetchTweet: async () => ({ ok: true, tweet: photoTweet(1) }),
    }).handle(fakeMessage(`explain ${link}`, { authorId: "owner", suppressCalls }), channel);
    expect(handled).toBe(false);
    expect(sent).toHaveLength(0);
    expect(suppressCalls).toEqual([]);
  });

  test("missing suppressEmbeds method is ignored", async () => {
    const { channel, sent } = fakeChannel();
    const message = fakeMessage(link);
    delete message.suppressEmbeds;
    const handled = await unfurlerFor(photoTweet(1)).handle(message, channel);
    expect(handled).toBe(true);
    expect(sent).toHaveLength(1);
  });

  test("suppression failure is logged and does not fail the handled unfurl", async () => {
    const { channel, sent } = fakeChannel();
    const logs: Array<{ event: string; data?: any }> = [];
    const handled = await unfurlerFor(photoTweet(1), {
      log: (event: string, data?: any) => logs.push({ event, data }),
    }).handle(
      fakeMessage(link, { suppressError: new Error("Missing Permissions") }),
      channel,
    );
    expect(handled).toBe(true);
    expect(sent).toHaveLength(1);
    expect(logs).toContainEqual({
      event: "tweet_suppress_failed",
      data: { message_id: "msg-1", reason: "Missing Permissions" },
    });
  });
});

describe("handler: failures and safety", () => {
  const cases: Array<[string, FxTweetResult]> = [
    ["PRIVATE_TWEET", { ok: false, code: "PRIVATE_TWEET" }],
    ["NOT_FOUND", { ok: false, code: "NOT_FOUND" }],
    ["API_FAIL", { ok: false, code: "API_FAIL" }],
    ["TIMEOUT", { ok: false, code: "TIMEOUT" }],
  ];

  for (const [label, result] of cases) {
    test(`${label} is silent but consumes the message`, async () => {
      const { channel, sent } = fakeChannel();
      const logs: Array<{ event: string }> = [];
      const unfurler = createTweetUnfurler({
        isOwner: () => false,
        fetchTweet: async () => result,
        log: (event: string) => logs.push({ event }),
      });
      const handled = await unfurler.handle(
        fakeMessage("https://x.com/a/status/1", { authorId: "other" }),
        channel,
      );
      expect(handled).toBe(true);
      expect(sent).toHaveLength(0);
      expect(logs.some((entry) => entry.event === "tweet_fetch_failed")).toBe(true);
    });
  }

  test("possibly_sensitive is dropped outside age-restricted channels", async () => {
    const tweet = { ...photoTweet(1), possibly_sensitive: true };
    const { channel, sent } = fakeChannel({ nsfw: false });
    await unfurlerFor(tweet).handle(
      fakeMessage("https://x.com/photouser/status/900000000000000001"),
      channel,
    );
    expect(sent).toHaveLength(0);
  });

  test("possibly_sensitive is allowed in an NSFW channel", async () => {
    const tweet = { ...photoTweet(1), possibly_sensitive: true };
    const { channel, sent } = fakeChannel({ nsfw: true });
    await unfurlerFor(tweet).handle(
      fakeMessage("https://x.com/photouser/status/900000000000000001"),
      channel,
    );
    expect(sent).toHaveLength(1);
  });

  test("possibly_sensitive in a thread checks the parent channel", async () => {
    const tweet = { ...photoTweet(1), possibly_sensitive: true };
    const { channel, sent } = fakeChannel({ nsfw: false, parent: { nsfw: true } });
    await unfurlerFor(tweet).handle(
      fakeMessage("https://x.com/photouser/status/900000000000000001"),
      channel,
    );
    expect(sent).toHaveLength(1);
  });
});

describe("handler: translation failure modes", () => {
  function lauDeps(extra: Partial<TweetUnfurlerDeps>) {
    return {
      headContentLength: async () => 1_000_000,
      maxUploadBytes: () => 10_485_760,
      downloadVideo: async () => new Uint8Array([1]),
      ...extra,
    } satisfies Partial<TweetUnfurlerDeps>;
  }

  test("translator failure falls open to the original text", async () => {
    const { channel, sent } = fakeChannel();
    const logs: Array<{ event: string }> = [];
    const unfurler = unfurlerFor(
      tweetOf("lau"),
      lauDeps({
        translate: async () => null,
        log: (event: string) => logs.push({ event }),
      }),
    );
    await unfurler.handle(
      fakeMessage("https://x.com/lau__almaraz/status/2133594531492929788"),
      channel,
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].embeds[0].description).toContain("no teníamos");
    expect(sent[0].embeds[0].description).not.toContain("Translated from");
    expect(sentEvents(logs as any, "translation_failed")).toBe(1);
  });

  test("privacy filter block falls back to the original text", async () => {
    const { channel, sent } = fakeChannel();
    const logs: Array<{ event: string }> = [];
    const unfurler = unfurlerFor(
      tweetOf("lau"),
      lauDeps({
        translate: async () => "Translated",
        safeOutbound: async () => ["reply blocked by privacy filter"],
        log: (event: string) => logs.push({ event }),
      }),
    );
    await unfurler.handle(
      fakeMessage("https://x.com/lau__almaraz/status/2133594531492929788"),
      channel,
    );
    expect(sent[0].embeds[0].description).toContain("no teníamos");
    expect(sentEvents(logs as any, "translation_failed")).toBe(1);
  });

  test("unexpected chunking falls back to the original text", async () => {
    const { channel, sent } = fakeChannel();
    const logs: Array<{ event: string }> = [];
    const unfurler = unfurlerFor(
      tweetOf("lau"),
      lauDeps({
        translate: async () => "Translated",
        safeOutbound: async () => ["one", "two"],
        log: (event: string) => logs.push({ event }),
      }),
    );
    await unfurler.handle(
      fakeMessage("https://x.com/lau__almaraz/status/2133594531492929788"),
      channel,
    );
    expect(sent[0].embeds[0].description).toContain("no teníamos");
    expect(sentEvents(logs as any, "translation_failed")).toBe(1);
  });

  test("safe outbound output is what enters the embed", async () => {
    const { channel, sent } = fakeChannel();
    const unfurler = unfurlerFor(
      tweetOf("lau"),
      lauDeps({
        translate: async () => "raw translation",
        safeOutbound: async () => ["sanitized translation"],
      }),
    );
    await unfurler.handle(
      fakeMessage("https://x.com/lau__almaraz/status/2133594531492929788"),
      channel,
    );
    expect(sent[0].embeds[0].description).toContain("sanitized translation");
    expect(sent[0].embeds[0].description).not.toContain("raw translation");
  });

  test("translations are cached by tweet id", async () => {
    const { channel } = fakeChannel();
    let calls = 0;
    const unfurler = unfurlerFor(
      tweetOf("lau"),
      lauDeps({
        translate: async () => {
          calls += 1;
          return "Translated";
        },
      }),
    );
    const msg = fakeMessage("https://x.com/lau__almaraz/status/2133594531492929788");
    await unfurler.handle(msg, channel);
    await unfurler.handle(msg, channel);
    expect(calls).toBe(1);
  });
});

describe("handler: gating", () => {
  const link = "https://x.com/a/status/1";

  test("ignores bot messages", async () => {
    const { channel, sent } = fakeChannel();
    const handled = await unfurlerFor(photoTweet(1)).handle(
      fakeMessage(link, { bot: true }),
      channel,
    );
    expect(handled).toBe(false);
    expect(sent).toHaveLength(0);
  });

  test("ignores messages without tweet links", async () => {
    const { channel, sent } = fakeChannel();
    const handled = await unfurlerFor(photoTweet(1)).handle(fakeMessage("hello"), channel);
    expect(handled).toBe(false);
    expect(sent).toHaveLength(0);
  });

  test("owner messages with extra text are left to the agent turn", async () => {
    const { channel, sent } = fakeChannel();
    const handled = await unfurlerFor(photoTweet(1)).handle(
      fakeMessage(`${link} what do you think?`, { authorId: "owner-1" }),
      channel,
    );
    expect(handled).toBe(false);
    expect(sent).toHaveLength(0);
  });

  test("owner messages with only links unfurl", async () => {
    const { channel, sent } = fakeChannel();
    const handled = await unfurlerFor(photoTweet(1)).handle(
      fakeMessage(`  ${link}  `, { authorId: "owner-1" }),
      channel,
    );
    expect(handled).toBe(true);
    expect(sent).toHaveLength(1);
  });

  test("owner messages with real X share query strings unfurl", async () => {
    const { channel, sent } = fakeChannel();
    const handled = await unfurlerFor(photoTweet(1)).handle(
      fakeMessage(
        "https://x.com/WholesomeMeme/status/1?a=Gx6J6sfB74e7LkMhng8&s=33",
        { authorId: "owner-1" },
      ),
      channel,
    );
    expect(handled).toBe(true);
    expect(sent).toHaveLength(1);
  });

  test("non-owner messages with extra text still unfurl", async () => {
    const { channel, sent } = fakeChannel();
    const handled = await unfurlerFor(photoTweet(1)).handle(
      fakeMessage(`look ${link}`, { authorId: "other" }),
      channel,
    );
    expect(handled).toBe(true);
    expect(sent).toHaveLength(1);
  });

  test("capability gate blocks when disabled", async () => {
    const { channel, sent } = fakeChannel();
    const handled = await unfurlerFor(photoTweet(1), {
      hasCapability: async () => false,
    }).handle(fakeMessage(link), channel);
    expect(handled).toBe(false);
    expect(sent).toHaveLength(0);
  });

  test("replies once per distinct tweet in message order", async () => {
    const { channel, sent } = fakeChannel();
    let id = 0;
    const unfurler = createTweetUnfurler({
      isOwner: () => false,
      fetchTweet: async (): Promise<FxTweetResult> => {
        id += 1;
        return { ok: true, tweet: photoTweet(1, { id: `tweet-${id}` }) };
      },
    });
    const handled = await unfurler.handle(
      fakeMessage(`${link} https://x.com/b/status/2 https://x.com/a/status/1`, {
        authorId: "other",
      }),
      channel,
    );
    expect(handled).toBe(true);
    expect(sent).toHaveLength(2);
    expect(sent[0].embeds[0].image.url).toBe("https://pbs.twimg.com/media/photo0.jpg?name=orig");
  });
});
