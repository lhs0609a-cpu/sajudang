"use client";

/**
 * @screen c7 c8
 * C · 읽다 — c7 분석지 · c8 공유
 *
 * 다 읽고 나서 한 장으로 받아보는 것. 그리고 그걸 내보내는 자리.
 *
 * ★ 단서(caveats)를 접어두지 않습니다. 숨기면 "맞히는 집" 이 됩니다.
 * ★ 공유 링크에 생년월일시·고을은 담기지 않습니다. 무엇이 담기는지
 *   보내는 사람에게 먼저 보여줍니다.
 */
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { strengthLabel, flowLabel } from "@/lib/reading-labels";
import Shell from "@/components/Shell";
import ActOut from "@/components/ActOut";
import Scene from "@/components/scene/Scene";
import { Narration, Say } from "@/components/Narration";
import SinsalFigure from "@/components/scene/SinsalFigure";
import { api, ApiError } from "@/lib/api";
import { useSession } from "@/lib/store";
import { topicAnswers } from '@/lib/topic-answers';
import type { Summary } from "@shared/chart";
import ServerText from "@/components/ServerText";
import { CutArtwork, ElementArtwork } from "@/components/ReadingArtwork";
import {SavedReadingNotes} from '@/components/ReadingNotebook';

const EL_WORD: Record<string, string> = {
  목: "나무", 화: "불", 토: "흙", 금: "쇠", 수: "물",
};

