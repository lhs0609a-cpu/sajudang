"use client";

/**
 * 이어지는 자리 — 무료가 끝난 뒤 **누구에게 물을지** 잇는다.
 *
 * ★ 손님이 시킨 것 (2026-09-17)
 *
 *   "자연스럽게 무료가 끝나면 20명 보여주고 누구한테 상담받을지도
 *    연결되어야하고"
 *
 *   무료 6단 끝에는 「값을 고르겠습니다」 와 「한 장으로 받겠습니다」
 *   둘뿐이었습니다. 이 사람 말이 안 맞는 손님에게는 나가는 길밖에
 *   없었소 — 이 집이 파는 것은 「겹치는 데와 갈리는 데」 인데요.
 *
 * ★ 릴레이를 씁니다 — 목록이 아니라 **추천**이오
 *
 *   스무 명을 그냥 늘어놓으면 고르는 일이 손님 몫이 됩니다. 이 집은
 *   **사주 조건이 다음 사람을 고르는** 집이라(CLAUDE.md 한 줄 소개),
 *   `engine/relay` 가 근거를 대며 골라 줍니다. 그 근거를 같이 냅니다.
 *
 * ★ 브레이크는 그대로 둡니다
 *
 *   세션당 릴레이 둘 · 거절한 사람 재권유 없음 — 서버가 셉니다
 *   (`api.consumeRelay`). 여기서 그 셈을 건너뛰면 브레이크가
 *   헐거워집니다. 누르는 순간에만 셉니다 — 보여 주는 것은 안 셉니다.
 */
import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import CharArt from "@/components/CharArt";
import ServerText from "@/components/ServerText";
import { LENS_BY_ID } from "@/lib/lenses";
import { CHARACTER_QUESTIONS } from "@/lib/curiosity";
import { useSession } from "@/lib/store";

type Row = { lens_id: string; name: string; reason: string;
             question?: string; forced?: boolean; price?: number | null; quote?: string | null };

export default function NextSeats({suggestions}: {suggestions?: Row[]}) {
  const router = useRouter();
  const s = useSession();
  const [rows, setRows] = useState<Row[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => {
    if (!s.chartId) return;
    let alive=true;
    setRows(null);
    api.relay({
      chart_id: s.chartId, session_id: s.sessionId,
      read: s.read, skipped: s.skipped, last_lens: s.cur,
      concern: s.concern,
    })
      .then((d) => {
        if (!alive) return;
        const eligible=(d.recommend ?? []) as Row[];
        const contextual=eligible.map(row => ({...row,...suggestions?.find(suggestion=>suggestion.lens_id===row.lens_id)}));
        if (suggestions) contextual.sort((a,b)=>suggestions.findIndex(r=>r.lens_id===a.lens_id)-suggestions.findIndex(r=>r.lens_id===b.lens_id));
        const forced=(d.forced ?? []).flatMap(id=>{
          const character=LENS_BY_ID[id];
          if (!character) return [];
          return [{lens_id:id,name:character.name,reason:'잠시 쉬어갈 수 있는 무료 풀이예요.',...suggestions?.find(r=>r.lens_id===id),forced:true}];
        });
        setRows([...forced,...contextual]);
      })
      .catch(() => {if (alive) setRows([]);});
    return () => {alive=false;};
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [s.chartId, s.sessionId, s.cur, s.concern, suggestions]);

  useEffect(() => load(), [load]);

  const go = async (lensId: string, forced = false) => {
    if (busy) return;
    setBusy(true); setError(null);
    /* 브레이크 셈은 서버가 합니다 — 빠뜨리면 세션 2명 제한이 헐거워지오. */
    try {
      const r = forced ? {used:s.relayUsed,limit:s.relayUsed} : await api.consumeRelay(s.sessionId);
      if (!forced && r.used > r.limit) {
        s.set({relayUsed:r.used}); setRows([]);
        setError('이번에 이어서 읽을 수 있는 상담자를 모두 만났어요. 오늘 읽은 풀이를 요약해서 남겨보세요.');
        return;
      }
      const topic = s.topicPick;
      s.set({ cur: lensId, relayUsed: r.used,
        ...(topic?.chartId === s.chartId && topic?.concern === s.concern && topic?.lensId === s.cur
          ? {topicPick: {...topic, lensId,
            choice4: /^[a-e]$/.test(topic.choice4 ?? '') ? undefined : topic.choice4,
            choice5: /^[a-e]$/.test(topic.choice5 ?? '') ? undefined : topic.choice5}} : {}) });
      s.markRead(lensId);
      router.push("/pay?step=d0");
    } catch (e) {
      setError(e instanceof Error ? e.message : '다음 상담자를 열지 못했어요. 잠시 후 다시 시도해 주세요.');
    } finally {
      setBusy(false);
    }
  };

  const available = (rows ?? []).filter(r => r.lens_id !== s.cur && !s.skipped.includes(r.lens_id) && LENS_BY_ID[r.lens_id]?.released);
  return (
    <section className="nextseats">
      <h2>같은 고민을 다른 눈으로 짚어보면</h2>
      {/* ★ 이 줄이 「왜 다음 사람이 필요한가」 입니다. 없으면 목록이
          그냥 메뉴판이 되오. */}
      <p className="sm">{suggestions ? '방금 읽은 결론에서 이어지는 질문이에요. 고른 상황을 이어받아, 다른 관점의 무료 풀이로 살펴봐요.' : '입력한 사주와 고민을 바탕으로 다른 부분을 짚어줄 상담사를 골랐어요.'}</p>
      {error && <p role="alert">{error}</p>}
      {available.slice(0, 2).map((r) => {
        const l = LENS_BY_ID[r.lens_id];
        return (
          <div className="dz face" key={r.lens_id}>
            <div className="dzhead">
              {l && <CharArt lens={l} size="chip" />}
              <div>
                <p className="nsname" style={{ color: l?.color }}>{r.name}</p>
                {l && (
                  <span className="topics">
                    {l.topics.split(" · ").map((t) => <i key={t}>{t}</i>)}
                  </span>
                )}
              </div>
            </div>
            <h3 className="reading-next-question">{r.question ?? CHARACTER_QUESTIONS[r.lens_id]}</h3>
            {/* 근거는 서버 글이라 **그려야** 하오 — 풀이가 붙어 옵니다. */}
            <ServerText className="conversion-note" html={`이 관점을 권하는 이유 · ${r.reason}`} />
            <button className="btn mt" disabled={busy} onClick={() => void go(r.lens_id, r.forced)}>
              {r.name}의 무료 풀이 읽기
            </button>
          </div>
        );
      })}
      <button className="btn gh" onClick={() => router.push("/lobby?tab=b2")}>
        상담자 20명을 다 보겠습니다
      </button>
    </section>
  );
}
