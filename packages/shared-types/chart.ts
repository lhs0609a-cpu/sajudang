/**
 * Pydantic(services/api/schemas) ↔ TS 공용 타입.
 * 스키마를 고치면 양쪽을 함께 고친다. (자동 생성은 T3 에서 검토)
 */
export type Sex = "M" | "F";
export type Strength = "신강" | "중화" | "신약";
export type Flow = "비겁" | "식상" | "재성" | "관성" | "인성";
export type Element = "목" | "화" | "토" | "금" | "수";

export interface ChartRequest {
  year: number;
  month: number;
  day: number;
  hour: number | null;
  minute: number | null;
  hour_known: boolean;
  sex: Sex;
  birth_city: string;
}

export interface Pillar {
  gan: string;
  ji: string;
  label: string;
  gz: string;
}

export interface Daeun {
  index: number;
  gz: string;
  gan: string;
  ji: string;
  start_age: number;
  ten_god: string;
}

export interface Correction {
  std_label: string;
  std_deg: number;
  dst: boolean;
  city: string;
  lon: number;
  lon_min: number;
  before: string;
  after: string;
  day_shift: number;
  zi_policy: string;
  jieqi_basis: string;
  jieqi_name: string;
  jieqi_at_kst: string;
  hour_used: boolean;
  boundary_note: string | null;
}

/** 명식에서 성립한 신살 하나 */
export interface SinsalHit {
  key: string;
  name: string;
  hanja: string;
  kind: "길신" | "살" | "특수";
  at: string[];      // 앉은 기둥
  target: string;    // 어느 지지에서 성립했는가
}

/** 길신이 앉은 자리를 궁위로 읽은 것 — 누가 돕는가 */
export interface Helper {
  sinsal: string;
  hanja: string;
  pillar: string;
  ji: string;
  who: string;
  age: string;
  kind: string;
  ten_god_group: string;
}

/** 년주 = 조상 자리 */
export interface Ancestor {
  pillar: string;
  gan_ten_god: string;
  ji_ten_god: string;
  elements: string[];
  yongsin: string;
  supports_yongsin: boolean;
  stance: "돕는 쪽" | "짐이 되는 쪽" | "크게 관여하지 않는 쪽";
  good_sinsal: string[];
  bad_sinsal: string[];
  inherited: string;
}

/** 네 기둥의 궁위 */
export interface Palace {
  pillar: string;
  gz: string | null;
  who: string;
  also: string;
  age: string;
  ten_god: string | null;
  unknown?: boolean;
}

export interface Features {
  pillars: Pillar[];          // 시각 미상이면 3개
  day_gan: string;
  day_ji: string;
  hour_known: boolean;
  sex: Sex;
  saju_year: number;
  elements: Record<Element, number>;
  strength: Strength;
  strength_score: number;
  deuk_ryeong: boolean;
  deuk_ji: boolean;
  yongsin: Element;
  ten_gods: Record<string, number>;
  top_ten_god: string;
  /** 주도 십신이 동률이었는가. 43%가 동률 — 단정해서 쓰지 말 것. */
  top_ten_god_tied: boolean;
  gwan: number;
  jae: number;
  sik: number;
  bi: number;
  inn: number;
  strong_el: Element;
  weak_el: Element;
  /** 최약 오행이 동률이면 전부. 화면에서는 둘 다 말해야 정직하다. */
  weak_els: Element[];
  gap: number;
  flow: Flow;
  flow_el: Element;
  age: number;
  /** 대운 순행 여부. 화면에서 방향을 적을 때 이 값을 쓸 것. */
  forward: boolean;
  daeun: Daeun[];
  daeun_now: number;
  /** 첫 대운에 들어갔는가. false 면 '지금 그 대운' 이라고 말하면 안 된다. */
  daeun_started: boolean;
  daeun_ten_god: string;
  daeun_start: number;
  ilji_chung: boolean;
  ilji_hap: string[];

  /* ── 신살 · 궁위 (docs/14) ── */
  sinsal: SinsalHit[];
  gongmang: string;
  helpers: Helper[];
  ancestor: Ancestor;
  palaces: Palace[];

  correction: Correction;
  sun_signs?: string[];
}

/**
 * 희소도 — 이 배치가 인구에서 몇 명인가.
 *
 * ★ **센 값**입니다. 표는 4만 명을 세어 만듭니다(tools/make_rarity.py).
 *   지어낸 숫자가 아니라 그래서 낼 수 있습니다.
 *
 * ★ 표가 없거나 낡았으면 서버가 아무것도 안 보냅니다(null). 화면은
 *   그 자리를 조용히 접습니다 — 없는 숫자를 지어내지 않습니다.
 */
