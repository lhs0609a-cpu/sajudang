import fs from "node:fs";
import path from "node:path";
import { renderMarkdown, JOURNAL_CONCERNS, type JournalConcern } from "@/lib/journal";

/**
 * 꿈 읽을거리 — 사주와 나뉘어 있습니다 (docs/01 · docs/44: 꿈해몽은 사주 무관).
 *
 * ★ 글은 content/dream/*.md. 사주 엔진·읽을거리 목록·대문에 섞지 않습니다.
 * ★ 사주로 들어오는 길은 글 끝 단추 한 곳뿐입니다 (components/DreamCTA).
 * ★ 글도 가드를 지납니다 — tests/test_dream.py.
 */
export interface DreamPost {
  slug: string;
  title: string;
  desc: string;
  date: string;
  concern: JournalConcern;
  ask: string;
  html: string;
}

const DIR = path.join(process.cwd(), "content", "dream");

function parse(file: string): DreamPost {
  let src = fs.readFileSync(path.join(DIR, file), "utf8");
  if (src.charCodeAt(0) === 0xfeff) src = src.slice(1);
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/.exec(src);
  if (!m) throw new Error(file + ": 글머리(--- ... ---)가 없소");
  const head: Record<string, string> = {};
  for (const line of m[1].split(/\r?\n/)) {
    const k = /^(\w+):\s*(.*)$/.exec(line.trim());
    if (k) head[k[1]] = k[2].trim();
  }
  for (const need of ["title", "desc", "date", "concern", "ask"])
    if (!head[need]) throw new Error(file + ": 글머리에 " + need + " 가 없소");
  if (!(JOURNAL_CONCERNS as readonly string[]).includes(head.concern))
    throw new Error(file + ": 모르는 고민 " + head.concern);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(head.date))
    throw new Error(file + ": 날짜는 YYYY-MM-DD 로 적으시오");
  return {
    slug: file.replace(/\.md$/, ""), title: head.title, desc: head.desc, date: head.date,
    concern: head.concern as JournalConcern, ask: head.ask, html: renderMarkdown(m[2]),
  };
}

let cache: DreamPost[] | null = null;

export function dreamPosts(): DreamPost[] {
  if (cache) return cache;
  const files = fs.existsSync(DIR)
    ? fs.readdirSync(DIR).filter((f) => /^[a-z0-9][a-z0-9-]*\.md$/.test(f)) : [];
  cache = files.map(parse).sort((a, b) => b.date.localeCompare(a.date));
  return cache;
}

export function dreamPost(slug: string): DreamPost | undefined {
  return dreamPosts().find((p) => p.slug === slug);
}
