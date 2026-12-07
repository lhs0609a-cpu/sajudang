import fs from "node:fs";
import path from "node:path";

/**
 * 읽을거리 — 검색으로 들어오는 길 (docs/15 §7).
 *
 * ★ 글은 `content/journal/*.md` 에 삽니다. 파일 하나가 글 하나요.
 *   밑줄(`_`)로 시작하는 파일은 안 읽습니다 (`_template.md`).
 *
 * ★ 이 파일은 **서버에서만** 돕니다 (fs). 화면은 빌드할 때 한 번 굽고
 *   (`generateStaticParams`), 크롤러는 구워 둔 HTML 을 읽습니다.
 *   진입 화면이 `"use client"` 라 본문이 검색에 안 잡히던 자리를 이 길이
 *   메웁니다.
 *
 * ★ 문장 뱅크(`seed/bank.json`)와 **무관합니다.** 여기 글은 공개하려고
 *   쓴 글이고, 뱅크는 서버 전용이오. 섞지 마시오.
 *
 * ★ 글도 가드를 지납니다 — `tests/test_journal.py` 가 제목·한 줄·본문을
 *   `engine/guard` 에 넣어 봅니다 (적중률·과학·시점 확정 금지 · docs/11).
 */
export const JOURNAL_CONCERNS = [
  "money", "work", "love", "people", "dir", "health", "real_estate",
] as const;
export type JournalConcern = (typeof JOURNAL_CONCERNS)[number];

export interface JournalPost {
  slug: string;
  /** 글 번호. 계측에는 **이 수만** 실립니다 — 제목도 주소도 안 실소. */
  no: number;
  title: string;
  desc: string;
  /** 쓴 날 (YYYY-MM-DD). 지어내지 않습니다 — 글머리에 적힌 그대로. */
  date: string;
  /**
   * 고친 날 (YYYY-MM-DD) — **실제로 고쳤을 때만** 적습니다. 지도의 lastmod 와
   * 구조화 데이터의 dateModified 가 이 값을 봅니다. 안 고친 글을 고쳤다고
   * 적으면 검색엔진이 이 집의 날짜를 통째로 안 믿게 되오 (docs/15 §8).
   */
  updated?: string;
  /** 이 글이 닿는 고민. 글 끝 단추가 이 고민을 들고 진입으로 갑니다. */
  concern: JournalConcern;
  /** 글 끝 단추 위에 서는 한 줄. */
  ask: string;
  html: string;
}

const DIR = path.join(process.cwd(), "content", "journal");

function esc(s: string): string {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/** 줄 안 꾸밈 — 굵게와 **집 안 링크**만. 바깥 주소는 링크로 안 겁니다. */
function inline(s: string): string {
  return esc(s)
    .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
    .replace(/\[([^\]]+)\]\((\/[^)\s]*)\)/g, '<a href="$2">$1</a>');
}

/** 작은 마크다운 — 소제목(## ###) · 문단 · 목록(-) · 인용(>). 그 밖은 문단이오. */
export function renderMarkdown(md: string): string {
  const out: string[] = [];
  for (const raw of md.replace(/\r\n/g, "\n").split(/\n{2,}/)) {
    const block = raw.trim();
    if (!block) continue;
    const lines = block.split("\n").map((l) => l.trim());
    if (block.startsWith("### ")) out.push(`<h3>${inline(block.slice(4))}</h3>`);
    else if (block.startsWith("## ")) out.push(`<h2>${inline(block.slice(3))}</h2>`);
    else if (lines.every((l) => l.startsWith("- ")))
      out.push("<ul>" + lines.map((l) => `<li>${inline(l.slice(2))}</li>`).join("") + "</ul>");
    else if (lines.every((l) => l.startsWith(">")))
      out.push(`<blockquote>${inline(lines.map((l) => l.replace(/^>\s?/, "")).join(" "))}</blockquote>`);
    else out.push(`<p>${inline(lines.join(" "))}</p>`);
  }
  return out.join("\n");
}