export interface Rarity {
  words: string;          // "1만 명에 165명"
  band: string;           // 흔함 · 드묾 …
  per10k: number;
  ilju: string | null;    // 일주만 따로
  ilju_gz: string | null; // 庚戌
  ilju_per10k: number | null;
}

/**
 * 다른 만세력과 갈릴 수 있는 자리.
 *
 * ★ 백 명 중 넷다섯이 걸립니다 (tools/divergence.py).
 *   갈리는 까닭은 **계산이 아니라 선택**입니다 — 조자시로 볼지
 *   야자시로 볼지, 절입을 진태양시와 견줄지 표준시와 견줄지.
 *   둘 다 명리에서 쓰는 정식 유파라 어느 쪽도 상대를 못 이깁니다.
 *
 * ★ 발견당하면 「틀린 집」이 되고, 먼저 말하면 「아는 집」이 됩니다.
 *   같은 사실인데 순서가 다릅니다. 그래서 저쪽 답까지 같이 냅니다 —
 *   감추면 숨긴 것이 됩니다.
 */
export interface DivergenceCase {
  why: string;      // 밤 11시 이후에 나셨소
  ours: string;     // 조자시 — 다음 날로 넘겨 보오
  theirs: string;   // 야자시 — 그날로 두고 보는 집이 있소
  moved: string[];  // 일주 · 시주
  mine: string;     // 癸酉 癸亥 辛亥 戊子
  alt: string;      // 癸酉 癸亥 庚戌 丙子
}

export interface ChartResponse {
  chart_id: string;
  features: Features;
  cached: boolean;
  rarity?: Rarity | null;
  divergence?: { cases: DivergenceCase[] } | null;
}

/* ── 훅 ─────────────────────────────────────────────────── */
export interface HookSegment {
  response_kind?: "continue" | "experience";
  reader_html?: string | null;
  stage: string;              // "0" | "1" | "2" | "2.5" | "3"
  label: string;
  source: string | null;
  /**
   * 근거를 본문 **아래**에 둘 것인가. 0단(찌르기)만 참이다.
   *
   * ★ 0단에 근거가 아예 없었습니다. 손님이 이 집에서 처음 읽는 문장이
   *   하필 근거 없는 문장이라, "근거 대는 집" 이라는 자리가 가장 센
   *   첫 문장에서 사라졌습니다. 그렇다고 근거를 찌르기 **위**에 놓으면
   *   첫 문장이 강의가 됩니다. 그래서 자리만 아래로 옮깁니다.
   */
  source_below: boolean;
  html: string;               // 서버가 렌더한 HTML. 원문은 서버에만 있다.
  question: string;
  yes: string;
  no: string;
  statement_id: string;       // 응답 기록의 단위
}

export interface HookResponse {
  chart_id: string;
  segments: HookSegment[];
  cached: boolean;
}

/* ── 리포트 ─────────────────────────────────────────────── */
export interface ReportCut {
  /** 셈으로 지은 풀이(engine/insight)의 장 */
  insight?: boolean;
  reader_html?: string;
  reader_title?: string;
  reader_summary?: string;
  reader_evidence?: string;
  reader_scene?: string;
  reader_scene_source?: 'example' | 'answers' | 'feedback';
  reader_mechanism?: string;
  id: string;
  title: string;
  source: string;
  html: string;
  statement_id: string | null;
  /**
   * 접는 자리 (engine/report.fold_of · 2026-09-11).
   *   null/없음  본문 — 이 사람을 말하는 핵심 (한 줄 · 앞뒤 · 답 · 장면 · 때 · 처방)
   *   "lens"    그 캐릭터의 눈 — 관점 컷 · 캐릭터가 받은 추가 입력
   *   "ledger"  셈 장부 — 명식 · 신살 · 희소도 · 대운 맵 · 용어 …
   * 지우는 것이 아니라 접는 것입니다. 펼치면 다 있습니다.
   */
  fold?: "lens" | "ledger" | null;
}

/**
 * 잠긴 컷은 본문(html)이 오지 않는다. 제목·근거·**첫 줄**만 온다.
 *
 * ★ 전에는 화면이 `가가가가 가가가가가 가가가` 를 그렸습니다.
 *   자리표시 문자열이 그대로 배포된 것입니다. 궁금증은 구체적일 때만
 *   생깁니다 — 무엇을 놓치는지 모르면 아쉽지도 않습니다.
 *   이제 서버가 첫 문장을 **잘라서** 내려보냅니다 (engine/report._teaser).
 */
