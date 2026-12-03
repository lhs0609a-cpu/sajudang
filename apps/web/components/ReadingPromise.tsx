import {READING_QUESTIONS} from '@/lib/reading-journey';

export default function ReadingPromise({concern,compact=false}:{concern?:string;compact?:boolean}) {
  return <section className={'reading-promise'+(compact?' compact':'')} aria-label="이번 풀이에서 가져갈 내용">
    <p className="conversion-kicker">읽고 끝내지 않도록, 선택할 때 쓸 답까지</p>
    {concern&&<h2>{READING_QUESTIONS[concern]}</h2>}
    <ol><li><strong>나를 짚은 답</strong><span>사주의 조합과 지금 고민을 함께 읽어요.</span></li>
      <li><strong>답이 달라지는 조건</strong><span>근거와 예외를 실제 상황과 비교해요.</span></li>
      <li><strong>내 선택 노트</strong><span>읽은 답과 내 조건·다음 행동을 저장해요.</span></li></ol>
  </section>;
}