function parse(file: string): JournalPost {
  let src = fs.readFileSync(path.join(DIR, file), "utf8");
  if (src.charCodeAt(0) === 0xfeff) src = src.slice(1);
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/.exec(src);
  if (!m) throw new Error(`${file}: 글머리(--- … ---)가 없소`);
  const head: Record<string, string> = {};
  for (const line of m[1].split(/\r?\n/)) {
    const k = /^(\w+):\s*(.*)$/.exec(line.trim());
    if (k) head[k[1]] = k[2].trim();
  }
  // 빠진 칸은 빌드에서 멈춥니다 — 조용히 빈 제목으로 나가지 않게.
  for (const need of ["no", "title", "desc", "date", "concern", "ask"])
    if (!head[need]) throw new Error(`${file}: 글머리에 ${need} 가 없소`);
  if (!(JOURNAL_CONCERNS as readonly string[]).includes(head.concern))
    throw new Error(`${file}: 모르는 고민 ${head.concern}`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(head.date))
    throw new Error(`${file}: 날짜는 YYYY-MM-DD 로 적으시오`);
  if (head.updated && (!/^\d{4}-\d{2}-\d{2}$/.test(head.updated) || head.updated < head.date))
    throw new Error(`${file}: updated 는 쓴 날(date) 이후의 YYYY-MM-DD 요`);
  const no = Number(head.no);
  if (!Number.isInteger(no) || no < 1) throw new Error(`${file}: no 는 1 이상의 정수요`);
  return {
    slug: file.replace(/\.md$/, ""), no, title: head.title, desc: head.desc,
    date: head.date, ...(head.updated ? { updated: head.updated } : {}), concern: head.concern as JournalConcern, ask: head.ask,
    html: renderMarkdown(m[2]),
  };
}

let cache: JournalPost[] | null = null;

/** 새 글이 앞에 섭니다. */
export function journalPosts(): JournalPost[] {
  if (cache) return cache;
  const files = fs.existsSync(DIR)
    ? fs.readdirSync(DIR).filter((f) => /^[a-z0-9][a-z0-9-]*\.md$/.test(f)) : [];
  const posts = files.map(parse);
  const seen = new Set<number>();
  for (const p of posts) {
    if (seen.has(p.no)) throw new Error(`글 번호 ${p.no} 가 겹치오`);
    seen.add(p.no);
  }
  cache = posts.sort((a, b) => b.date.localeCompare(a.date) || b.no - a.no);
  return cache;
}

/** 마지막으로 손댄 날 — 고친 날이 있으면 그날, 없으면 쓴 날. KST 자정. */
export function journalStamp(p: JournalPost): Date {
  return new Date((p.updated ?? p.date) + "T00:00:00+09:00");
}

export function journalPost(slug: string): JournalPost | undefined {
  return journalPosts().find((p) => p.slug === slug);
}

/**
 * 목록 한 쪽에 서는 글 수. 글이 수천 편이라 한 장에 다 그리면 목록 화면이
 * 메가바이트가 되고 손님은 끝을 못 봅니다. 쪽 주소는 `/journal/p/2` …
 */
export const JOURNAL_PAGE_SIZE = 60;

export function journalPageCount(): number {
  return Math.max(1, Math.ceil(journalPosts().length / JOURNAL_PAGE_SIZE));
}

/** n 쪽 (1부터). 없는 쪽이면 빈 배열이오. */
export function journalPage(n: number): JournalPost[] {
  return journalPosts().slice((n - 1) * JOURNAL_PAGE_SIZE, n * JOURNAL_PAGE_SIZE);
}

/**
 * 「다른 글」 — 같은 고민에서 번호가 가까운 글 셋.
 * 전에는 모든 글이 가장 새 글 셋을 가리켜, 글이 늘자 수천 장이 같은 세 곳만
 * 잇고 나머지는 어디서도 안 이어졌습니다. 번호 이웃으로 고르면 글마다 다른
 * 곳을 가리키고, 모든 글이 누군가에게서 이어집니다.
 */
export function journalRelated(post: JournalPost, n = 3): JournalPost[] {
  const pool = journalPosts().filter((p) => p.slug !== post.slug);
  const near = (list: JournalPost[]) =>
    [...list].sort((a, b) => Math.abs(a.no - post.no) - Math.abs(b.no - post.no) || a.no - b.no);
  const same = near(pool.filter((p) => p.concern === post.concern)).slice(0, n);
  if (same.length >= n) return same;
  const seen = new Set(same.map((p) => p.slug));
  return [...same, ...near(pool.filter((p) => !seen.has(p.slug)))].slice(0, n);
}

export const CONCERN_LABEL: Record<JournalConcern, string> = {
  money: "돈", work: "일", love: "사랑", people: "사람", dir: "방향",
  health: "몸", real_estate: "부동산",
};
