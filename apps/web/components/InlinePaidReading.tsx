"use client";

import type { LockedCut } from '@shared/chart';
import { useEffect, useRef } from 'react';
import { track } from '@/lib/track';
import { saveReadingIntent } from '@/lib/reading-intent';
import { useSession } from '@/lib/store';
import { LENS_BY_ID } from '@/lib/lenses';
import { readingText } from '@/lib/reading-journey';
import { selectPreviewCuts } from '@/lib/preview-selection';
import { ReadingSpeaker } from './ReadingVoice';
import CharacterSpeech from './CharacterSpeech';
import { characterConcern } from '@/lib/character-topic';
import { useRouter } from 'next/navigation';

/**
 * 무료 구간에서 **잠긴 풀이를 맛보이는 자리.**
 *
 * ★ 한 자리뿐입니다 (2026-09-25).
 *
 *   손님이 무료 구간 전문을 붙여 놓고 말했습니다 — 「왜 전체가 풀이가
 *   어렵고 와닿지가 않지? 전체 다 그래.」 세어 보니 한 장에 페이월로
 *   부르는 말이 **25.6번**이었습니다. 이 상자가 두 번(`spine_depth` ·
 *   `lens_bridge`), 끝의 페이월이 한 번, 그 셋이 각각 같은 물음을 다시
 *   내서 「버틸 힘은 있는데…」 한 줄이 한 장에 네 번 섰습니다.
 *
 *   읽다가 광고판에 자꾸 부딪히면 손님은 글을 못 믿습니다. 값이 오가는
 *   자리는 하나로 족합니다 — **뒤쪽 한 곳**에 둡니다. 앞에 두면 그 사람을
 *   들어 보기 전에 값을 먼저 말하는 셈이고, 무료 구간이 그 사람을 들려
 *   주려고 있는 자리이기 때문입니다.
 *
 *   ★ 어느 자리가 가장 잘 서는지는 **계측이 답할 일**입니다
 *     (`inline_offer_view` · `inline_offer_click` 이 이미 찍습니다).
 *     감으로 늘리지 마시오 — 늘리면 또 25번이 됩니다.
 */
export const INLINE_READING_SLOTS = ['lens_bridge'];

export default function InlinePaidReading({after, cuts, lensId, onOpen}: {after: string; cuts: LockedCut[]; lensId: string; onOpen: () => void}) {
  const router = useRouter();
  const concern = characterConcern(lensId, useSession(s => s.concern));
  const chartId = useSession(s => s.chartId);
  const review = useSession(s => s.hookReview);
  const index = INLINE_READING_SLOTS.indexOf(after);
  const lens = LENS_BY_ID[lensId];
  const rejected = review?.chartId === chartId && review.concern === concern && review.lensId === lensId
    && Object.values(review.answers).some(answer => answer === false);
  const cut = selectPreviewCuts(cuts, concern)[index];
  const enabled = index >= 0 && !!lens?.price && !rejected && !!cut?.teaser;
  const node = useRef<HTMLElement | null>(null);
  useEffect(() => {
    if (!enabled || !node.current) return;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const observer = new IntersectionObserver(([entry]) => {
      clearTimeout(timer);
      if (entry.isIntersecting && entry.intersectionRatio >= .5) timer = setTimeout(() => {
        track('inline_offer_view', location.pathname === '/pay' ? 'd0' : 'c2', {stage:index+1});
        observer.disconnect();
      }, 1000);
    }, {threshold: .5});
    observer.observe(node.current);
    return () => {clearTimeout(timer);observer.disconnect();};
  }, [enabled, index, cut?.id, lensId, chartId, concern]);
  if (!enabled) return null;
  const chapterQuestion = cut.reader_question ?? `${cut.reader_title ?? cut.title}에서 무엇을 더 읽을 수 있을까?`;
  return <CharacterSpeech lensId={lensId}><aside ref={node} className="inline-paid-reading" data-lens={lensId} data-chapter={cut.id} aria-label={`${lens.name}의 결제 후 공개되는 판단`}>
    {/* ★ 물음은 **하나**입니다 (2026-09-25).
     *
     *   여기 물음이 셋 연달아 섰습니다 — 고민 물음(PAIN_POINTS) · 그 컷이
     *   답하는 물음(chapterQuestion) · 캐릭터 물음(CHARACTER_QUESTIONS).
     *   셋이 다 물음표로 끝나니 손님은 무엇에 답을 받는지 모릅니다.
     *
     *   남기는 것은 **그 컷이 답하는 물음**입니다 — 값을 치르면 열리는 것이
     *   그것이기 때문입니다. 고민 물음은 맥락 한 줄로 남기고, 캐릭터 물음은
     *   뺍니다(무료 끝의 페이월이 이미 냅니다 — 한 장에 네 번 서던 줄이오). */}
    <ReadingSpeaker lensId={lensId} label={cut.reader_title ?? cut.title} />
    <p className="inline-paid-context">{cut.reader_deliverable ?? '무료 풀이에서 더 궁금해진 내용을 이어서 읽는 항목입니다.'}</p>
    <h3>{chapterQuestion}</h3>
    <p className="inline-paid-perspective">{lens.name}이 자세히 살펴볼 내용</p>
    <blockquote><span>추가 해석의 실제 첫 문장</span><p>{readingText(cut.reader_teaser ?? cut.teaser ?? '')}</p></blockquote>
    <div className="inline-paid-mask" aria-label="결론이 갈리는 다음 해석은 결제 후 공개됩니다">
      <p><strong>이 항목을 끝까지 읽고 싶다면</strong> 아래에서 포함된 해석과 가격을 확인할 수 있습니다.</p>
      <span aria-hidden="true"><i/><i/><i/></span>
    </div>
    <p className="inline-paid-scope">「{cut.reader_title ?? cut.title}」 · 약 {cut.chars.toLocaleString()}자 · {cut.need_tier_name}부터 열립니다.</p>
    <button className="btn" onClick={() => {
      if (chartId) saveReadingIntent({chartId,lensId,concern,question:chapterQuestion,title:cut.title,tier:cut.need_tier_name,tierId:cut.need_tier,includedInSubscription:cut.included_in_subscription,chapterId:cut.id,excerpt:readingText(cut.reader_teaser??cut.teaser??''),deliverable:cut.reader_deliverable});
      track('inline_offer_click', location.pathname === '/pay' ? 'd0' : 'c2', {stage:index+1});
      useSession.getState().set({cur:lensId});
      track('price_click', location.pathname === '/pay' ? 'd0' : 'c2');
      router.push(`/pay?step=d1&direct=1&tier=${encodeURIComponent(cut.need_tier)}`);
    }}>포함된 내용과 가격 보기</button>
    <p className="inline-paid-continue">무료 이야기는 아래에서 계속 읽을 수 있어요 ↓</p>
  </aside></CharacterSpeech>;
}
