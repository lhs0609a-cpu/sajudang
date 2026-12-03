"use client";

/**
 * 물으신 자리가 묻는 것 — 고민 물음.
 *
 * ★ 캐릭터가 받는 것(ExtraAsk)과 **다른 자리**입니다.
 *   저건 그 사람을 고른 까닭이고, 이건 손님이 여섯 칸에서 고른
 *   자리가 묻는 것입니다 — 돈을 물었으면 돈이 어디서 오고 어디서
 *   새는지. (engine/topic.py · docs/20 §4-5)
 *
 * ★ 고를 것만 냅니다.
 *   자유 입력은 안 받습니다 — 개인정보가 섞이고 가드를 우회합니다.
 *   목록도 문장도 서버가 정합니다(`rep.asks`). 화면이 제 손으로
 *   물음을 적으면 엔진이 달라져도 이 줄만 안 바뀌어 또 어긋납니다.
 *
 * ★ 「모르겠소」는 답이 아니라 **노출**입니다.
 *   그렇소·아니오 둘만 두면 애매한 사람이 거짓 답을 눌러 공감률이
 *   오염되고, 아무것도 안 누르면 그 자리에서 나갑니다.
 *
 * ★ 저장하지 않습니다. 요청에 실어 보내고 그걸로 끝입니다.
 *
 * ★ 버튼은 **손님의 말**로 적습니다 (합쇼체). 집의 말투로 적으면
 *   손님은 그게 자기 말인 줄 모릅니다. (.\dev.ps1 buttons)
 */
import { useEffect, useState } from "react";
import { track } from '@/lib/track';
import { ConcernReminder } from "./ConcernArtwork";
import { useSession } from "@/lib/store";

export type TopicAskSpec = {
  id: string;
  title: string;
  q: string;
  options: { id: string; label: string }[];
  q2?: string;
  options2?: { id: string; label: string }[];
  q3?: string;
  options3?: { id: string; label: string }[];
  character_axis?: string;
  q4?: string;
  options4?: { id: string; label: string }[];
  q5?: string;
  options5?: { id: string; label: string }[];
};

