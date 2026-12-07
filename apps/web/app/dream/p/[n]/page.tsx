import type { Metadata } from "next";
import { notFound } from "next/navigation";
import DreamList from "@/components/DreamList";
import { dreamPage, dreamPageCount, dreamPosts } from "@/lib/dream";

/** 꿈 글 목록 둘째 쪽부터. 첫 쪽은 `/dream` 한 곳이오 (`/dream/p/1` 은 안 굽습니다). */
export const dynamicParams = false;

export function generateStaticParams() {
  return Array.from({ length: Math.max(0, dreamPageCount() - 1) }, (_, i) => ({ n: String(i + 2) }));
}

export function generateMetadata({ params }: { params: { n: string } }): Metadata {
  return { title: `꿈 읽을거리 ${params.n}쪽`, alternates: { canonical: `/dream/p/${params.n}` } };
}

export default function DreamPageN({ params }: { params: { n: string } }) {
  const n = Number(params.n);
  if (!Number.isInteger(n) || n < 2 || n > dreamPageCount()) notFound();
  return <DreamList posts={dreamPage(n)} page={n} pages={dreamPageCount()} total={dreamPosts().length} />;
}
