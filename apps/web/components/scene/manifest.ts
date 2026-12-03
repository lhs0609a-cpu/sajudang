/**
 * 장면 에셋 24종 — docs/10_에셋제작_발주서.md §3
 *
 * 현재 0/24. 에셋이 들어오면 /public/scene/{id}/ 에 넣으면
 * Scene 컴포넌트가 자동으로 그걸 씁니다. 코드 수정 불필요.
 *
 *   public/scene/{id}/clip.webm   VP9
 *   public/scene/{id}/clip.mp4    H.264
 *   public/scene/{id}/poster.jpg  정지컷 (reduced-motion 대체본)
 */
export type Preset = "Static" | "Dolly In" | "Dolly Right";
export type Ratio = "9:16" | "16:9" | "3:4" | "1:1";

/**
 * 입력·결제 화면 통합으로 사용을 멈춘 장면. 관리자 에셋 목록과 원본은 보존한다.
 *
 * ★ `desk` 를 다시 씁니다 (2026-09-19) — d0 무료 6단.
 *
 *   통합으로 d0·d1·d2 세 화면에서 장면이 한꺼번에 빠졌습니다. 그런데
 *   d0 은 손님이 **가장 오래 머무는 화면**입니다 (1만 명 시늉 1,766초).
 *   conversion.css 가 그 자리를 180px 로 아직 잡아 두고 있어, 자리는
 *   있고 그림만 빠진 꼴이었습니다.
 *
 *   d1(어디까지)에는 **안 되돌립니다.** 거기는 머리글이 이미 폰 한
 *   화면을 채워 목패가 1,168px 에서 시작하던 자리요 — 위에 장면을
 *   얹으면 값이 더 아래로 밀립니다. 이탈 1위 화면에서 그건 손해요.
 */
export const ARCHIVED_SCENES = ["altar", "coin", "door", "fork", "ink", "mirror", "room", "tray", "tea"] as const;

/**
 * 일간 색을 입히는 방식. (docs/10 §4)
 *
 *   recolor  무채색으로 발주한 클립. 흑백으로 깔고 --c 를 통째로 덧칠한다.
 *            색이 전부 앱에서 나오므로 발주가 안 된 장면의 기본값이다.
 *   grade    **컬러로 온 클립.** 원래 색을 그대로 두고 --c 를 옅게만 얹는다.
 *
 * ★ 컬러 에셋에 recolor 를 걸면 안 됩니다. grayscale(1) 이 원본 색을
 *   통째로 버립니다. 대문이 실제로 이 사고를 냈습니다 — 능소화 분홍,
 *   등불 주황, 반딧불이 전부 사라지고 보라 단색으로 나왔습니다.
 *   에셋이 들어오면 그 클립이 무채색인지 보고 이 값을 정하세요.
 */
export type TintMode = "recolor" | "grade";

/**
 * 이 장면이 내는 **소리의 결**. 파일은 `/audio/bgm/{결}.mp3`.
 *
 * ★ 왜 장면마다가 아니라 자리마다인가 (2026-09-07)
 *
 *   장면은 스물여섯인데 결은 여섯입니다. 소리는 그림과 달라서, 같은
 *   방에서 찍은 다른 컷은 **같은 방 소리**가 나야 맞습니다. 컷마다
 *   소리를 갈면 손님은 한 화면에서 다음 화면으로 넘어갈 때마다 방을
 *   옮겨 다니는 것처럼 듣습니다 — 그건 장면이 아니라 효과음입니다.
 *
 *   결은 `tools/make_ambience.py` 가 짓습니다. 돌 때 안 끊기도록
 *   **주기가 딱 맞게** 짓고, 화면은 그걸 샘플 단위로 돌립니다
 *   (`lib/sound.ts`).
 *
 *     hall     대청 — 넓은 나무 방, 먼 삐걱임
 *     study    서재 — 종이 바스락, 붓, 아주 가까운 방
 *     outside  바깥 — 바람이 불었다 잦아들고, 먼 풀벌레
 *     altar    제단 — 낮은 울림과 이따금 종
 *     tray     상   — 사기 달그락, 물, 가까운 방
 *     card     문양 — 결만 남은 반짝임 (거의 무음)
 */
