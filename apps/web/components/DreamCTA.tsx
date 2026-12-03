"use client";

import Link from "next/link";

/**
 * 꿈 글 끝의 단추 — 사주로 넘어가는 한 곳입니다 (docs/15 §4 · §7).
 *
 * ★ 값을 말하지 않습니다. 가는 곳은 무료 구간입니다.
 * ★ 문단마다 권하지 않습니다. 글이 광고판이 되면 읽는 사람이 떠납니다.
 * ★ 계측을 달지 않습니다 — 꿈 글은 사주 퍼널 밖의 자리라 분리해 둡니다.
 */
export default function DreamCTA({ concern, ask }: { concern: string; ask: string }) {
  return (
    <aside className="journal-cta" aria-label="내 사주로 보기">
      <p>{ask}</p>
      <Link className="btn" href={"/?concern=" + concern}>
        내 명식으로 무료 풀이 보기
      </Link>
      <small>꿈과 따로, 생년월일만 넣으면 돼요. 무료 풀이까지는 값을 묻지 않아요.</small>
    </aside>
  );
}
