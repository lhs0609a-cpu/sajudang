import { journalPosts } from "@/lib/journal";

/** 대문의 읽을거리 석 줄이 받아 가는 목록. 빌드 때 한 번 굽습니다. */
export const dynamic = "force-static";

export function GET(): Response {
  return Response.json(
    // 대문은 석 줄만 씁니다. 글이 수천 편이라 전부 실으면 대문이 메가바이트를 받아 가오.
    journalPosts().slice(0, 12).map((p) => ({ slug: p.slug, title: p.title, desc: p.desc })));
}
