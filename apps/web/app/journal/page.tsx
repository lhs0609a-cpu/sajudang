/** @screen j1 */
import Link from "next/link";
import Shell from "@/components/Shell";
import { CONCERN_LABEL, journalPosts } from "@/lib/journal";
import { SITE } from "@/lib/site";

/**
 * 읽을거리 목록 — 검색으로 들어온 사람이 다른 글로 건너가는 자리.
 * 서버에서 굽습니다. 크롤러가 제목과 한 줄을 그대로 읽습니다.
 */
export default function JournalIndex() {
  const posts = journalPosts();
  // 기계가 읽는 목록 — 글이 몇 편이고 어느 주소인지 (docs/15 §8)
  const ld = {
    "@context": "https://schema.org", "@type": "ItemList",
    itemListElement: posts.map((p, i) => ({
      "@type": "ListItem", position: i + 1, name: p.title, url: `${SITE}/journal/${p.slug}`,
    })),
  };
  return (
    <Shell screen="j1" title="읽을거리">
      <div className="journal">
        {posts.length > 0 && (
          <script type="application/ld+json"
            dangerouslySetInnerHTML={{ __html: JSON.stringify(ld).replace(/</g, "\\u003c") }} />
        )}
        <header className="editorial-heading">
          <h1>읽을거리</h1>
          <p>사주에서 무엇을 세고 어떻게 읽는지 적어 둔 글이에요. 읽다가 궁금해지면 내 사주로 바로 볼 수 있어요.</p>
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
        <p className="journal-back"><Link href="/">내 사주 보러 가기</Link></p>
      </div>
    </Shell>
  );
}
