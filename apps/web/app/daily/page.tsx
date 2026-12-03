"use client";

/**
 * @screen g1 g2 g3
 * G · 다시 오다 — g1 오늘의 운세 · g2 회고 · g3 차 한 잔
 *
 * ★ 하루 3회 넘게 오면 만류합니다. 브레이크는 매출보다 앞섭니다.
 *   (CLAUDE.md 절대 규칙 4)
 */
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Shell from "@/components/Shell";
import RestHere from "@/components/RestHere";
import Scene from "@/components/scene/Scene";
import ActOut from "@/components/ActOut";
import { Narration, Say } from "@/components/Narration";
import { api } from "@/lib/api";
import { useSession } from "@/lib/store";
import type { DailyResponse } from "@shared/chart";
import ServerText from "@/components/ServerText";

const VISIT_WARN_AT = 3;

export default function DailyPage() {

  const router = useRouter();
  const s = useSession();
  const [data, setData] = useState<DailyResponse | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);

  /*
   * ★ 방문 세기를 걷었습니다 (2026-09-16).
   *
   *   여기서 세면 **스토어가 되살아나기 전**에 셉니다. `useEffect([])`
   *   가 잡는 `s.visitDate` 는 아직 `null` 이라, 매번 「오늘 처음」 이
   *   되어 `visits` 가 1 로 돌아갔습니다. 그래서 바로 아래 「하루 3회
   *   만류」 는 **여태 한 번도 뜬 적이 없습니다.** 브레이크를 달아
   *   두고 안 걸리게 해 둔 셈이오.
   *
   *   이제 처마(`Shell`)가 되살아난 뒤에 한 벌로 셉니다.
   */

  useEffect(() => {
    if (!s.chartId) return;
    let alive = true;
    api.daily(s.chartId, s.concern)
      .then((d) => alive && setData(d))
      .catch(() => alive && setErr("오늘의 풀이를 불러오지 못했어요."));
    return () => { alive = false; };
  }, [s.chartId, s.concern, retry]);

  if (!s.chartId) {
    return (
      <Shell screen="g1" title="오늘의 사주 해석">
        <Narration lines={["먼저 사주를 계산해야 해요."]} />
        <button className="btn mt" onClick={() => router.push("/")}>내 사주부터 보겠습니다</button>
      </Shell>
    );
  }

  return (
    <Shell screen="g1" title="오늘의 사주 해석">
      <header className="editorial-heading"><h1>오늘의 사주</h1><p>오늘의 글자와 내 사주를 함께 읽어요.</p></header>
      <Scene id="banner" />
      <p className="sm">오늘 일정과 비교하며 읽어 보세요. 실제 상황과 다른 예시는 건너뛰어도 돼요.</p>
      {err && <><Say who="도령" lens="pungun">{err}</Say><button className="btn" onClick={() => {setErr(null);setRetry(n => n + 1);}}>오늘의 풀이 다시 불러오기</button></>}

      {/* 하루 3회 접속 시 만류 — 늘리지 마세요 */}
      {s.visits >= VISIT_WARN_AT && (
        <div className="warn">
          <p>오늘 {s.visits}번째 방문이에요.</p>
          <p className="sm">
            오늘 날짜로 계산한 결과는 다시 열어도 같아요. 잠시 쉬었다가 필요할 때 다시 읽어 주세요.
          </p>
        </div>
      )}
      {/* 만류 곁에 **도움 받을 곳**을 둡니다. 여기까지 온 사람은
          이미 여러 번 온 사람이오 (2026-09-16). */}
      <RestHere visits={s.visits} hour={new Date().getHours()}
                concern={s.concern} returning={s.visits > 1} />

      {data && (
        <>
          <Say who="도령" lens="pungun">
            {/* ★ 오늘의 줄에도 엔진이 굵은 글씨를 답니다 —
                「돈이 <b>나가는 쪽</b>으로 도는 날이오」. 글자로 꽂으면
                꺾쇠가 그대로 보입니다 (2026-09-15). */}
            {(data.reader_lines?.length ? data.reader_lines : data.lines).map((l, i) => (
              <ServerText as="p" key={i} html={l} />
            ))}
          </Say>
          <details className="reading-basis"><summary>이 풀이의 계산 근거 보기</summary>
          <div className="dz">
            <div className="k">{data.date}</div>
            <p style={{ fontFamily: "var(--serif)", fontSize: 26, color: "var(--c)" }}>
              {data.gz}
            </p>
            <p className="sm">{data.relation} 날</p>
          </div>
          <ServerText className="src" html={`근거 · ${data.source}`} />
          <div className="bar" style={{ margin: "12px 0" }}>
            <i style={{ ["--w" as string]: `${data.score}%` }} />
          </div>
          <p className="sm">글자 조합 계산값 {data.score} / 100</p>

          {/*
            ★ 전에는 "적중률이 아니라 배치 점수요" 한 줄이었습니다.
              아닌 것만 말하고 무엇인지는 안 말하면, 손님에게 76은
              아무 뜻도 없는 수입니다. 여기는 근거 대는 집이니 방어가
              아니라 **셈법 공개**로 처리합니다. 무엇이 몇 점을 올리고
              내렸는지 서버가 그대로 내려보냅니다.
          */}
          <div className="scw">
            {data.score_why.map((w, i) => (
              <p key={i}>
                <b>{w.k}</b>
                <i>{w.v > 0 ? `+${w.v}` : w.v}</i>
                <span>{w.t}</span>
              </p>
            ))}
          </div>
          <p className="sm">{data.score_says}</p>
          {/* ★ 줄 단위로 그립니다. 관계·일간·신강약·계절·용신을 곱해 만든
              다섯 줄이라, 한 문단으로 뭉치면 읽히지 않습니다. */}
          {data.notes.map((n) => <ServerText as="p" className="sm" key={n} html={`· ${n}`} />)}
          {/*
            ★ 어려운 말이 여섯 개 지나가는데 풀이가 한 줄도 없었습니다
              (쉬움 30점). 리포트 컷이 쓰는 상자를 그대로 답니다 —
              모르는 말을 만난 **그 자리**에 있어야 읽습니다.
          */}
          {data.terms_html && (
            <div dangerouslySetInnerHTML={{ __html: data.terms_html }} />
          )}
          </details>
        </>
      )}

      <button className="btn gh mt" onClick={() => router.push("/lobby")}>상담자 목록으로</button>
    </Shell>
  );
}
