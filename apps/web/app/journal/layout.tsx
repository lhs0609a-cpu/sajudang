import type { Metadata } from "next";
import { OG_BASE, PUBLIC_PAGES, twitterCard } from "@/lib/site";
import "../../styles/journal.css";

/** 읽을거리 목록의 제목과 한 줄. 글마다의 제목은 `[slug]/page.tsx` 가 답니다. */
const page = PUBLIC_PAGES.find((p) => p.path === "/journal")!;

export const metadata: Metadata = {
  // 글 한 편의 제목에도 집 이름이 붙게 틀을 다시 답니다 — 이 칸을 글자
  // 하나로 적으면 뿌리의 틀(`%s · 사주당`)이 아랫자리로 안 내려갑니다.
  title: { absolute: `${page.title} · 사주당`, template: "%s · 사주당" },
  description: page.desc,
  alternates: { canonical: page.path },
  openGraph: {
    ...OG_BASE,
    type: "website",
    title: `${page.title} · 사주당`,
    description: page.desc,
    url: page.path,
  },
  twitter: twitterCard(`${page.title} · 사주당`, page.desc),
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
