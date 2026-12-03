/**
 * 글에서 건너온 고민 — 진입 흐름이 **미리 짚어** 둡니다.
 *
 * ★ 글 끝 단추는 `/?concern=money` 로 옵니다. 그런데 고민을 고르는 자리
 *   (a5)는 생년월일을 적은 **뒤**이고, 대문에서 `beginReading` 이 고른
 *   고민을 비웁니다. 그래서 탭 하나 동안만 여기 적어 둡니다.
 *
 * ★ 고르는 것은 여전히 손님이오. 짚어만 두고 넘기지는 않습니다.
 *   계측에는 안 실립니다 — 고민은 그 사람에 대한 것이오.
 */
const KEY = "sd.journal-concern";
const OK = ["money", "work", "love", "people", "dir", "health", "real_estate"];

export function rememberJournalConcern(value: string | null): void {
  if (!value || !OK.includes(value)) return;
  try { sessionStorage.setItem(KEY, value); } catch { /* 사생활 보호 모드 */ }
}

/** 한 번 꺼내면 지웁니다 — 다음 상담까지 따라가지 않게. */
export function takeJournalConcern(): string | null {
  try {
    const v = sessionStorage.getItem(KEY);
    if (v) sessionStorage.removeItem(KEY);
    return v && OK.includes(v) ? v : null;
  } catch { return null; }
}
