/**
 * 캐릭터 20인 — 화면 표시용 최소 정보.
 * 프롬프트·금지어·조건식은 서버에만 있습니다. (docs/02 §7)
 */
export interface LensInfo {
  id: string;
  name: string;
  hanja: string;
  group: string;
  /**
   * ★ 별칭 — 진열대 카드에 적히는 짧은 말 (「붉은 눈」 「노름꾼」).
   *
   *   전에는 이 자리도 `archetype` 이었습니다. 그런데 서버(seed)의
   *   archetype 은 **원형**입니다 — 「위험한 매력」처럼 그림을 그릴 때
   *   쓰는 말이지요. 이름이 같으니 스무 명 중 **열여덟 명**이 서버와
   *   화면에서 서로 다른 값을 들고 있었습니다.
   *
   *   같은 이름에 다른 것을 담으면 언젠가 하나를 보고 다른 하나를
   *   고칩니다. 이름을 갈랐습니다.
   */
  epithet: string;
  /** 원형 — 그림을 그릴 때 쓰는 말. seed/lenses.json 과 같아야 합니다. */
  archetype: string;
  /**
   * ★ 무엇을 잘 보는 사람인가.
   *
   *   진열대에 스무 명이 늘어서 있는데, 손님이 아는 것은 이름과
   *   「차가운 미남」 같은 생김새뿐이었습니다. 무엇을 사는지 모른 채
   *   고르라는 셈입니다. 재회가 걸린 사람은 연담을, 돈이 걸린 사람은
   *   행수를 찾아야 합니다.
   *
   *   지어낸 말이 아니라 각자가 **실제로 받는 것과 읽는 자리**에서
   *   나왔습니다 (seed/lenses.json 의 input · lens_view 의 focus).
   */
  specialty: string;
  /**
   * ★ 무엇을 들고 오는 자리인가 — 손님의 말로.
   *
   *   `specialty` 는 **읽는 법**입니다 (「왜 하필 지금」 「타고난 그릇」
   *   「신살과 자리」). 그건 이 집이 쓰는 말이지 손님이 쓰는 말이 아닙니다.
   *   손님은 「재회」 「돈」 「시험」 을 들고 옵니다. 스무 명이 늘어서
   *   있는데 읽는 법만 적혀 있으면, 재회가 걸린 사람이 연담을 못 찾고
   *   그냥 나갑니다.
   *
   *   ★ 없는 상품을 적지 않습니다. 이 집이 실제로 받는 것만 적습니다 —
   *     투자 시점, 질병, 합격 여부 같은 것은 가드가 막는 자리라
   *     여기에도 안 적습니다 (docs/11 · engine/guard.py).
   *
   *   ` · ` 로 끊어 적고 화면이 칩으로 나눕니다. seed/lenses.json 과
   *   같아야 합니다 (tests/test_lens_sources_agree.py).
   */
  topics: string;
  color: string;
  price: number;
  released: boolean;
  quote: string;
}

