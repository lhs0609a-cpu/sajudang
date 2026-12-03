"use client";

import Link from "next/link";
import { useEffect } from "react";
import { track } from "@/lib/track";

/**
 * 글 끝 단추 — 읽던 고민을 들고 진입으로 갑니다.
 *
 * ★ 한 글에 **한 곳**입니다. 문단마다 권하면 글이 광고판이 됩니다
 *   (`INLINE_READING_SLOTS` 와 같은 까닭).
 *
 * ★ 값을 말하지 않습니다. 여기서 가는 곳은 무료 구간이오 (docs/15 §4 ④).
 *
 * ★ 계측에는 **글 번호만** 실립니다. 제목·주소·고민은 안 실소.
 */
export default function JournalCTA({ no, concern, ask }: {
  no: number; concern: string; ask: string;
}) {
  useEffect(() => { track("journal_read", "j2", { n: no }); }, [no]);
  return (
    <aside className="journal-cta" aria-label="내 사주로 보기">
      <p>{ask}</p>
      <Link className="btn" href={"/?concern=" + concern}
        onClick={() => track("journal_cta", "j2", { n: no })}>
        내 사주로 무료 풀이 보기
      </Link>
      <small>생년월일만 넣으면 돼요. 무료 풀이까지는 값을 묻지 않아요.</small>
    </aside>
  );
}