export interface LockedCut {
  included_in_subscription?: boolean;
  reader_question?: string;
  reader_deliverable?: string;
  reader_title?: string;
  reader_teaser?: string;
  id: string;
  title: string;
  source: string;
  /** 첫 줄. 본문의 40%를 넘지 않는다. 없을 수도 있다. */
  teaser: string | null;
  /** 이 컷의 실제 분량(글자). '컷' 은 손님의 말이 아니다. */
  chars: number;
  need_tier: "one" | "all";
  /**
   * 그 목패의 **이름**. 서버가 실어 보낸다.
   *
   * ★ 화면이 need_tier 를 보고 이름을 제 손으로 지어냈습니다.
   *   `all` 이 "여덟 글자 전부" 에서 "스무 사람 전부" 로 바뀌었는데
   *   페이월만 옛 이름을 불러서, 같은 상품을 두 화면이 다른 이름으로
   *   부르고 있었습니다. 이름도 한 벌입니다 (payments.TIER_NAME).
   */
  need_tier_name: string;
}

export interface LensPublic {
  id: string;
  name: string;
  hanja: string | null;
  group: string | null;
  archetype: string | null;
  /** 무엇을 잘 보는 사람인가 (진열대·릴레이 카드에 붙습니다) */
  specialty?: string | null;
  call: string | null;
  price: number | null;
  released: boolean;
}

/** 궁금한 네 자리 한 줄. 본문은 안 옵니다 — 앞머리와 **길이**뿐입니다. */
export interface WantRow {
  reader_fact?: string;
  reader_head?: string;
  /** 재물 · 사랑 · 운명 · 사람 */
  want: string;
  /**
   * 물으신 자리에 답하는 행인가 — 화면은 **이것만** 봅니다.
   *
   * ★ 고민 → 자리 이름 표를 화면이 들고 있다가, 부동산·몸이 빠져 그 두
   *   고민에서 이 자리가 통째로 안 떴습니다 (2026-09-25). 표는 서버
   *   한 자리에 있습니다 — `engine/peek.WANT_OF`.
   */
  primary: boolean;
  /** 여는 사실. 그 사람의 여덟 글자에서 센 것이라 대 볼 수 있습니다. */
  fact: string;
  /** 무엇을 묻는가. */
  ask: string;
  /** 답의 앞머리 — 진짜 글입니다. */
  head: string;
  /** 가린 글자 수. 글자 자체는 안 옵니다. */
  mask: number;
  /** 근거 줄 — 가리지 않습니다. */
  source: string | null;
  /** 그 자리 전체 길이. */
  chars: number;
}

export interface PaidSignature {
  title:string;gift:string;loop:string;turn:string;application:string;placement:string;
  exception:string;alternative:string;pair:string[];pair_labels:string[];mode:string;
  evidence_ids:string[];ties:string[];basis:string;scope:string;proofs:{group:string;text:string}[];
}
export interface DecisionWorkbench {
  signature?:PaidSignature|null;
  reading?:{domain:string;title:string;meaning:string;link:string;check:string;
    sections:{id:string;title:string;text:string;evidence_ids:string[]}[];
    placements:{label:string;group:string;text:string;evidence_id:string}[];evidence_ids:string[]};
  id:string;version:number;question:string;headline:string;interpretation:string;priority:string;
  first_check:string;context_reason:string;scope:string;record:string;
  evidence:{label:string;text:string;evidence_id:string}[];
  questions:{id:string;text:string}[];
  outcomes:Record<string,{title:string;action:string;cost:string;switch:string;say:string}>;
  rules:{when:Record<string,string>;outcome:string}[];
}

