import { COUNSELOR_GUIDES } from '@/lib/counselor-guide';

export default function CounselorGuide({lensId}: {lensId: string}) {
  const guide = COUNSELOR_GUIDES[lensId];
  return <dl className="counselor-guide">
    <div><dt>이런 분께 딱</dt><dd>{guide.fit}</dd></div>
    <div><dt>잘하는 상담</dt><dd>{guide.strength}</dd></div>
    <div><dt>상담 스타일</dt><dd>{guide.style}</dd></div>
    <div><dt>맞지 않는 상담</dt><dd>{guide.outside}</dd></div>
  </dl>;
}
