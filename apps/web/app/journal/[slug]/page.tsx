/** @screen j2 */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import Shell from "@/components/Shell";
import JournalCTA from "@/components/JournalCTA";
import { CONCERN_LABEL, journalPost, journalPosts } from "@/lib/journal";
import { OG_BASE, OG_IMAGE, SITE, SITE_BRAND, twitterCard } from "@/lib/site";

/** KST 자정 — 날짜만 적으면 UTC 로 읽혀 한국에서는 아홉 시간 어긋납니다. */
const kst = (d: string) => d + "T00:00:00+09:00";

/**
 * 글 한 편 — 빌드할 때 굽습니다.
 *
 * ★ 없는 주소는 404 요 (`dynamicParams = false`). 글 폴더에 있는 것만 섭니다.
 * ★ 글 끝 단추는 하나요 (`JournalCTA`).
 */
export const dynamicParams = false;

export function generateStaticParams() {
  return journalPosts().map((p) => ({ slug: p.slug }));
}

export function generateMetadata({ params }: { params: { slug: string } }): Metadata {
  const post = journalPost(params.slug);
  if (!post) return {};
  const url = `/journal/${post.slug}`;
  return {
    title: post.title,
    description: post.desc,
    alternates: { canonical: url },
    openGraph: {
      ...OG_BASE,
      type: "article", title: post.title, description: post.desc, url,
      publishedTime: kst(post.date),
      modifiedTime: kst(post.updated ?? post.date),
      section: CONCERN_LABEL[post.concern],
    },
    twitter: twitterCard(post.title, post.desc),
  };
}

export default function JournalPostPage({ params }: { params: { slug: string } }) {
  const post = journalPost(params.slug);
  if (!post) notFound();
  const others = journalPosts().filter((p) => p.slug !== post.slug).slice(0, 3);
  const here = `${SITE}/journal/${post.slug}`;
  /*
   * 기계가 읽는 글머리 (docs/15 §8).
   * ★ 글쓴이는 **집**입니다. 없는 사람 이름을 지어 적지 않습니다.
   * ★ 길잡이(BreadcrumbList)가 있으면 검색 결과의 주소 줄이
   *   「사주당 › 읽을거리」 로 섭니다.
   */
  const org = { "@type": "Organization", "@id": `${SITE}/#org`, name: SITE_BRAND, url: `${SITE}/` };
  const ld = {
    "@context": "https://schema.org",
    "@graph": [
      { "@type": "Article", "@id": `${here}#article`,
        headline: post.title, description: post.desc, inLanguage: "ko",
        datePublished: kst(post.date), dateModified: kst(post.updated ?? post.date),
        articleSection: CONCERN_LABEL[post.concern],
        image: [`${SITE}${OG_IMAGE.url}`],
        mainEntityOfPage: here, author: org, publisher: org,
        isPartOf: { "@id": `${SITE}/#website` } },
      { "@type": "BreadcrumbList", itemListElement: [
        { "@type": "ListItem", position: 1, name: SITE_BRAND, item: `${SITE}/` },
        { "@type": "ListItem", position: 2, name: "읽을거리", item: `${SITE}/journal` },
        { "@type": "ListItem", position: 3, name: post.title, item: here },
      ] },
    ],
  };
  return (
    <Shell screen="j2" title="읽을거리">
      <article className="journal journal-post">
        <script type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(ld).replace(/</g, "\\u003c") }} />
        <header className="editorial-heading">
          <p className="journal-tag">{CONCERN_LABEL[post.concern]}</p>
          <h1>{post.title}</h1>
          <p>{post.desc}</p>
          <time dateTime={post.date}>{post.date}</time>
          {post.updated && <time dateTime={post.updated}>고친 날 {post.updated}</time>}
        </header>
        <div className="journal-body" dangerouslySetInnerHTML={{ __html: post.html }} />
        <JournalCTA no={post.no} concern={post.concern} ask={post.ask} />
        <p className="journal-note">
          이 글은 전통 명리 해석을 설명하는 자기이해·오락 목적의 글이에요.
          의학·법률·재무 판단의 근거가 아니고, 특정 결과를 보장하지 않아요.
        </p>
        {others.length > 0 && (
          <nav className="journal-more-list" aria-label="다른 글">
            <h2>다른 글</h2>
            <ul className="journal-list">
              {others.map((p) => (
                <li key={p.slug}>
                  <Link href={`/journal/${p.slug}`}><b>{p.title}</b><span>{p.desc}</span></Link>
                </li>
              ))}
            </ul>
          </nav>
        )}
        <p className="journal-back"><Link href="/journal">글 목록</Link></p>
      </article>
    </Shell>
  );
}
