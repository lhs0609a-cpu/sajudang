"use client";
import type { LockedCut } from '@shared/chart';
import { useSession } from '@/lib/store';
import { CHARACTER_QUESTIONS, CHAPTER_QUESTIONS } from '@/lib/curiosity';
import { readingText } from '@/lib/reading-journey';
import LockedVeil from '@/components/LockedVeil';
import { useState, useId } from 'react';
import { selectPreviewCuts } from '@/lib/preview-selection';
import { ReadingSpeaker } from './ReadingVoice';
import CharacterSpeech from './CharacterSpeech';
import { useRouter } from 'next/navigation';
import { saveReadingIntent } from '@/lib/reading-intent';
import { track } from '@/lib/track';

/*
 * 접힌 자리 맛보기.
 *
 * ★ 열일곱이 잠겼는데 **둘만** 보이고 있었습니다 (2026-09-21).
 *
 *   궁금증은 구체적일 때만 섭니다. 무엇을 놓치는지 모르면 아쉽지도
 *   않소. 둘만 보여 주고 나머지 열다섯은 이름조차 안 냈으니, 손님
 *   눈에 접힌 자리는 「두 컷」 이었습니다 — 값을 치를 까닭이 그만큼
 *   작아 보였다는 말이오.
 *
 * ★ 물음표를 달아 둔 자리가 **죽어 있었습니다.**
 *
 *   `QUESTIONS` 에 `daeun_now` 와 `yongsin` 이 적혀 있었는데 둘 다
 *   **무료 컷**입니다. 잠긴 목록에 영영 안 들어오니 이 표는 한 번도
 *   안 쓰였고, 정렬도 늘 제자리였습니다. 실제로 잠기는 컷으로
 *   다시 답니다.
 *
 * ★ 분량은 서버가 셉니다 — 화면이 적지 않습니다 (CLAUDE.md).
 *   수를 대야 손님이 무엇이 걸렸는지 그 자리에서 잽니다.
 */
const QUESTIONS: Record<string, string> = {
  axis: "내가 아는 나와 사주가 읽는 나, 어디서 달라져요?",
  hindsight: "지나온 시기의 해석을 내 경험과 비교하면 어떤가요?",
  counter: "이 해석이 틀렸다면 어디서 틀렸네요?",
  daeun_map: "나이에 따라 사주에서 살피는 주제가 어떻게 달라져요?",
  concern_pattern: "유독 이 고민이 반복되는 이유는 무엇이에요?",
  concern_turn: "다음 시기에는 이 고민의 어떤 점을 살펴보면 좋아요?",
  spine_depth: "남들은 장점이라는데, 나는 왜 그 일로 지치는 거예요?",
  ancestor: "태어난 해의 글자로 생활 배경을 어떻게 해석해요?",
  spine_scene: "이 특징을 회사나 가까운 관계에서 어떻게 확인해요?",
};

export default function NextReading({ cuts, onOpen, lensId: readingLens }: { cuts: LockedCut[]; onOpen?: () => void; lensId?: string }) {
  const router = useRouter();
  const chartId = useSession(s=>s.chartId);
  const currentLens = useSession(s => s.cur);
  const concern = useSession(s => s.concern);
  const [selected, setSelected] = useState<string | null>(null);
  const panelId = useId();
  const lensId = readingLens ?? currentLens;
  const rows = selectPreviewCuts(cuts, concern);
  const active = rows.find(c => c.id === selected) ?? rows[0];
  const question = (cut: LockedCut) => cut.reader_question ?? cut.reader_title ?? cut.title;
  if (!rows.length) return null;
  const rest = cuts.length - rows.length;
  const chars = cuts.reduce((n, c) => n + (c.chars ?? 0), 0);
  return <CharacterSpeech lensId={lensId}><section className="next-reading" aria-label="결제 후 열리는 실제 질문과 첫 문장">
    <p className="conversion-kicker">여기서 더 알고 싶다면</p>
    <h2>{question(active)}</h2>
    <p className="conversion-note">무료 풀이에서 떠오른 질문을 골라보세요. 추가 풀이의 실제 첫 문장과 답하는 범위를 먼저 보여드려요.</p>
    <div className="preview-questions" role="group" aria-label="더 알아보고 싶은 질문">
      {rows.map((cut, i) => <button type="button" key={cut.id} aria-pressed={active.id === cut.id} aria-controls={panelId} onClick={() => setSelected(cut.id)}>
        <span aria-hidden="true">{String(i + 1).padStart(2, '0')}</span><span>{question(cut)}</span><span aria-hidden="true">{active.id === cut.id ? '✓' : '+'}</span>
      </button>)}
    </div>
    <article className="preview-focus" id={panelId} aria-live="polite" aria-atomic="true">
      <div>
        <ReadingSpeaker lensId={lensId} label="이어서 들려줄 이야기" />
        <p className="conversion-kicker">결제 후 열리는 답의 실제 첫 문장</p>
        <h3>{question(active)}</h3>
        <p>{readingText(active.reader_teaser ?? active.teaser ?? '')}</p>
        <LockedVeil />
        {/* ★ 어느 목패부터 열리는지 같이 적습니다. 이름은 서버가
            실어 보낸 것이오 — 화면이 지어내지 않습니다. */}
        <p className="preview-answer">{active.reader_deliverable ?? `「${active.reader_title ?? active.title}」에서 계산 근거와 생활에서 비교할 해석을 이어서 읽을 수 있어요.`}</p>
        <small>{active.need_tier_name}부터 열림 · {active.chars.toLocaleString()}자</small>
      </div>
    </article>
    <p className="conversion-note">전체 <b>{cuts.length}개 항목 · {chars.toLocaleString()}자</b>{rest > 0 ? ` · 이 밖에 ${rest}개 이야기가 더 이어져요.` : ''}</p>
    {onOpen && <button className="btn" onClick={()=>{
      if(chartId)saveReadingIntent({chartId,lensId,concern,question:question(active),title:active.title,tier:active.need_tier_name,tierId:active.need_tier,includedInSubscription:active.included_in_subscription,chapterId:active.id});
      useSession.getState().set({cur:lensId});track('price_view','d1');
      router.push(`/pay?step=d1&direct=1&tier=${encodeURIComponent(active.need_tier)}`);
    }}>이 질문의 풀이와 가격 확인하기</button>}
  </section></CharacterSpeech>;
}