export interface ReportResponse {
  /** 어느 엔진이 지었는가 — "insight-v1" 이면 셈으로 지은 풀이 */
  engine?: string;
  /** 무료 본문에서 맛보기 상자를 세울 컷 */
  inline_after?: string | null;
  self_response_applied?: boolean;
  decision_workbench?: DecisionWorkbench | null;
  free_workbench?: DecisionWorkbench | null;
  free_journey?: {
    version: string; conclusion: string; case_title: string; resting: boolean;
    characters: {lens_id: string; name: string; question: string; reason: string}[];
    timing_question: string;
    paid: {chapter_id: string; question: string; free_answer?: string; next_reason?: string; answer_points?: string[]} | null;
  } | null;
  reading_basis?: {version:string;title:string;birth:string;timing:string;answers:string[];scope:string;
    perspective?:string;evidence?:string;input_answers?:{slot:number;question:string;label:string}[];
    limitations?:string[];role_evidence?:string[];action_source?:string} | null;
  editorial?: { id:string;version:number;title:string;perspective:string;observation:string;question:string;scene:string;action:string;boundary:string;source_kind:string } | null;
  practice?: { id: string; version: number; source_kind: string; source: string; title: string; scene: string; action: string; steps?: string[]; focus?: string; example?: string; decision?: string; trap?: string; review?: string; mbti?: string; specialist_name?: string; specialist_axis?: string; case_summary?: string; specialist_verdict?: string; specialist_action?: string; specialist_close?: string } | null;
  report_id: string;
  chart_id: string;
  lens: LensPublic;
  tier: string;
  concern: string;
  cuts: ReportCut[];
  locked: LockedCut[];
  /**
   * 사람들이 제일 궁금해하는 네 자리 — 재물 · 사랑 · 운명 · 사람.
   *
   * ★ 무료 구간이 끝나는 자리는 안 편 것을 **목차로** 부르고 있었습니다 —
   *   「4 · 지금 어디에」 「5 · 필요한 것」 「6 · 대운 맵」. 손님이 궁금한
   *   말이 아닙니다. 여는 사실(`fact`)은 그 사람의 여덟 글자에서 **센 것**
   *   이고, 답은 `head` 까지만 진짜로 오고 나머지는 `mask` **길이만**
   *   옵니다. 흐린 게 아니라 여기 없습니다.
   */
  wants: WantRow[];
  /** 캐릭터의 여는 말·닫는 말. 렌더된 HTML 입니다. */
  opening: string | null;
  closing: string | null;
  /** 이 캐릭터가 더 받아야 하는 추가 입력. 없으면 null.
   *  partner / context / blood / image / cards */
  needs_input: string | null;
  /**
   * 물으신 자리가 묻는 것 — 캐릭터 몫과 **다른 자리**입니다.
   *
   * ★ 문장 원문은 안 내려옵니다. 물음과 고를 것만 옵니다.
   *   답은 `extras.topic = {choice, choice2?}` 로 실어 보내고,
   *   서버는 계산하고 버립니다. (engine/topic.py · docs/20)
   */
  asks: {
    id: string;
    title: string;
    q: string;
    options: { id: string; label: string }[];
    q2?: string;
    options2?: { id: string; label: string }[];
  } | null;
  /**
   * 리포트 앞에 묻는 행동 물음 여섯 — 답했으면 null. (engine/probe.py)
   *
   * ★ 물음과 보기만 옵니다. 여덟 글자가 어느 쪽을 가리키는지(판정 규칙)는
   *   안 내려옵니다 — 분기표입니다. 답은 `extras.probe = {answers:{…}}`
   *   로 실어 보내고, 서버는 계산하고 버립니다.
   */
  probes?: {
    id: string;
    title: string;
    why: string;
    items: { id: string; q: string; options: { id: string; label: string }[] }[];
  } | null;
  /** 받은 추가 입력이 틀렸을 때 그 사유. 그 컷만 빠지고 리포트는 나옵니다. */
  extra_error: string | null;
  /**
   * 이 자리에서 값을 권해도 되는가.
   *
   * ★ 청동자는 값이 없는 캐릭터이고, 무거운 리포트 뒤에 강제로 붙는
   *   **안전망**입니다 (relay.FALLBACK_LENS). 그런데 그 자리에 잠긴 컷이
   *   여섯 서 있고 「이 자리 하나」 목패는 값이 없어 안 떠서, 살 수 있는
   *   것이 달삯뿐이었습니다. 방금 무거운 것을 읽고 온 사람에게요.
   *   거짓이면 페이월도, 목패로 가는 버튼도 그리지 않습니다.
   */
  sells: boolean;
}

/* ── 릴레이 ─────────────────────────────────────────────── */
/**
 * ★ rule_id · priority · reach · score 는 **내려오지 않습니다.**
 *   근거(reason)는 그 사람의 명식이라 보여야 하지만, 어떤 규칙이 몇 점으로
 *   이겼는지는 우리 분기표입니다. 새면 규칙을 역산할 수 있습니다.
 *   (services/api/engine/relay.py · PUBLIC_FIELDS)
 */
