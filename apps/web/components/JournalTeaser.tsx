"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

interface Row { slug: string; title: string; desc: string; }

/**
 * 대문 아래 읽을거리 석 줄.
 *
 * ★ 대문은 `"use client"` 라 글 폴더를 못 읽습니다. 빌드 때 구워 둔
 *   `/journal/feed.json` 을 받아 옵니다. 못 받으면 **아무것도 안 그립니다**
 *   — 입력 칸이 이 화면의 본체요.
 */
export default function JournalTeaser() {
  const [rows, setRows] = useState<Row[]>([]);
  useEffect(() => {
    let alive = true;
    fetch("/journal/feed.json").then((r) => (r.ok ? r.json() : []))
      .then((d) => { if (alive && Array.isArray(d)) setRows(d.slice(0, 3)); })
      .catch(() => {});
    return () => { alive = false; };
  }, []);
  if (!rows.length) return null;
  return (
    <section className="journal-teaser" aria-label="읽을거리" data-voice-fixed>
      <h2>읽을거리</h2>
      <ul>
        {rows.map((r) => (
          <li key={r.slug}>
            <Link href={"/journal/" + r.slug}><b>{r.title}</b><span>{r.desc}</span></Link>
          </li>
        ))}
      </ul>
      <Link className="journal-more" href="/journal">글 전부 보기</Link>
    </section>
  );
}
