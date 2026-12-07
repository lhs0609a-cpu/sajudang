/** @screen j1 */
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import JournalList from "@/components/JournalList";
import { journalPage, journalPageCount, journalPosts } from "@/lib/journal";

/**
 * 읽을거리 목록 둘째 쪽부터. 첫 쪽은 `/journal` 한 곳이오 — `/journal/p/1` 은 안 굽습니다
 * (같은 목록이 두 주소에 서면 검색엔진이 하나를 버립니다).
 */
export const dynamicParams = false;

export function generateStaticParams() {
  return Array.from({ length: Math.max(0, journalPageCount() - 1) }, (_, i) => ({ n: String(i + 2) }));
}

export function generateMetadata({ params }: { params: { n: string } }): Metadata {
  return { title: `읽을거리 ${params.n}쪽`, alternates: { canonical: `/journal/p/${params.n}` } };
}

export default function JournalPageN({ params }: { params: { n: string } }) {
  const n = Number(params.n);
  if (!Number.isInteger(n) || n < 2 || n > journalPageCount()) notFound();
  return <JournalList posts={journalPage(n)} page={n} pages={journalPageCount()} total={journalPosts().length} />;
}
