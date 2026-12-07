import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import Shell from "@/components/Shell";
import DreamCTA from "@/components/DreamCTA";
import { CONCERN_LABEL } from "@/lib/journal";
import { dreamPost, dreamPosts, dreamRelated } from "@/lib/dream";
import { OG_BASE, SITE, SITE_BRAND, twitterCard } from "@/lib/site";

/** 없는 주소는 404. 글 폴더에 있는 것만 굽습니다. */
export const dynamicParams = false;

export function generateStaticParams() {
  return dreamPosts().map((p) => ({ slug: p.slug }));
}

export function generateMetadata({ params }: { params: { slug: string } }): Metadata {
  const post = dreamPost(params.slug);
  if (!post) return {};
  const url = "/dream/" + post.slug;
  return {
    title: post.title,
    description: post.desc,
    alternates: { canonical: url },
    openGraph: { ...OG_BASE, type: "article", title: post.title, description: post.desc,
                 url, publishedTime: post.date + "T00:00:00+09:00" },
    twitter: twitterCard(post.title, post.desc),
  };
}

export default function DreamPostPage({ params }: { params: { slug: string } }) {
  const post = dreamPost(params.slug);
  if (!post) notFound();
  const here = SITE + "/dream/" + post.slug;
  const others = dreamRelated(post);
  const org = { "@type": "Organization", "@id": SITE + "/#org", name: SITE_BRAND, url: SITE + "/" };
  const ld = {
    "@context": "https://schema.org",
    "@graph": [
      { "@type": "Article", "@id": here + "#article", headline: post.title,
        description: post.desc, inLanguage: "ko",
        datePublished: post.date + "T00:00:00+09:00",
        articleSection: CONCERN_LABEL[post.concern],
        mainEntityOfPage: here, author: org, publisher: org },
      { "@type": "BreadcrumbList", itemListElement: [
        { "@type": "ListItem", position: 1, name: SITE_BRAND, item: SITE + "/" },
        { "@type": "ListItem", position: 2, name: "꿈 읽을거리", item: SITE + "/dream" },
        { "@type": "ListItem", position: 3, name: post.title, item: here },
      ] },
    ],
  };
  return (
    <Shell screen="d2" title="꿈 읽을거리">
      <article className="journal journal-post">
        <script type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(ld).replace(/</g, String.fromCharCode(92) + "u003c") }} />
        <header className="editorial-heading">
          <h1>{post.title}</h1>
          <p>{post.desc}</p>
          <time dateTime={post.date}>{post.date}</time>
        </header>
        <div className="journal-body" dangerouslySetInnerHTML={{ __html: post.html }} />
        <DreamCTA concern={post.concern} ask={post.ask} />
        {others.length > 0 && (
          <nav className="journal-more-list" aria-label="다른 꿈 글">
            <h2>다른 꿈 글</h2>
            <ul className="journal-list">
              {others.map((p) => (
                <li key={p.slug}>
                  <Link href={"/dream/" + p.slug}><b>{p.title}</b><span>{p.desc}</span></Link>
                </li>
              ))}
            </ul>
          </nav>
        )}
        <p className="journal-back"><Link href="/dream">꿈 글 목록</Link></p>
      </article>
    </Shell>
  );
}