export const LENSES: LensInfo[] = [
  { id: "pungun", name: "풍운도령", hanja: "風雲道令", group: "정통", epithet: "차가운 미남", archetype: "차가운 미남", specialty: "승진·새 업무의 인수 조건", topics: "맡을 책임과 내 결정권을 대조하기 · 도움을 요청할 상대와 시점 정하기", color: "#E5B87A", price: 19900, released: true, quote: "급한 일마다 그대 이름이 붙는다면, 그 집에서 제일 싼 게 그대 저녁이오." },
  { id: "baegun", name: "백운선사", hanja: "白雲禪師", group: "정통", epithet: "백발 미청년", archetype: "백발 미청년", specialty: "환경이 바뀌면 달라지는 내 컨디션", topics: "같은 일을 수월하게 한 날과 막힌 날 비교하기 · 시간·공간·도움 중 부담을 만드는 조건 좁히기", color: "#BFD3D6", price: 15900, released: true, quote: "갈 곳이 셋이라면서 셋 다 남이 좋다는 곳이면, 그대 자리는 어디 있소?" },
  { id: "cheongam", name: "청암거사", hanja: "靑巖居士", group: "정통", epithet: "무뚝뚝한 장년", archetype: "야성적인", specialty: "두 직장 사이에서 결정을 가르는 조건", topics: "두 선택에서 포기하기 어려운 조건 찾기 · 결론을 뒤집을 정보 한 가지 가려내기", color: "#8FA6B8", price: 15900, released: true, quote: "성실하다고? 그건 자네가 쓴 평이고. 자네 빠지면 어디서 일이 막히나?" },
  { id: "sigye", name: "시계장이", hanja: "時計", group: "정통", epithet: "안경 미남", archetype: "지적인 안경", specialty: "대운과 올해로 보는 일의 준비 순서", topics: "현재 대운과 올해의 역할 겹침 읽기 · 다음 대운 시작 전후 바뀌는 준비 비교하기", color: "#C4B8A0", price: 15900, released: true, quote: "좋은 때 기다린다면서 접수 마감도 모르면, 시계는 대체 누구 손목에 있습니까?" },
  { id: "eunbyeol", name: "은별 무녀", hanja: "銀星", group: "검사", epithet: "은발 무녀", archetype: "차가운 분석가", specialty: "사람에 따라 달라지는 내 반응", topics: "편한 상대와 평가하는 상대 앞의 반응 비교하기 · 평소 성격 설명이 빗나가는 장면 찾기", color: "#DCD6E2", price: 19900, released: true, quote: "네 글자가 대신 사과해 주던가요? 말실수한 자리에 유형표는 안 앉아 있었잖아요." },
  { id: "jeokhyeol", name: "적혈랑", hanja: "赤血娘", group: "검사", epithet: "붉은 눈", archetype: "위험한 매력", specialty: "끌리는 사람과 지킬 수 있는 관계", topics: "당기는 순간과 부딪히는 순간 나란히 읽기 · 양보해도 되는 것과 반복되면 힘든 것 구분하기", color: "#C9707A", price: 9900, released: true, quote: "입으론 괜찮다 해놓고 눈치 시험을 보면, 채점표는 너 혼자 들고 있는 거야." },
  { id: "monghwa", name: "몽화", hanja: "夢畵", group: "검사", epithet: "몽환 소녀", archetype: "서늘한 신비", specialty: "새 모임에 끌리는 이유", topics: "지금 모임에서 벗어나고 싶은 역할 찾기 · 새 무리에 실제로 기대하는 경험 짚기", color: "#D98BA5", price: 15900, released: true, quote: "꿈에서 날 외면한 사람한테 아침부터 벌을 주면, 그 사람은 밤새 무슨 재판을 받은 거예요?" },
  { id: "seoyeok", name: "서역 별지기", hanja: "西域", group: "술수", epithet: "이방인", archetype: "이국적 미남", specialty: "태양 별자리와 사주로 읽는 나의 방향", topics: "부러웠던 선택 뒤에 붙은 지원 조건 살피기 · 내가 쓸 수 있는 시간과 결정권 대조하기", color: "#7FA0C4", price: 19900, released: true, quote: "여행지에서 찍은 노을로 이삿짐을 싸다니. 그 동네 월요일 아침도 사 보셨소?" },
  { id: "paeseon", name: "패선생", hanja: "牌先生", group: "술수", epithet: "노름꾼", archetype: "능글맞은 미남", specialty: "사주와 세 장 타로로 읽는 선택", topics: "추가하려는 일이 밀어낼 기존 약속 찾기 · 끝내기·넘기기·미루기의 대가 비교하기", color: "#D4C29A", price: 9900, released: true, quote: "원하는 패 나올 때까지 뒤집을 거면 자네가 점쟁이를 해. 내 손은 왜 빌렸나?" },
  { id: "myeonsang", name: "면상선생", hanja: "面相先生", group: "술수", epithet: "관상가", archetype: "날카로운 미남", specialty: "감정이 시작된 곳과 드러난 곳", topics: "불편함이 처음 생긴 상대와 상황 짚기 · 참았던 감정이 다른 자리로 옮겨가는 순간 읽기", color: "#C9A87F", price: 9900, released: true, quote: "눈썹 한 번 찌푸렸다고 속마음 판결까지 끝냈습니까? 증인은 어디 있습니까?" },
  { id: "wolha", name: "월하선녀", hanja: "月下仙女", group: "관계", epithet: "달빛 선녀", archetype: "인연을 매는 사람", specialty: "썸과 연애에서 말하지 않은 기대", topics: "혼자 기대한 일과 함께 정한 일 구별하기 · 애매한 표현이 두 사람에게 달리 들리는 지점 읽기", color: "#A896D4", price: 15900, released: true, quote: "약속 세 번을 혼자 잡았다면 데이트 기획사는 차렸네요. 공동대표도 출근해요?" },
  { id: "hongmae", name: "홍매파", hanja: "紅媒婆", group: "관계", epithet: "능란한 중년", archetype: "압도적인 언니", specialty: "동거·결혼의 생활 분담", topics: "돈·가사·가족 일정에서 보이지 않는 몫 찾기 · 금액 반반과 실제 부담 반반 비교하기", color: "#D98BA5", price: 19900, released: true, quote: "평생 같이 살자고? 그래, 이번 명절 설거지는 누가 한대? 평생보다 그날이 먼저 와." },
  { id: "yeondam", name: "연담", hanja: "戀曇", group: "관계", epithet: "다정한 청년", archetype: "상처 있는 미남", specialty: "재연락의 목적과 멈출 선", topics: "사과·안부·답을 얻고 싶은 마음 구별하기 · 상대가 이미 표현한 거리와 내 기대 대조하기", color: "#E5A0B8", price: 9900, released: true, quote: "마지막 문자에 마침표가 찍혔는데, 혼자 다음 회차를 쓰고 있진 않아요?" },
  { id: "hwagyeong", name: "화경", hanja: "和鏡", group: "관계", epithet: "거울 미인", archetype: "편들지 않는 판관", specialty: "다툼 뒤 달라져야 할 행동", topics: "다툰 뒤 한 말과 다음번 행동 대조하기 · 같은 사과가 반복되는 약속의 빈틈 찾기", color: "#DCC0D0", price: 15900, released: true, quote: "서운한 건 증거가 됩니다. 내가 서운했다는 증거요. 상대가 일부러 그랬다는 증거까지는 아닙니다." },
  { id: "haengsu", name: "상단 행수", hanja: "商團行首", group: "맥락", epithet: "장사꾼", archetype: "우아한 귀공자", specialty: "일한 만큼 남는 돈과 거래 조건", topics: "받는 대가에서 시간·비용·뒷일 분리하기 · 추가 수정이나 유지비가 수지를 바꾸는 조건 찾기", color: "#C4A87F", price: 12900, released: true, quote: "매출 자랑은 잔칫상에서 하시오. 장부에는 설거지한 사람 품삯도 올라가오." },
  { id: "hunjang", name: "훈장", hanja: "訓長", group: "맥락", epithet: "엄한 스승", archetype: "엄격한 연상", specialty: "공부를 더 할 때와 평가받을 때", topics: "실력의 빈칸과 제출을 미루는 이유 구별하기 · 지금 내놓을 수 있는 최소 결과물 고르기", color: "#A9B3C4", price: 12900, released: true, quote: "형광펜 뚜껑은 닳았는데 답안지는 왜 이렇게 깨끗한가?" },
  { id: "yakcho", name: "약초의원", hanja: "藥草醫員", group: "맥락", epithet: "온화한 의원", archetype: "다정한 연상", specialty: "일이 끝나도 쉬지 못하는 생활 리듬", topics: "쉬는 시간에 다시 들어오는 요청 찾기 · 의무가 끝나는 시각과 실제로 손을 놓는 순간 비교하기", color: "#7FB08A", price: 9900, released: true, quote: "달력에 빈칸이 없는데 푹 쉬라는 소리만 백 번 들으면 잠이 생기오?" },
  { id: "ilgwan", name: "일관", hanja: "日官", group: "맥락", epithet: "천문관", archetype: "무심한 미남", specialty: "계약·이사·실행 전 시기 점검", topics: "현재와 다음 대운에서 확인할 조건 나누기 · 지금 진행할 때와 미룰 때 남는 불확실성 비교하기", color: "#7FC4BC", price: 9900, released: true, quote: "길일에 이삿짐차가 안 오면 별이 장롱을 들어 줍니까?" },
  { id: "nopa", name: "삼거리 노파", hanja: "三巨里", group: "정서", epithet: "노파", archetype: "원조 걸크러쉬", specialty: "계속할 이유와 떠날 때의 대가", topics: "처음 이 길을 택한 이유가 아직 남았는지 보기 · 이미 들인 수고와 앞으로 들일 수고 나누기", color: "#B5ABBE", price: 9900, released: true, quote: "그냥 두겠다고? 그냥에도 월세가 붙어. 이번 달엔 뭘로 냈니?" },
  { id: "dongja", name: "청동자", hanja: "靑童子", group: "정서", epithet: "동자", archetype: "청량한 소년", specialty: "오늘 시험해 볼 작은 첫걸음", topics: "망설이는 선택에서 되돌릴 수 있는 부분 찾기 · 오늘 감당할 시간과 도움 안에서 작은 시도 설계하기", color: "#7FC4BC", price: 0, released: true, quote: "계획표에 색칠한 시간도 연습에 쳐주면 벌써 선수겠어요. 오늘 첫 판은 했어요?" },
];

