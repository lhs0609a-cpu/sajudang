import { journalPosts } from "@/lib/journal";

/** 대문의 읽을거리 석 줄이 받아 가는 목록. 빌드 때 한 번 굽습니다. */
export const dynamic = "force-static";

export function GET(): Response {
  return Response.json(
    journalPosts().map((p) => ({ slug: p.slug, title: p.title, desc: p.desc })));
}
