"use client";

/**
 * @screen h1
 * H · 이어지다 — h1 릴레이
 *
 * ★ 브레이크 (CLAUDE.md 절대 규칙 4)
 *     세션당 릴레이 2명 — **서버가 판정합니다.** 화면에서 우회하지 마세요.
 *     거절한 캐릭터는 다시 권하지 않습니다.
 *     무거운 자리 다음에는 무료 캐릭터를 강제로 앞에 붙입니다.
 * ★ 근거를 반드시 함께 보여줍니다. 강매로 읽히지 않게. (docs/08 §3)
 */
import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import Shell from "@/components/Shell";
import Scene from "@/components/scene/Scene";
import CharArt from "@/components/CharArt";
import ActOut from "@/components/ActOut";
import { Narration, Say } from "@/components/Narration";
import { api } from "@/lib/api";
import { LENS_BY_ID } from "@/lib/lenses";
import { useSession } from "@/lib/store";
import type { RelayResponse } from "@shared/chart";

export default function RelayPage() {

  const router = useRouter();
  const s = useSession();
  const [data, setData] = useState<RelayResponse | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const chartId = s.chartId;
  const sessionId = s.sessionId;
  const read = s.read;
  const skipped = s.skipped;
  const cur = s.cur;

  const opening = useRef(false);
  const [busy,setBusy] = useState(false);
  useEffect(() => {
    let active = true;
    setData(null);
    setErr(null);
    if (!chartId) return;
    api
      .relay({
        chart_id: chartId, session_id: sessionId,
        read, skipped, last_lens: cur,
        /* 고른 자리를 같이 넘깁니다 — 다음 사람을 고르는 무게가 됩니다. */
        concern: s.concern,
      })
      .then(result => { if (active) setData(result); })
      .catch(() => { if (active) setErr("추천할 상담자를 불러오지 못했어요."); });
    return () => { active = false; };
  }, [chartId, sessionId, read, skipped, cur, s.concern]);



  const go = async (lensId: string) => {
    // 브레이크 카운터는 서버가 셉니다.
    // 이 호출을 빠뜨리면 세션 2명 제한이 헐거워집니다.
    if (opening.current) return;
    opening.current = true;
    setBusy(true);
    setErr(null);
    try {
      const r = await api.consumeRelay(sessionId);
      s.set({cur:lensId, relayUsed:r.used});
      s.markRead(lensId);
      router.push("/report/" + lensId);
    } catch {
      opening.current = false;
      setBusy(false);
      setErr("상담을 열지 못했어요. 이용 한도와 연결 상태를 확인해 주세요.");
    }
  };

  if (!chartId) {
    return (
      <Shell screen="h1" title="다른 상담자 추천">
        <Narration lines={["먼저 사주를 계산해야 해요."]} />
        <button className="btn mt" onClick={() => router.push("/")}>내 사주부터 보겠습니다</button>
      </Shell>
    );
  }

  return (
    <Shell screen="h1" title="다른 상담자 추천" legal>
      <Scene id="handle" />
      <h1 className="reading-title">방금 풀이가 남긴 질문, 다른 관점에서는?</h1>
      <Say who="도령" lens="pungun">한 사람은 더 배울 것을, 다른 사람은 지켜야 할 몫을 짚습니다. 지금 남은 질문과 맞는 상담자를 골라보세요. 이번 이용에서는 2명까지 이어 볼 수 있어요. 건너뛴 상담자는 다시 추천하지 않아요.</Say>
      {err && <Say who="도령" lens="pungun">{err}</Say>}

      {data?.blocked ? (
        <div className="warn">
          <p>{data.block_reason}</p>
          <p className="sm">
            하루에 여러 사람을 몰아 듣는다고 더 알게 되지 않아요.
            오늘 들은 것을 먼저 두고 보세요.
          </p>
          <button className="btn gh mt" onClick={() => router.push("/lobby")}>상담자 목록으로</button>
        </div>
      ) : (
        <>
          {/* 정서 안전망 — 무거운 자리 다음엔 무료 캐릭터가 먼저 */}
          {data?.forced.map((id) => {
            const l = LENS_BY_ID[id];
            return (
              <div className="dz face" key={id} style={{ borderColor: "var(--teal)" }}>
                <div className="k">무료로</div>
                {/* ★ 얼굴이 없었소 (2026-09-02). 이 집이 파는 것은
                    해석이 아니라 **그 사람**인데, 이어 붙이는 자리에
                    이름과 값만 있었습니다. */}
                <div className="dzhead">
                  {l && <CharArt lens={l} size="card" />}
                  <div>
                    <p style={{ fontFamily: "var(--serif)", fontSize: 18,
                                color: l?.color }}>
                      {l?.name}
                    </p>
                    {l && (
                      <span className="topics">
                        {l.topics.split(" · ").map((t) => <i key={t}>{t}</i>)}
                      </span>
                    )}
                  </div>
                </div>
                <p className="sm">{l?.quote}</p>
                <button className="btn gh mt" disabled={busy} onClick={() => void go(id)}>
                  무료 풀이 보기
                </button>
              </div>
            );
          })}

          {data && data.recommend.length > 0 ? (
            <>
              <Narration lines={["도령이 옆방 문을 가리켰다."]} />
              {data.recommend.map((r) => {
                const l = LENS_BY_ID[r.lens_id];
                return (
                  <div className="dz face" key={r.lens_id}>
                    {/* ★ 얼굴을 붙입니다. 이름·근거·값만으로는 스무 명이
                        서로 구별되지 않습니다. 그림이 없으면 그 사람의
                        색과 한자로 자리만 잡습니다 (CharArt). */}
                    <div className="dzhead">
                      {l && <CharArt lens={l} size="card" />}
                      <div>
                        <p style={{ fontFamily: "var(--serif)", fontSize: 18,
                                    color: l?.color }}>
                          {r.name}
                        </p>
                        {l && (
                          <span className="topics">
                            {l.topics.split(" · ").map((t) => <i key={t}>{t}</i>)}
                          </span>
                        )}
                      </div>
                    </div>
                    <span className="src">근거 · {r.reason}</span>
                    {r.quote && (
                      <Say who={r.name} lens={r.lens_id}>{r.quote}</Say>
                    )}
                    {/*
                      ★ 값을 치르기 전에 적습니다 (2026-09-10).

                        재 보니 1순위의 62.7%가 값을 치른 **뒤에** 추가
                        입력을 요구했습니다. 목패에는 값만 적혀 있고
                        「적을 것이 더 있다」 는 말이 없었습니다.
                        표시가와 청구가를 같게 두는 것과 같은 자리요 —
                        목패에 보인 것이 그대로 나와야 하오.
                    */}
                    <p className="sm relay-asks">
                      {r.asks
                        ? `추가 질문: ${r.asks} · 입력은 선택이에요`
                        : "추가 입력 없이 읽을 수 있어요"}
                    </p>
                    <div className="og c2 mt">
                      <button
                        className="op"
                        disabled={busy || !r.released}
                        onClick={() => void go(r.lens_id)}
                      >
                        <b>{r.released ? "이 상담자의 풀이 보기" : "준비 중"}</b>
                        {/* ★ 여기 보이는 값이 그대로 청구됩니다.
                            전에는 카드가 캐릭터 값을 보여 주고 결제는
                            티어 값을 물려, 스무 캐릭터의 값이 한 번도
                            청구되지 않았습니다. (payments.price_of) */}
                        <span>
                          {r.price
                            ? `${r.price.toLocaleString()}원 · 이 상담자의 추가 풀이`
                            : "무료"}
                        </span>
                      </button>
                      {/*
                        ★ 레이블과 결과가 어긋나 있었습니다.
                          손님은 "나중에" 를 **유예**로 읽는데 시스템은
                          **영구 제외**로 처리했습니다. 작은 글씨로 적어
                          뒀지만, 나중에 후회할 종류의 비가역 선택입니다.
                          거절한 캐릭터를 재권유하지 않는 브레이크는 그대로
                          두고, 레이블을 결과에 맞춥니다.
                      */}
                      <button
                        className="op"
                        onClick={() => { s.markSkipped(r.lens_id); }}
                      >
                        <b>추천에서 제외</b>
                        <span>이 상담자는 다시 추천하지 않아요</span>
                      </button>
                    </div>
                  </div>
                );
              })}
              <p className="sm mt">
                이번 이용에서 다른 상담자의 풀이를 {data.breaks.per_session_relay}명까지 볼 수 있어요.
                지금까지 {s.relayUsed}명을 선택했어요.
              </p>
              {/* ★ 유예하는 길을 따로 냅니다. 세션만 닫고 제외는 안 합니다 —
                  브레이크는 그대로면서 손님이 무엇을 고르는지 알게 됩니다. */}
              {/*
                ★ 당김 0점이던 자리입니다. 옆자리를 늘어놓고 끝났소.
                  브레이크(세션당 둘)는 그대로 두고, 그걸 **고를 이유**로
                  씁니다 — 지어낸 압박이 아니라 이미 있는 규칙입니다.
              */}
              <ActOut kind="딜레마" next="다른 상담자가 살펴보는 내용">
                이번 이용에서 추가로 고를 수 있는 상담자는{" "}
                <b>{Math.max(0, data.breaks.per_session_relay - s.relayUsed)}명</b>이에요.
                {" "}전체 상담자 중 <b>{s.read.length}명</b>의 풀이를 봤어요.
                <br />
                추가 풀이를 고르지 않고 여기서 마쳐도 돼요.
              </ActOut>
              <button className="btn gh mt" onClick={() => router.push("/lobby")}>
                여기서 마치기
              </button>
            </>
          ) : (
            data && <Narration lines={["오늘 더 들을 사람은 없어요."]} />
          )}
        </>
      )}

      <button className="btn gh mt" onClick={() => router.push("/lobby")}>상담자 목록으로</button>
    </Shell>
  );
}