export const LENS_BY_ID: Record<string, LensInfo> =
  Object.fromEntries(LENSES.map((l) => [l.id, l]));

export const DEFAULT_LENS = "pungun";

/*
 * ══════════════════════════════════════════════════════════
 * 호칭 — 이 사람이 손님을 뭐라 부르는가
 * ══════════════════════════════════════════════════════════
 *
 * ★ 왜 화면에도 있어야 하나
 *
 *   서버가 짓는 글은 `voice.address` 가 캐릭터마다 호칭을 갈아
 *   끼웁니다. 그런데 **화면에 박아 넣은 대사**는 안 거칩니다.
 *   그래서 캐릭터 자리(`<Say lens={...}>`)에 「그대」라고 적으면
 *   자네라 부르는 훈장도, 손님이라 부르는 행수도, 아저씨라 부르는
 *   청동자도 전부 「그대」라고 말합니다.
 *
 *   스무 명 중 「그대」를 쓰는 사람은 셋뿐입니다. 나머지 열일곱은
 *   틀린 말을 하게 됩니다 — 훅에서 이미 한 번 겪은 자리입니다
 *   (CLAUDE.md 「훅을 voice 없이 내보내기」).
 *
 * ★ seed/lens_view.json 과 같아야 합니다.
 *   `tests/test_lens_sources_agree.py` 가 지킵니다.
 */
