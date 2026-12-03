// Presentation only: the server's calculation keys stay unchanged.
export const strengthLabel = (key: string) => ({
  신강: "나를 돕는 글자의 비중이 큰 편",
  중화: "글자의 비중이 비교적 균형을 이룸",
  신약: "나를 돕는 글자의 비중이 작은 편",
} as Record<string, string>)[key] ?? key;
export const flowLabel = (key: string) => ({
  비겁: "내 선택과 함께할 사람을 살핌", 식상: "생각을 표현하는 방법을 살핌",
  재성: "시간과 비용을 주고받는 조건을 살핌", 관성: "책임과 약속을 살핌",
  인성: "배움과 도움받을 조건을 살핌",
} as Record<string, string>)[key] ?? key;