export type Bed = "hall" | "study" | "outside" | "altar" | "tray" | "card";

export interface SceneSpec {
  id: string;
  name: string;
  preset: Preset;
  ratio: Ratio;
  seconds: number;
  loop: boolean;
  /**
   * 이 장면이 내는 소리. **빠뜨리면 그 화면만 조용합니다** —
   * `tests/test_ambience.py` 가 빈 자리를 잡습니다.
   */
  bed: Bed;
  /** 일간 색을 입히는 장면. 방식은 TintMode 주석 참고. (docs/10 §4) */
  tint?: TintMode;
  /** 계절에 따라 하늘·꽃이 바뀌는 장면 */
  seasonal?: boolean;
  /**
   * ★ 어디를 보여 줄 것인가 (CSS object-position).
   *
   *   들어오는 영상은 **전부 9:16 세로**입니다(2026-09-01 부터). 그런데
   *   글 위에 얹는 장면은 16:9 띠로 보여 줍니다 — 세로를 그대로 흘리면
   *   폭의 178% 높이가 되어 아래 버튼이 화면 밖으로 밀립니다. a5 의
   *   고민 여섯 칸이 그렇게 묻혔습니다.
   *
   *   그래서 `ratio` 는 **보여 주는 상자**이고, 남는 데는 잘립니다.
   *   가운데가 답이 아닌 장면만 여기에 적습니다.
   */
  focus?: string;
  /**
   * ★ 보여 주는 상자 (ratio 와 다른 뜻).
   *
   *   `ratio` 는 **그림을 어떤 비율로 그리는가**(발주서 §3)이고,
   *   `box` 는 **화면에서 어느 비율로 보여 주는가**입니다. 원본이 전부
   *   9:16 이 되면서 둘이 갈렸습니다.
   *
   *   글 위에 얹는 장면의 기본은 4:3 입니다. 왜 4:3 인가 —
   *
   *     9:16 그대로   폭의 178% 높이. 440px 화면에서 782px.
   *                   a5 의 고민 여섯 칸이 통째로 화면 밖으로 밀립니다.
   *     16:9 띠       248px. 안전하지만 세로의 32%만 보입니다.
   *     4:3           330px. 세로의 42%가 보이고 버튼이 아직 위에 옵니다.
   *
   *   더 키우려면 여기서 올립니다. 올릴 때는 그 화면의 버튼이 첫 화면에
   *   남는지 눈으로 보세요 — 묻히면 값을 잃습니다.
   */
  box?: Ratio;
}

