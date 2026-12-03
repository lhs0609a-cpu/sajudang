import Link from "next/link";
import Shell from "@/components/Shell";
import CompanionCat from "@/components/CompanionCat";

export default function NotFound(){
  return <Shell title="페이지를 찾을 수 없어요"><header className="editorial-heading salon-recovery"><h1>페이지를 찾을 수 없어요</h1><p>주소가 바뀌었거나 더는 열 수 없는 페이지요.<br/>첫 화면에서 다시 시작해 주세요.</p></header><Link className="btn mt" href="/?step=a1">첫 화면으로</Link></Shell>;
}
