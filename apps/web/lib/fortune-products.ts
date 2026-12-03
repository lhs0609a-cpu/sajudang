export type FortuneProductId = "daeun_deep" | "annual_flow" | "monthly_calendar" | "sinsal_detail" | "compatibility" | "couple_compatibility" | "taekil";
export type FortuneProduct = { id: FortuneProductId; name: string; price: number; kind: "time" | "relationship" | "detail"; summary: string; requiresPartner?: boolean };
export const FORTUNE_PRODUCTS: FortuneProduct[] = [
 {id:"daeun_deep",name:"10년 단위 자세한 해석",price:9900,kind:"time",summary:"현재와 다음 10년의 사주 글자와 확인할 조건"},
 {id:"annual_flow",name:"해마다 달라지는 사주 해석",price:7900,kind:"time",summary:"앞으로 5년의 사주 글자와 확인할 조건"},
 {id:"monthly_calendar",name:"월별 사주 달력",price:5900,kind:"time",summary:"절기가 시작되는 날짜와 월별로 확인할 조건"},
 {id:"sinsal_detail",name:"특별한 글자 조합의 뜻",price:5900,kind:"detail",summary:"출생 글자 조합에 붙는 전통적인 이름과 그 뜻"},
 {id:"compatibility",name:"궁합 분석 1쌍",price:9900,kind:"relationship",summary:"두 사람의 출생 글자와 서로 확인할 약속",requiresPartner:true},
 {id:"couple_compatibility",name:"연인·부부 심층 궁합",price:14900,kind:"relationship",summary:"연락·생활비·시간을 서로 정하는 방법",requiresPartner:true},
 {id:"taekil",name:"날짜 후보 비교",price:7900,kind:"detail",summary:"입력한 날짜의 사주 글자와 실제로 확인할 조건"}
];
export const FORTUNE_BUNDLES = [
 {id:"time_bundle",name:"시간 흐름 패키지",price:19900,includes:["daeun_deep","annual_flow","monthly_calendar"] as FortuneProductId[]},
 {id:"relationship_bundle",name:"관계 패키지",price:19900,includes:["compatibility","couple_compatibility"] as FortuneProductId[]},
 {id:"all_bundle",name:"전체 분석 패키지",price:29900,includes:FORTUNE_PRODUCTS.map(p=>p.id)}
] as const;
export function fortuneProduct(id:string){return FORTUNE_PRODUCTS.find(p=>p.id===id)??null;}