export interface RelayPick {
  lens_id: string;
  name: string;
  price: number | null;
  released: boolean;
  /** 화면에 그대로 그려도 되는 근거 한 줄. 문턱값은 들어 있지 않습니다. */
  reason: string;
  quote: string | null;
  /**
   * 이 사람이 **값을 치른 뒤에 더 묻는 것**. 없으면 바로 열립니다.
   *
   * ★ 목패에 미리 적습니다. 값은 적혀 있는데 「적을 것이 더 있다」 는
   *   말이 없어서, 손님이 값을 치르고 나서야 「상대의 날을 아시오?」 를
   *   만났습니다. 표시가와 청구가를 같게 두는 것과 같은 자리요.
   *
   * ★ 열쇳말(partner·blood)이 아니라 **손님의 말**로 옵니다.
   */
  asks: string | null;
}

export interface RelayBreaks {
  per_session_relay: number;
  per_day_purchase: number;
  reunion_cooldown_days: number;
  visit_warn_at: number;
}

export interface RelayResponse {
  recommend: RelayPick[];
  forced: string[];           // 정서 안전망 — 무료 캐릭터 강제
  blocked: boolean;           // 세션 릴레이 상한 도달
  block_reason: string | null;
  breaks: RelayBreaks;
}

/* ── 일진 ───────────────────────────────────────────────── */
export interface DailyResponse {
  reader_lines?: string[];
  date: string;
  gz: string;
  gan: string;
  ji: string;
  element: string;
  relation: string;
  score: number;
  /**
   * 이 점수가 무엇을 센 것인가.
   *
   * ★ 화면이 "적중률이 아니라 배치 점수요" 라고만 적고 있었습니다.
   *   부정만 하고 정의를 안 주면 손님에게 76은 아무 뜻도 없는 수입니다.
   *   여기는 근거 대는 집이니 방어가 아니라 셈법 공개로 처리합니다.
   */
  score_why: { k: string; v: number; t: string }[];
  score_says: string;
  /** 본문. lines 를 이어 붙인 것. */
  text: string;
  /** 본문을 줄 단위로. 관계 × 일간 × 신강약 × 계절 × 용신 을 곱한 결과라
   *  같은 날 다른 사람이 받는 문장이 서로 다릅니다. */
  lines: string[];
  notes: string[];
  source: string;
  /**
   * 「이게 무슨 말이오」 상자 — 이 일진에서 나온 어려운 말의 그림 한 줄.
   *
   * ★ 일진은 값 없이 매일 오는 자리라, 처음 오는 사람이 어려운 말을
   *   여기서 처음 만납니다. 그런데 풀이가 한 줄도 없었습니다 —
   *   「단단히 가르는 일간이라」 「신강 · 겨울생」 이 그대로 지나갔습니다.
   *   리포트 컷이 이미 쓰는 상자와 같은 것입니다.
   */
  terms_html: string;
  statement_id: string;
  free: boolean;
}

/* ── 분석지 ─────────────────────────────────────────────── */
export interface SummarySection {
  id: string;
  title: string;
  source: string;
  html: string;
}

export interface SinsalBrief {
  /** 의인화 그림을 찾는 열쇠 (lib/sinsalFigures.ts) */
  key: string;
  name: string;
  hanja: string;
  kind: "길신" | "살" | "특수";
  at: string[];
}

export interface Summary {
  name: string | null;
  lens: LensPublic;
  concern: string;
  day_gan: string;
  ilgan_name: string;
  element: Element;
  headline: string;
  /** 공유 카드에 박히는 핵심 3줄 */
  three_lines: string[];
  strength: Strength;
  flow: Flow;
  weak_el: Element;
  yongsin: Element;
  pillars: Pillar[];
  hour_known: boolean;
  sections: SummarySection[];
  sinsal: SinsalBrief[];
  /** 숨기면 "맞히는 집" 이 된다. 반드시 함께 보여줄 것. */
  caveats: string[];
}

/* ── 공유받은 것 ────────────────────────────────────────── */
export interface Shared {
  reveal: "full" | "light" | "sentence";
  card_label?: string;
  card_version?: string;
  prompt?: string;
  from_name: string | null;
  name: string | null;
  created_at: string;
  views: number;
  day_gan: string;
  ilgan_name: string;
  element: Element;
  headline: string;
  three_lines: string[];
  strength: Strength;
  flow: Flow;
  weak_el: Element;
  yongsin: Element;
  lens: LensPublic;
  caveats: string[];
  /** reveal="full" 일 때만 온다 */
  pillars?: Pillar[];
  hour_known?: boolean;
  sinsal?: SinsalBrief[];
  sections?: SummarySection[];
}
