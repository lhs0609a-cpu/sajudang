import type { Metadata } from "next";
import { OG_BASE, PUBLIC_PAGES, twitterCard } from "@/lib/site";
import "../../styles/journal.css";

const page = PUBLIC_PAGES.find((p) => p.path === "/dream")!;

export const metadata: Metadata = {
  title: { absolute: page.title + " · 사주당", template: "%s · 사주당" },
  description: page.desc,
  alternates: { canonical: page.path },
  openGraph: { ...OG_BASE, type: "website", title: page.title + " · 사주당",
               description: page.desc, url: page.path },
  twitter: twitterCard(page.title + " · 사주당", page.desc),
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
