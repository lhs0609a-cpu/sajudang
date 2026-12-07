import Link from "next/link";
import Shell from "@/components/Shell";
import type { DreamPost } from "@/lib/dream";

/** 꿈 글 목록 한 쪽 — `/dream` 과 `/dream/p/[n]` 이 같이 씁니다. 서버에서 굽습니다. */
export default function DreamList({ posts, page, pages, total }: {
  posts: DreamPost[]; page: number; pages: number; total: number;
}) {
  const href = (n: number) => (n <= 1 ? "/dream" : `/dream/p/${n}`);
  const nums = Array.from(new Set([1, page - 2, page - 1, page, page + 1, page + 2, pages]))
    .filter((n) => n >= 1 && n <= pages).sort((a, b) => a - b);
  return (
    <Shell screen="d1" title="꿈 읽을거리">
      <div className="journal">
        <header className="editorial-heading">
          <h1>꿈 읽을거리{page > 1 ? ` · ${page}쪽` : ""}</h1>
          <p>꿈을 기억하고 되짚는 방법을 적어 둔 글 {total.toLocaleString("ko-KR")}편이에요. 꿈의 뜻을 정해 주지는 않아요.</p>
        </header>
        <ul className="journal-list">
          {posts.map((p) => (
            <li key={p.slug}>
              <Link href={"/dream/" + p.slug}>
                <b>{p.title}</b>
                <span>{p.desc}</span>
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
      </div>
    </Shell>
  );
}
