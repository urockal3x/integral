import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";
import {
  MARKETS,
  TOPICS_BY_ID,
  isMarket,
  rankFeed,
  type Market,
  type RankedPost,
  type SkillRecord,
} from "@/lib/ranking";
import { confidenceInterval95 } from "@/lib/scoring";
import {
  SAMPLE_AUTHORS,
  SAMPLE_RECORDS,
  SAMPLE_VIEWER_FOLLOWS,
  buildSamplePosts,
} from "@/lib/sample-data";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

export default function Home({ searchParams }: { searchParams: SearchParams }) {
  return (
    <main className="mx-auto w-full max-w-2xl px-4 py-8">
      <header className="mb-6">
        <h1 className="text-2xl font-bold tracking-tight">Integral</h1>
        <p className="text-sm text-neutral-500 dark:text-neutral-400">
          A feed that pushes sharps, not engagement bait.
        </p>
      </header>
      <p className="mb-6 rounded-lg border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs text-amber-800 dark:text-amber-300">
        Sample data. All accounts and records here are made up. Real sign-up comes next.
      </p>
      <Suspense fallback={<p className="text-sm text-neutral-500">Loading feed…</p>}>
        <Feed searchParams={searchParams} />
      </Suspense>
    </main>
  );
}

async function Feed({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  await connection(); // the feed depends on the current time, so render it per request
  const market: Market | "all" = isMarket(params.market) ? params.market : "all";
  const now = new Date();

  const ranked = rankFeed(buildSamplePosts(now), {
    viewerId: null,
    followingIds: SAMPLE_VIEWER_FOLLOWS,
    skillRecords: SAMPLE_RECORDS,
    now,
    market,
  });

  return (
    <>
      <nav className="mb-5 flex flex-wrap gap-1.5" aria-label="Feed tabs">
        {[{ id: "all", label: "All" }, ...MARKETS].map((tab) => {
          const active = tab.id === market;
          return (
            <Link
              key={tab.id}
              href={tab.id === "all" ? "/" : `/?market=${tab.id}`}
              aria-current={active ? "page" : undefined}
              className={
                "rounded-full border px-3 py-1 text-sm transition " +
                (active
                  ? "border-indigo-600 bg-indigo-600 text-white"
                  : "border-neutral-300 hover:border-neutral-500 dark:border-neutral-700 dark:hover:border-neutral-500")
              }
            >
              {tab.label}
            </Link>
          );
        })}
      </nav>

      {ranked.length === 0 ? (
        <p className="text-sm text-neutral-500">No posts in this tab yet.</p>
      ) : (
        <ol className="space-y-3">
          {ranked.map((r, i) => (
            <li key={r.post.id}>
              <PostCard ranked={r} rank={i + 1} now={now} />
            </li>
          ))}
        </ol>
      )}
    </>
  );
}

function PostCard({ ranked, rank, now }: { ranked: RankedPost; rank: number; now: Date }) {
  const { post, breakdown, record } = ranked;
  const author = SAMPLE_AUTHORS.find((a) => a.id === post.authorId);
  const topic = TOPICS_BY_ID.get(post.topicId);
  const mult = breakdown.skillMultiplier;
  const multClass =
    mult >= 1.3
      ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"
      : mult < 0.85
        ? "border-rose-500/40 bg-rose-500/10 text-rose-700 dark:text-rose-300"
        : "border-neutral-300 text-neutral-600 dark:border-neutral-700 dark:text-neutral-300";

  return (
    <article className="rounded-xl border border-neutral-200 p-4 dark:border-neutral-800">
      <div className="mb-2 flex flex-wrap items-start justify-between gap-2">
        <div>
          <div className="flex flex-wrap items-baseline gap-x-1.5">
            <span className="text-xs text-neutral-400">#{rank}</span>
            <span className="font-semibold">{author?.name}</span>
            <span className="text-sm text-neutral-500">{author?.handle}</span>
            <span className="text-sm text-neutral-400">· {timeAgo(post.createdAt, now)}</span>
          </div>
          <div className="mt-1 flex flex-wrap gap-1.5 text-xs">
            <span className="rounded-full bg-neutral-100 px-2 py-0.5 dark:bg-neutral-800">{topic?.name}</span>
            <span className="rounded-full bg-neutral-100 px-2 py-0.5 text-neutral-500 dark:bg-neutral-800 dark:text-neutral-400">
              {breakdown.inNetwork ? "Following" : "Discover"}
            </span>
          </div>
        </div>
        <span className={`rounded-full border px-2 py-0.5 font-mono text-xs ${multClass}`}>
          {mult.toFixed(2)}× topic skill
        </span>
      </div>

      <p className="mb-3 leading-relaxed">{post.body}</p>

      {post.pick && (
        <div className="mb-3 rounded-lg border border-sky-500/30 bg-sky-500/5 p-3 text-sm">
          <div className="flex flex-wrap items-center gap-x-2">
            <span className="text-xs font-semibold text-sky-700 dark:text-sky-300">🔒 PICK</span>
            <span className="font-mono font-semibold">
              {post.pick.selection} @ {post.pick.priceAtPost}
            </span>
            <span className="text-neutral-500">· {post.pick.marketLabel}</span>
            {post.pick.isLive && (
              <span className="rounded-full bg-rose-500/15 px-1.5 text-[10px] text-rose-600">LIVE</span>
            )}
          </div>
          <p className="mt-1 text-neutral-600 dark:text-neutral-300">
            <span className="text-neutral-400">Thesis:</span> {post.pick.thesis}
          </p>
        </div>
      )}

      <p className="font-mono text-xs text-neutral-500">{describeRecord(record)}</p>
    </article>
  );
}

function describeRecord(record: SkillRecord | null): string {
  if (!record) return "No verified record in this topic (neutral 1.00×)";
  const { low, high } = confidenceInterval95(record);
  const unit = record.metric === "start_sit_edge" ? " pts" : "%";
  const fmt = (v: number) => `${v >= 0 ? "+" : ""}${(v * 100).toFixed(1)}${unit}`;
  const label = {
    clv: "CLV",
    excess_return: "vs. benchmark",
    start_sit_edge: "start/sit edge",
    roi: "ROI",
  }[record.metric];
  return `${fmt(record.mean)} ${label} over ${record.n} picks (95% range ${fmt(low)} to ${fmt(high)})`;
}

function timeAgo(date: Date, now: Date): string {
  const minutes = Math.max(0, Math.round((now.getTime() - date.getTime()) / 60_000));
  if (minutes < 60) return `${minutes}m`;
  return `${Math.round(minutes / 60)}h`;
}
