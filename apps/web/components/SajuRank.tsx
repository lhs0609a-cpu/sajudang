import type { Features } from "@shared/chart";
import styles from "./SajuRank.module.css";

/** A deterministic entertainment scale, not a population percentile. */
export function balanceRank(elements: Features["elements"]) {
  const values = Object.values(elements);
  if (values.length !== 5 || values.some(v => !Number.isFinite(v) || v < 0)) return null;
  const total = values.reduce((a, b) => a + b, 0);
  if (total <= 0) return null;
  const deviation = values.reduce((sum, value) => sum + Math.abs(value / total - 0.2), 0);
  const score = Math.round(Math.max(0, Math.min(1, 1 - deviation / 1.6)) * 100);
  return { score, top: Math.max(1, 100 - score) };
}

export default function SajuRank({ f }: { f: Features }) {
  const rank = balanceRank(f.elements);
  if (!rank) return null;
  return <section className={styles.card} aria-label="내 사주 오행 균형 지수">
    <p className={styles.eyebrow}>첫풀이 · 내 사주부터 한눈에</p>
    <h2 className={styles.title}>당신의 사주는<br/>오행 균형 지수 기준</h2>
    <p className={styles.rank}>상위 <strong>{rank.top}<span>%</span></strong>입니다</p>
    <p className={styles.caption}>사주당 재미용 자체 지수 · 실제 인구 순위가 아니에요</p>
    <meter className={styles.meter} min={0} max={100} value={rank.score} aria-label={`오행 균형 ${rank.score}점`} />
    <p>오행 균형 <b>{rank.score}점</b> / 100점</p>
    <p>{rank.score >= 80 ? "다섯 기운이 비교적 고르게 담겨 있어요." : rank.score >= 50 ? "고르게 쓰는 기운과 더 두드러지는 기운이 함께 있어요." : "특정 기운이 뚜렷하게 드러나는 사주예요."} 다음 풀이에서 나만의 강점을 확인해 보세요.</p>
    <div className={styles.elements} aria-label="내 사주의 오행별 비중">
      {Object.entries(f.elements).map(([element, value]) => <div key={element}><span>{element}</span><b>{Math.round(value / Object.values(f.elements).reduce((a, b) => a + b, 0) * 100)}%</b></div>)}
    </div>
    <p className={styles.caption}>위 비중은 내 명식 안의 기운 구성입니다. 재물·연애·직업의 순위나 성공 확률을 뜻하지 않아요.</p>
    {!f.hour_known && <p className={styles.caption}>출생 시간 미입력 · 세 기둥 기준의 참고값이며, 시간을 입력하면 달라질 수 있어요.</p>}
    <details><summary>어떻게 계산했나요?</summary><p>오행 비중이 각각 20%에 얼마나 가까운지 계산해 0~100점으로 표시했어요. 비중과 20%의 차이를 모두 더한 뒤 최대 편차 160%로 나누어 균형 점수로 환산합니다. ‘상위 %’는 100에서 점수를 뺀 재미용 표기이며, 최솟값은 1%예요. 실제 사람들과 비교한 백분위가 아니며 운의 좋고 나쁨이나 성공 가능성을 뜻하지 않아요.</p></details>
  </section>;
}
