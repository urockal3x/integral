import { clamp, topicSkill } from "./skill";
import { TOPICS_BY_ID } from "./topics";
import type { EngagementEstimate, Post, RankedPost, RankingContext, SkillRecord } from "./types";
import { DEFAULT_WEIGHTS, type RankingWeights } from "./weights";

const HOUR_MS = 3_600_000;

/** Predicted-engagement score. Posts with no estimate yet get a neutral 1.0. */
export function engagementScore(e: EngagementEstimate | undefined, w: RankingWeights): number {
  if (!e) return 1.0;
  const ew = w.engagement;
  const raw =
    e.like * ew.like +
    e.reply * ew.reply +
    e.mutualReply * ew.mutualReply +
    e.repost * ew.repost +
    e.quote * ew.quote +
    e.copyLink * ew.copyLink +
    e.dwell2m * ew.dwell2m +
    e.notInterested * ew.notInterested +
    e.report * ew.report;
  return Math.max(0.1, raw);
}

/** A delayed pick stays hidden from everyone except its author until visibleAt. */
export function isVisibleTo(post: Post, viewerId: string | null, now: Date): boolean {
  if (!post.pick) return true;
  if (viewerId !== null && post.authorId === viewerId) return true;
  return post.pick.visibleAt.getTime() <= now.getTime();
}

function passesFilters(post: Post, ctx: RankingContext, w: RankingWeights): boolean {
  const ageHours = (ctx.now.getTime() - post.createdAt.getTime()) / HOUR_MS;
  if (ageHours > w.maxAgeHours) return false;
  if (!isVisibleTo(post, ctx.viewerId, ctx.now)) return false;

  const market = ctx.market ?? "all";
  if (market !== "all" && TOPICS_BY_ID.get(post.topicId)?.market !== market) return false;
  if (ctx.topicId && post.topicId !== ctx.topicId) return false;
  return true;
}

/**
 * Ranks the For You feed: predicted engagement × the author's verified skill in the post's topic,
 * then author-diversity and out-of-network adjustments.
 *
 * Pure function: no database or network access. The caller supplies candidate posts and skill records.
 */
export function rankFeed(
  posts: readonly Post[],
  ctx: RankingContext,
  weights: RankingWeights = DEFAULT_WEIGHTS,
): RankedPost[] {
  const w = weights;
  const recordsByAuthor = new Map<string, SkillRecord[]>();
  for (const r of ctx.skillRecords) {
    const list = recordsByAuthor.get(r.userId) ?? [];
    list.push(r);
    recordsByAuthor.set(r.userId, list);
  }

  // Sources + filters: dedupe, age, delayed-pick visibility, feed tab.
  const seen = new Set<string>();
  const candidates = posts.filter((p) => {
    if (seen.has(p.id)) return false;
    seen.add(p.id);
    return passesFilters(p, ctx, w);
  });

  // Scoring: engagement × topic skill multiplier.
  const scored = candidates.map((post) => {
    const authorRecords = recordsByAuthor.get(post.authorId) ?? [];
    const record = authorRecords.find((r) => r.topicId === post.topicId) ?? null;
    const own = record ? topicSkill(record, w) : { skill: 0, confidence: 0 };

    let spillover = 0;
    if (w.topicMatchStrictness < 1 && authorRecords.length > 0) {
      spillover = authorRecords.reduce((acc, r) => acc + topicSkill(r, w).skill, 0) / authorRecords.length;
    }
    const effectiveSkill = w.topicMatchStrictness * own.skill + (1 - w.topicMatchStrictness) * spillover;
    const skillMultiplier = clamp(1 + effectiveSkill * w.skillBoostStrength, w.minMultiplier, w.maxMultiplier);
    const base = engagementScore(post.engagement, w);

    return {
      post,
      record,
      prelim: base * skillMultiplier,
      base,
      own,
      skillMultiplier,
    };
  });

  // Adjustments: author diversity (in score order), then out-of-network discount.
  scored.sort(byScoreThenRecency((s) => s.prelim));
  const authorCounts = new Map<string, number>();
  const ranked: RankedPost[] = scored.map((s) => {
    const idx = authorCounts.get(s.post.authorId) ?? 0;
    authorCounts.set(s.post.authorId, idx + 1);
    const diversityFactor = Math.pow(w.authorDiversityDecay, idx);

    const inNetwork = ctx.followingIds.has(s.post.authorId) || s.post.authorId === ctx.viewerId;
    const outOfNetworkFactor =
      inNetwork || s.skillMultiplier >= w.outOfNetworkBreakthrough ? 1 : w.outOfNetworkDiscount;

    return {
      post: s.post,
      record: s.record,
      score: s.prelim * diversityFactor * outOfNetworkFactor,
      breakdown: {
        engagementScore: s.base,
        skill: s.own.skill,
        confidence: s.own.confidence,
        sampleSize: s.record?.n ?? 0,
        skillMultiplier: s.skillMultiplier,
        diversityFactor,
        outOfNetworkFactor,
        inNetwork,
      },
    };
  });

  ranked.sort(byScoreThenRecency((r) => r.score));
  return ctx.limit !== undefined ? ranked.slice(0, ctx.limit) : ranked;
}

/** Highest score first; ties go to the newer post, then by id, so order is deterministic. */
function byScoreThenRecency<T extends { post: Post }>(score: (x: T) => number) {
  return (a: T, b: T) =>
    score(b) - score(a) ||
    b.post.createdAt.getTime() - a.post.createdAt.getTime() ||
    a.post.id.localeCompare(b.post.id);
}
