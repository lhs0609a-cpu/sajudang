import Link from "next/link";
import Shell from "@/components/Shell";
import { dreamPosts } from "@/lib/dream";

/** 꿈 글 목록. 서버에서 굽습니다. */
export default function DreamIndex() {
  const posts = dreamPosts();
  return (
    <Shell screen="d1" title="꿈 읽을거리">
      <div className="journal">
        <header className="editorial-heading">
          <h1>꿈 읽을거리</h1>
          <p>꿈을 기억하고 되짚는 방법을 적어 둔 글이에요. 꿈의 뜻을 정해 주지는 않아요.</p>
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
      </div>
    </Shell>
  );
}