export const SCENES: SceneSpec[] = [
  { id: "gate", name: "대문 · 사계", preset: "Dolly In", ratio: "9:16", seconds: 5, bed: "outside", loop: true, tint: "grade", seasonal: true },
  /*
   * ★ 되살렸습니다 (2026-09-04).
   *
   *   「아무 화면도 안 부르니 발주 목록에서 뺀다」고 적어 두고,
   *   쓸 자리가 생기면 되살리라고 남겨 두었던 줄입니다. 그 자리가
   *   생겼습니다 — 엿보기(d1b) 「무엇이 열리는가」. 문이 열리며 빛이
   *   새어 나오는데 안은 아직 안 보이는 그림이라, 이 화면의 뜻과
   *   같습니다. 명령어는 그때 적어 둔 것이 그대로 있습니다.
   */
  // ★ 「열리는 문」이었습니다 (2026-09-06). d1b 의 글은 「도령이 접힌
  //   자리에 손을 얹었다. 아직 펴지는 않았다.」인데 그림은 문이 열리고
  //   있었습니다 — 손도 없고 접힌 데도 없습니다. 글을 따라 그림을
  //   고쳤습니다. 폴더 이름(door)은 그대로 둡니다.
  { id: "door", name: "접힌 자리 · 얹은 손", preset: "Static", ratio: "9:16", seconds: 3, bed: "study", loop: true },
  { id: "desk", name: "붓·벼루·빈 종이", preset: "Static", ratio: "16:9", seconds: 3, bed: "study", loop: true },
  { id: "ink", name: "먹이 번지는 종이", preset: "Static", ratio: "9:16", seconds: 5, bed: "study", loop: true },
  { id: "room", name: "실내·병풍·주렴", preset: "Static", ratio: "9:16", seconds: 5, bed: "hall", loop: true },
  /*
   * ★ a4b 「성향 4글자」 몫. 이 화면은 발주서(docs/10)가 쓰인 뒤에
   *   붙어서 제 장면이 없었고, a3 의 「먹이 번지는 종이」를 그대로
   *   갖다 쓰고 있었습니다. 두 화면이 잇달아 나오는데 그림이 같으면
   *   손님은 화면이 안 넘어간 줄 압니다.
   *
   *   이 화면이 하는 일은 **넉 자와 여덟 글자를 맞대 보는 것**입니다.
   *   (셈에는 안 들어가고 어긋난 자리를 찾는 데만 씁니다)
   */
  { id: "mirror", name: "맞대어 보는 자리", preset: "Static", ratio: "9:16", seconds: 5, bed: "study", loop: true },
  { id: "fork", name: "갈림길", preset: "Static", ratio: "16:9", seconds: 3, bed: "outside", loop: true, focus: "50% 55%" },
  { id: "altar", name: "계산한 사주 받침", preset: "Static", ratio: "9:16", seconds: 5, bed: "altar", loop: true, tint: "recolor" },
  { id: "facing", name: "마주앉은 자리", preset: "Static", ratio: "9:16", seconds: 5, bed: "hall", loop: true },
  { id: "shelf", name: "상담자 목록", preset: "Static", ratio: "16:9", seconds: 3, bed: "hall", loop: true },
  // ★ 16:9 로 적혀 있었는데 들어온 그림은 9:16 입니다 (2026-09-04).
  //   생성기가 세로로 내주고, 화면은 `box` 로 담아 씁니다. 선언이
  //   실물과 다르면 감사가 「비율이 틀렸다」고 짚습니다 — 실물을 따릅니다.
  { id: "hall", name: "상담자 20명", preset: "Dolly In", ratio: "9:16", seconds: 5, bed: "hall", loop: true },
  { id: "seat", name: "그 사람의 자리 · 앉은 뒷모습", preset: "Static", ratio: "3:4", seconds: 3, bed: "hall", loop: true, tint: "recolor" },
  // ★ 16:9 였습니다. 그런데 쓰는 자리 둘(리포트 표지 c1 · 분석지)이
  //   `.sceneart.hero` — aspect-ratio 9/16 + object-fit:cover 라
  //   **가로의 약 68%가 잘려 나갑니다.** 두루마리는 세로로 펼쳐지는
  //   물건이니 9:16 이 맞습니다. 아직 안 만든 에셋이라 지금이 고칠 때입니다.
  { id: "scroll", name: "펼쳐지는 두루마리", preset: "Static", ratio: "9:16", seconds: 3, bed: "study", loop: true },
  { id: "fold", name: "반쯤 접힌 두루마리", preset: "Static", ratio: "16:9", seconds: 2, bed: "study", loop: true },
  { id: "untie", name: "붉은 끈·개봉", preset: "Static", ratio: "1:1", seconds: 2, bed: "study", loop: true },
  // ★ c2 본문의 여는 줄은 「도령이 두루마리 끈을 풀었다. 종이가
  //   무릎까지 흘러내렸다.」인데 낡은 종이(oldpaper)를 깔고 있었습니다.
  //   두루마리도 끈도 무릎도 없는 그림이었습니다. 본문은 값을 치른
  //   사람이 가장 오래 보는 화면이라 제 장면을 줍니다.
  { id: "unbind", name: "끈을 풀다", preset: "Static", ratio: "9:16", seconds: 3, bed: "study", loop: true },
  { id: "handle", name: "문고리·그림자", preset: "Dolly In", ratio: "9:16", seconds: 3, bed: "outside", loop: true },
  { id: "roadmap", name: "대운 길", preset: "Dolly Right", ratio: "16:9", seconds: 4, bed: "outside", loop: true, tint: "recolor" },
  // ★ 1:1 이었습니다 (2026-09-06). 들어온 그림은 테두리까지 그린
  //   **세로 카드 한 장**이라 1:1 상자에서 위아래 44%가 잘려 네 귀의
  //   꽃무늬가 사라졌습니다. 상자를 9:16 으로 잡아 통째로 보이게
  //   합니다 — `box` 를 적으면 `.tall` 의 가장자리 페이드를 안 탑니다.
  //   카드 테두리는 흐려지면 안 됩니다.
  { id: "cardbg", name: "공유 카드 문양", preset: "Static", ratio: "9:16", seconds: 3, bed: "card", loop: true, tint: "recolor", box: "9:16" },
  // ★ 16:9 로 적혀 있었는데 들어온 그림은 9:16 입니다 (2026-09-07).
  //   2026-09-01 부터 원본이 전부 세로라, 적힌 값을 실물에 맞춥니다.
  //
  //   focus 를 내린 까닭 — 4:3 상자는 세로의 42%만 보입니다. 가운데로
  //   두면 **목패 셋이 아래로 잘려** 빈 상만 남습니다. 이 장면에서
  //   보여야 하는 것은 상이 아니라 그 위에 놓인 목패요. 66% 로 내리면
  //   상 위쪽 끝부터 꽃까지 다 들어옵니다.
  { id: "tray", name: "목패 늘어놓은 상", preset: "Static", ratio: "9:16", seconds: 5, bed: "tray", loop: true, focus: "50% 66%" },
  { id: "coin", name: "엽전", preset: "Static", ratio: "1:1", seconds: 2, bed: "tray", loop: true },
  { id: "tea", name: "다과상", preset: "Static", ratio: "16:9", seconds: 3, bed: "tray", loop: true },
  { id: "sealbook", name: "인장첩", preset: "Static", ratio: "3:4", seconds: 2, bed: "study", loop: true },
  // ★ 16:9 로 적혀 있었지만 실제로 들어온 그림은 9:16 입니다
  //   (2026-09-01 부터 원본이 전부 세로). 적힌 값을 그림에 맞춥니다.
  //
  //   focus 를 아래로 내린 이유 — 4:3 상자는 세로의 42%만 보입니다.
  //   가운데로 두면 **인장과 눌린 꽃이 둘 다 잘려 나가고** 줄만 그은
  //   빈 종이가 남습니다. 70% 로 내리면 인장·꽃·종이 아래 끝이 다
  //   들어옵니다. 인장은 이 집의 표라 잘리면 안 됩니다.
  { id: "oldpaper", name: "오래된 종이", preset: "Static", ratio: "9:16", seconds: 3, bed: "study", loop: true, focus: "50% 70%" },
  { id: "wall", name: "후기 벽", preset: "Static", ratio: "16:9", seconds: 3, bed: "hall", loop: true },
  { id: "banner", name: "등불 배너", preset: "Static", ratio: "16:9", seconds: 3, bed: "hall", loop: true },
];

export const SCENE_BY_ID: Record<string, SceneSpec> =
  Object.fromEntries(SCENES.map((s) => [s.id, s]));

export const RATIO_BOX: Record<Ratio, [number, number]> = {
  "9:16": [280, 498],
  "16:9": [400, 225],
  "3:4": [300, 400],
  "1:1": [320, 320],
};

/** 계절 팔레트 — docs/09 §5 */
export const SEASON_PALETTE = {
  spring: { ko: "봄 · 벚꽃", sky: "#221A3A", flower: "#F2B8CC", air: "나비" },
  summer: { ko: "여름 · 능소화", sky: "#1A1230", flower: "#E58BA5", air: "반딧불" },
  autumn: { ko: "가을 · 국화", sky: "#241A28", flower: "#E5C87A", air: "낙엽" },
  winter: { ko: "겨울 · 매화", sky: "#161632", flower: "#F2ECE4", air: "눈" },
} as const;
