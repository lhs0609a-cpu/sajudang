import Link from "next/link";
import Shell from "@/components/Shell";
import { CONCERN_LABEL, type JournalPost } from "@/lib/journal";
import { SITE } from "@/lib/site";

/**
 * 읽을거리 목록 한 쪽 — `/journal` 과 `/journal/p/[n]` 이 같이 씁니다.
 * 서버에서 굽습니다. 크롤러가 제목·한 줄·다음 쪽 링크를 그대로 읽습니다.
 */
export default function JournalList({ posts, page, pages, total }: {
  posts: JournalPost[]; page: number; pages: number; total: number;
}) {
  const href = (n: number) => (n <= 1 ? "/journal" : `/journal/p/${n}`);
  const ld = {
    "@context": "https://schema.org", "@type": "ItemList",
    itemListElement: posts.map((p, i) => ({
      "@type": "ListItem", position: i + 1, name: p.title, url: `${SITE}/journal/${p.slug}`,
    })),
  };
  // 쪽 번호 — 처음 · 앞뒤 둘 · 끝
  const nums = Array.from(new Set([1, page - 2, page - 1, page, page + 1, page + 2, pages]))
    .filter((n) => n >= 1 && n <= pages).sort((a, b) => a - b);
  return (
    <Shell screen="j1" title="읽을거리">
      <div className="journal">
        {posts.length > 0 && (
          <script type="application/ld+json"
            dangerouslySetInnerHTML={{ __html: JSON.stringify(ld).replace(/</g, "\u003c") }} />
        )}
        <header className="editorial-heading">
          <h1>읽을거리{page > 1 ? ` · ${page}쪽` : ""}</h1>
          <p>사주에서 무엇을 세고 어떻게 읽는지 적어 둔 글 {total.toLocaleString("ko-KR")}편이에요. 읽다가 궁금해지면 내 사주로 바로 볼 수 있어요.</p>
        </header>
        {posts.length === 0 && <p>아직 올라온 글이 없어요.</p>}
        <ul className="journal-list">
          {posts.map((p) => (
            <li key={p.slug}>
              <Link href={`/journal/${p.slug}`}>
                <span className="journal-tag">{CONCERN_LABEL[p.concern]}</span>
                <b>{p.title}</b>
                <span>{p.desc}</span>
                <time dateTime={p.date}>{p.date}</time>
              </Link>
            </li>
          ))}
        </ul>
        {pages > 1 && (
          <nav className="journal-pager" aria-label="쪽">
            {page > 1 && <Link href={href(page - 1)} rel="prev">앞 쪽</Link>}
            {nums.map((n, i) => (
              <span key={n}>
                {i > 0 && n - nums[i - 1] > 1 && <span aria-hidden>…</span>}
                {n === page ? <b aria-current="page">{n}</b> : <Link href={href(n)}>{n}</Link>}
              </span>
            ))}
            {page < pages && <Link href={href(page + 1)} rel="next">다음 쪽</Link>}
          </nav>
        )}
        <p className="journal-back"><Link href="/">내 사주 보러 가기</Link></p>
      </div>
    </Shell>
  );
}