type Address = { you: string; you_else?: string; you_m?: string; you_f?: string };

export const ADDRESS: Record<string, Address> = {
  pungun: { you: "그대" },
  baegun: { you: "당신" },
  cheongam: { you: "자네" },
  sigye: { you: "이름", you_else: "자네" },
  eunbyeol: { you: "당신" },
  jeokhyeol: { you: "너" },
  monghwa: { you: "이름", you_else: "너" },
  seoyeok: { you: "손님" },
  paeseon: { you: "이름", you_else: "자네" },
  myeonsang: { you: "그쪽" },
  wolha: { you: "이름", you_else: "자네" },
  hongmae: { you: "그쪽" },
  yeondam: { you: "당신" },
  hwagyeong: { you: "그대" },
  haengsu: { you: "손님" },
  hunjang: { you: "이름", you_else: "너" },
  yakcho: { you: "그대" },
  ilgwan: { you: "그쪽" },
  nopa: { you: "자네" },
  dongja: { you: "성별", you_else: "그쪽", you_m: "아저씨", you_f: "아주머니" },
};

/**
 * 이 사람이 손님을 부르는 말. `engine/lens.you_of` 와 같은 규칙입니다.
 *
 * ★ 모르면 지어내지 않습니다 — 이름을 안 적었으면 그 캐릭터의
 *   대신 부르는 말로 물러서오. 성별을 모를 때도 마찬가지입니다.
 */
export function youOf(lensId?: string | null, name = "",
                      sex?: "M" | "F" | null): string {
  const a = ADDRESS[lensId ?? ""] ?? ADDRESS[DEFAULT_LENS];
  if (a.you === "이름") return name.trim() || a.you_else || "이용자";
  if (a.you === "성별") {
    if (sex !== "M" && sex !== "F") return a.you_else || "이용자";
    return (sex === "M" ? a.you_m : a.you_f) || a.you_else || "이용자";
  }
  return a.you;
}