export default function SummaryPage() {

  const router = useRouter();
  const s = useSession();
  const [sm, setSm] = useState<Summary | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);
  const [share, setShare] = useState<{
    path: string; includes: string[]; excludes: string[]; expires_days: number;
  } | null>(null);
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!s.chartId) return;
    let alive = true;
    api
      .summary({
        chart_id: s.chartId, concern: s.concern, axis4: s.axis4,
        lens_id: s.cur, name: s.name,
        topic: s.topicPick?.concern===s.concern && s.topicPick?.lensId===s.cur ? topicAnswers(s.topicPick) : null,
      })
      .then((d) => { if (alive) setSm(d); })
      .catch((e) => {
        if (alive) setErr(e instanceof ApiError ? e.message : "풀이 요약을 펴지 못했어요.");
      });
    return () => { alive = false; };
  }, [s.chartId, s.concern, s.axis4, s.cur, s.name, s.topicPick, retry]);

  if (!s.chartId) {
    return (
      <Shell screen="c7" title="풀이 요약">
        <Narration lines={["먼저 사주를 계산해야 해요."]} />
        <button className="btn mt" onClick={() => router.push("/")}>내 사주부터 보겠습니다</button>
      </Shell>
    );
  }
  if (err) return <Shell screen="c7" title="풀이 요약"><Say who="도령" lens="pungun">{err}</Say><button className="btn" onClick={() => {setErr(null);setRetry(n => n + 1);}}>풀이 요약 다시 불러오기</button></Shell>;
  if (!sm) return <Shell screen="c7" title="풀이 요약"><Narration lines={["풀이 요약을 불러오고 있어요."]} /></Shell>;

  const shareUrl = share
    ? (typeof window !== "undefined" ? window.location.origin : "") + share.path
    : "";

  return (
    <Shell screen="c7" title="풀이 요약" legal>
      <header className="editorial-heading"><p className="conversion-kicker">이번 풀이 요약</p><h1>또 같은 고민 앞에 섰을 때, 이 문장부터</h1><p>읽을 때 마음에 걸렸던 대목을 한곳에 모았습니다. 선택이 어려워질 때 다시 펼쳐보세요. 공유할 내용은 아래에서 확인할 수 있어요.</p></header>
      <SavedReadingNotes />
      {/* 표지 — 카드로 잘라 나가는 부분 */}
      <div className="card sumhead">
        <p className="sm">사주당</p>
        <p className="gz">{sm.day_gan} · {sm.ilgan_name}</p>
        <div className="summary-element-art"><ElementArtwork element={sm.yongsin} /><span>풀이에서 살펴본 글자 종류 · {EL_WORD[sm.yongsin] ?? sm.yongsin}</span></div>
        <p className="hl">{sm.headline}</p>
        <div className="three">
          {/* ★ 서버 글은 **그려야** 하오. 셋째 줄에 형광펜이 붙어 오는데
              (engine/summary) 글자로 꽂으면 손님 눈에 꺾쇠가 보입니다 —
              근거 줄에서 한 번 겪은 자리요 (2026-09-16). */}
          {sm.three_lines.map((l, i) => (
            <p key={i}><span className="n">{i + 1}</span><ServerText html={l} /></p>
          ))}
        </div>
        <p className="sm">
          {strengthLabel(sm.strength)} · {flowLabel(sm.flow)}<br />
          계산값이 가장 작은 글자 종류: {EL_WORD[sm.weak_el]} · 함께 살펴본 글자 종류: {EL_WORD[sm.yongsin]}
        </p>
      </div>

      {/* 본문 */}
      {sm.sections.map((sec) => (
        <div className="blk in" key={sec.id}>
          <CutArtwork id={sec.id} title={sec.title} />
          <div dangerouslySetInnerHTML={{ __html: sec.html }} />
          <details><summary>이 내용의 근거 보기</summary><ServerText className="src" html={sec.source} /></details>
        </div>
      ))}

      {/* 이름 붙은 자리 — 표가 아니라 곁에 선 사람으로 */}
      {sm.sinsal.length > 0 && (
        <details className="blk in">
          <summary>함께 나온 글자 조합 더 보기</summary>
          <p className="sm">
            옛사람들이 이 자리들을 어떤 모습으로 그렸는지 옮긴 거예요.
            무엇이 일어난다는 뜻이 아니에요.
          </p>
          {sm.sinsal.map((x) => (
            <SinsalFigure key={x.key + x.at.join()} sinsalKey={x.key} at={x.at} />
          ))}
        </details>
      )}

      {/* ★ 단서 — 접지 않는다 */}
      <div className="caveat">
        <div className="lab">이 풀이로 알 수 없는 것</div>
        {sm.caveats.map((c) => <p className="sm" key={c}>· {c}</p>)}
      </div>

      {/* c8 · 공유 */}
      <div className="blk in">
        <div className="lab">내보내기</div>
        {!share ? (
          <>
            <p className="sm">
              링크를 만들면 <b>출생 글자와 해석</b>이 담겨요.
              <b> 생년월일시와 출생 지역은 담기지 않아요.</b> 링크를 아는 사람은 내용을 볼 수 있으니 공유할 내용을 확인해 주세요. 링크는 90일 뒤 만료돼요.
            </p>
            <button className="btn mt" disabled={busy} onClick={async () => {
              setBusy(true);
              try {
                const r = await api.share({
                  chart_id: s.chartId!, concern: s.concern, axis4: s.axis4,
                  lens_id: s.cur, name: s.name, from_name: s.name,
                    reveal: "full",
                    topic: s.topicPick?.concern===s.concern && s.topicPick?.lensId===s.cur ? topicAnswers(s.topicPick) : null,
                });
                setShare(r);
              } catch (e) {
                setErr(e instanceof ApiError ? e.message : "링크를 만들지 못했어요.");
              } finally {
                setBusy(false);
              }
            }}>
              공유 링크 만들기
            </button>
          </>
        ) : (
          <>
            <div className="dz">
              <div className="k">링크</div>
              <p className="mono" style={{ wordBreak: "break-all" }}>{shareUrl}</p>
            </div>
            <button className="btn mt" onClick={() => {
              void navigator.clipboard?.writeText(shareUrl);
              setCopied(true);
            }}>
              {copied ? "복사했어요" : "링크 복사하기"}
            </button>
            <p className="sm mt">담기는 것 · {share.includes.join(" · ")}</p>
            <p className="sm">담기지 않는 것 · {share.excludes.join(" · ")}</p>
            <p className="sm">{share.expires_days}일이 지나면 링크가 스스로 닫혀요.</p>
          </>
        )}
      </div>

      {/*
        ★ 명확 69 · 비유 52 로 값을 치른 사람이 **들고 나가는** 한 장이
          가장 낮았습니다. 컷마다 근거는 달려 있는데(위 `sec.source`)
          그건 서버 글이라, 화면 제 말에는 이 한 장이 무엇을 접어 둔
          것인지가 없었습니다. 그림이 그려지는 줄도 하나뿐이었습니다.
      */}
      <span className="src">
        계산 범위: <b>{s.hourKnown ? "4기둥 8글자" : "시간을 뺀 3기둥 6글자"}</b>. 공유 카드에는 생년월일시와 출생 도시를 넣지 않아요.
      </span>
      <p className="sm">
        <mark>출생 글자는 그대로 두고 <b>읽은 자리</b>만 옮겨 적은 거예요</mark> —
        먼 길 떠나기 전에 지도에서 갈 데만 베껴 그리는 셈이에요.
        접어서 주머니에 넣고 다니다가, 마음이 걸릴 때 한 번 펴 보세요.
      </p>
      <ActOut kind="끊긴 동작" next="이어지는 자리">
        한 장에 담기는 것은 <b>출생 글자와 읽은 자리</b>뿐이에요.
        생년월일시도, 출생 지역도 안 담겨요.<br />
        <b>담기지 않은 것이 아직 이 집에 있어요.</b>
      </ActOut>
        <button className="btn gh mt" onClick={() => router.push("/relay")}>
        다른 상담자의 설명 보기
      </button>
      <button className="btn gh" onClick={() => router.push("/lobby")}>상담자 목록으로</button>
    </Shell>
  );
}