export default function TopicAsk({
  screen = 'c2',
  spec, onSubmit, onSkip, busy,
}: {
  screen?: 'c2' | 'd0';
  spec: TopicAskSpec;
  onSubmit: (extras: Record<string, unknown>) => void;
  /** 넘어가는 길. 없으면 이 자리가 막다른 칸이 되오. */
  onSkip?: () => void;
  busy?: boolean;
}) {
  const [pick, setPick] = useState<string | null>(null);
  const concern = useSession(s => s.concern);
  const [pick2, setPick2] = useState<string | null>(null);
  const [pick3, setPick3] = useState<string | null>(null);
  const [pick4, setPick4] = useState<string | null>(null);
  const [pick5, setPick5] = useState<string | null>(null);
  const total = [spec.options,spec.options2,spec.options3,spec.options4,spec.options5].filter(Boolean).length;
  useEffect(()=>{track('situation_view',screen,{n:total});},[screen,spec.id,total]);

  const ready = [pick,pick2,pick3,pick4,pick5].some(Boolean);

  return (
    <section className="extraask noprint" aria-label="추가 질문에 답하면 아래 해석이 바뀝니다">
      <ConcernReminder concern={concern} />
      <p className="ttl">선택 · 내 상황에 맞춰 읽기</p>
      <h2 className="ask-heading">{spec.title}</h2>
      <p className="why">
        지금 상황과 가까운 답만 골라 주세요. <b>고른 상황에 맞춰 아래 풀이가 바뀌어요.</b> 답하지 않고 계속 읽어도 돼요.
      </p>

      <p className="q">{spec.q}</p>
      <div className="og c2">
        {spec.options.map((o) => (
          <button key={o.id}
                  className={`op ${pick === o.id ? "on" : ""}`}
                  aria-pressed={pick === o.id}
                  onClick={() => {setPick(pick===o.id?'':o.id);track('situation_answer',screen,{stage:1});}}>
            <b>{o.label}</b>
          </button>
        ))}
      </div>

      {spec.q2 && spec.options2 && (
        <>
          <p className="q">{spec.q2}</p>
          <div className="og c2">
            {spec.options2.map((o) => (
              <button key={o.id}
                      className={`op ${pick2 === o.id ? "on" : ""}`}
                      aria-pressed={pick2 === o.id}
                      onClick={() => {setPick2(pick2===o.id?'':o.id);track('situation_answer',screen,{stage:2});}}>
                <b>{o.label}</b>
              </button>
            ))}
          </div>
        </>
      )}

      {spec.q3 && spec.options3 && (
        <>
          <p className="q">{spec.q3}</p>
          <div className="og c2">
            {spec.options3.map((o) => (
              <button key={o.id}
                      className={`op ${pick3 === o.id ? "on" : ""}`}
                      aria-pressed={pick3 === o.id}
                      onClick={() => {setPick3(pick3===o.id?'':o.id);track('situation_answer',screen,{stage:3});}}>
                <b>{o.label}</b>
              </button>
            ))}
          </div>
        </>
      )}

      {spec.q4 && spec.options4 && (
        <><p className="ttl">이 상담자만의 관점 · {spec.character_axis}</p><p className="q">{spec.q4}</p>
          <div className="og c2">{spec.options4.map(o => <button key={o.id} className={`op ${pick4===o.id?'on':''}`} aria-pressed={pick4===o.id} onClick={()=>{setPick4(pick4===o.id?'':o.id);track('situation_answer',screen,{stage:4});}}><b>{o.label}</b></button>)}</div></>
      )}
      {spec.q5 && spec.options5 && (
        <><p className="q">{spec.q5}</p>
          <div className="og c2">{spec.options5.map(o => <button key={o.id} className={`op ${pick5===o.id?'on':''}`} aria-pressed={pick5===o.id} onClick={()=>{setPick5(pick5===o.id?'':o.id);track('situation_answer',screen,{stage:5});}}><b>{o.label}</b></button>)}</div></>
      )}

      <p className="ask-status" role="status">{busy ? "고른 답을 반영해 해석을 다시 만드는 중이에요." : ready ? "고른 답만 반영합니다. 답하지 않은 상황은 짐작하지 않습니다." : "아는 질문만 답해도 됩니다. 고른 답을 다시 누르면 취소됩니다."}</p>
      <button className="btn go" disabled={!ready || busy}
              onClick={() => {track('situation_complete',screen);onSubmit({
                topic: { choice: pick ?? '', ...(pick2 ? { choice2: pick2 } : {}),
                         ...(pick3 ? { choice3: pick3 } : {}),
                         ...(pick4 ? { choice4: pick4 } : {}),
                         ...(pick5 ? { choice5: pick5 } : {}) },
              });}}>
        {busy ? "이 답으로 해석 다시 만들기" : "답을 반영해 해석 보기"}
      </button>

      {/*
        ★ 「모르겠소」가 **머리말에만 있고 버튼이 없었습니다** (2026-09-10).

          그렇소·아니오 둘만 두면 애매한 사람이 거짓 답을 눌러 공감률이
          오염된다고 적어 놓고, 정작 넘어갈 길을 안 냈습니다. 고를 것을
          안 고르면 단추가 잠긴 채라 이 자리가 **막다른 칸**이었습니다.

        ★ 넘긴 것은 **판정하지 않습니다.** 답이 아니라 노출로만 셉니다 —
          그래야 「이 문장이 맞았다」 는 셈이 안 더러워집니다.

        ★ 버튼은 손님의 말(합쇼체)로 적습니다. 집의 말투로 적으면
          손님은 그게 자기 말인 줄 모릅니다.
      */}
      <button className="btn gh lk" disabled={busy} onClick={() => {track('situation_skip',screen);onSkip?.();}}>
        잘 모르겠습니다 · 건너뛰겠습니다
      </button>
    </section>
  );
}
