"use client";

import { useCallback, useEffect, useState } from 'react';
import { API_BASE } from '@/lib/api';

type Status = 'pass' | 'fail' | 'unmeasured';
type Score = { name: string; score: number | null; status: Status; metrics: Record<string, number | null>; unmeasured: string[]; route?: string };
type Page = Score & { dom_score: number | null; quality: Score[]; scope: string; dropout: Score[] };
type Data = {
  target: number; definition: string; page_definition: string; dropout: Score[]; quality: Score[]; pages: Page[];
  source_routes: string[]; counts: Record<Status, number>; measured_at: string | null; published_at: string | null;
  computed_at: string; revision: string | null; evidence_id: string | null; warning: string | null;
  overall_score: number | null;
  target_met: boolean; limitations: string; unmeasured: string[]; refresh_help: string; browser_criteria: string[];
};
const labels: Record<Status, string> = { pass: "검사 조건 통과", fail: '개선 필요', unmeasured: "아직 검사하지 않음" };
const point = (n: number | null | undefined) => n == null ? "아직 검사하지 않음" : `${n.toFixed(2)}점`;
const date = (s: string | null) => s ? new Date(s).toLocaleString('ko-KR') : '기록 없음';

function Evidence({ row }: { row: Score }) {
  return <details><summary>검사 근거 {Object.keys(row.metrics).length}개</summary>
    <ul>{Object.entries(row.metrics).map(([key, value]) => <li key={key}><code>{key}</code> · {point(value)}</li>)}</ul>
    {row.unmeasured.length > 0 && <p>누락된 검사가 있어 전체 검사 결과를 확정하지 않습니다.</p>}
  </details>;
}

export default function QualityDashboard({ accessKey, token }: { accessKey: string; token: string }) {
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const [tab, setTab] = useState<'dropout' | 'quality' | 'pages'>('dropout');
  const [filter, setFilter] = useState<'all' | Status>('all');
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState<string | null>(null);
  const load = useCallback(async (signal: AbortSignal) => {
    setBusy(true); setError('');
    try {
      const headers: Record<string, string> = {};
      if (accessKey) headers['x-funnel-key'] = accessKey;
      if (token) headers['x-admin-token'] = token;
      const response = await fetch(`${API_BASE}/v1/admin/quality`, { headers, signal, cache: 'no-store' });
      if (!response.ok) throw Error(response.status === 401 || response.status === 403 ? '관리자 인증을 확인해 주세요.' : '품질 점수를 불러오지 못했습니다. 다시 시도해 주세요.');
      const next: Data = await response.json();
      if (!signal.aborted) setData(next);
    } catch (e) { if (!signal.aborted) setError(e instanceof Error ? e.message : '조회 실패'); }
    finally { if (!signal.aborted) setBusy(false); }
  }, [accessKey, token]);
  useEffect(() => { setData(null); }, [accessKey, token]);
  useEffect(() => { const c = new AbortController(); void load(c.signal); return () => c.abort(); }, [load, refresh]);
  const rows = data ? data[tab].filter(r => (filter === 'all' || r.status === filter) && r.name.toLowerCase().includes(query.toLowerCase()))
    .slice().sort((a, b) => (a.score ?? -1) - (b.score ?? -1) || a.name.localeCompare(b.name)) : [];
  const detail = data?.pages.find(p => p.name === selected);
  return <section id="quality-dashboard" aria-labelledby="quality-title" className="quality-board">
    <div className="quality-heading"><div><h2 id="quality-title">자동 검사 결과와 아직 확인하지 못한 내용</h2><p>화면이 열리는지와 풀이가 고민에 맞는지는 따로 확인합니다. 검사 통과율은 풀이의 정확도 점수가 아닙니다.</p></div>
      <button type="button" disabled={busy} onClick={() => setRefresh(n => n + 1)}>{busy ? '불러오는 중…' : '저장된 검사 결과 다시 보기'}</button></div>
    {error && <p role="alert">{error}{data && ' 이전 조회 결과를 표시 중입니다.'}</p>}
    {!data && busy && <p role="status">검사 결과를 불러오고 있습니다.</p>}
    {data && <>
      {data.warning && <p role="status">{data.warning}</p>}
      <p><strong>종합 {point(data.overall_score)} · {data.target_met ? "정의된 자동 검사 검사 조건 통과" : "아직 검사하지 않음 또는 개선 필요 항목이 있습니다"}</strong></p>
      <p>발행된 검사 결과 기준 · 검사 시점 {date(data.measured_at)} · 현재 코드에 대한 재검사가 필요할 수 있습니다.</p>
      <p>{data.definition}</p><p>실제 이탈률은 아래 방문·방문부터 결제까지의 단계에서 확인합니다. 이 점수는 실제 고객 만족도나 10만 명 부하 시험 결과가 아닙니다.</p>
      <div className="quality-stats">{(['pass', 'fail', 'unmeasured'] as Status[]).map(s => <div key={s}><span>{labels[s]}</span><strong>{data.counts[s]}개</strong></div>)}<div><span>페이지 파일 / 화면 경로</span><strong>{data.source_routes.length} / {data.pages.length}</strong></div></div>
      <details><summary>측정 시점·점수 계산 방법·검사 범위</summary>
        <p>검사 시점: {date(data.measured_at)} · 결과 발행: {date(data.published_at)} · 점수 계산: {date(data.computed_at)}</p>
        <p>검사 시점·소스 버전이 기록되지 않은 과거 결과는 현재 코드의 검증 완료를 뜻하지 않습니다. 버전: {data.revision ?? '기록 없음'}</p>
        <p>{data.page_definition}</p><p>{data.refresh_help}</p><p>{data.limitations}</p>
        <p>DOM 검사: {data.browser_criteria.join(' · ')}</p>
        <p>별도 검증 필요: {data.unmeasured.join(' · ')}</p>
        <p className="quality-hash">결과 식별자: {data.evidence_id ?? '없음'}</p>
      </details>
      <div className="quality-tabs" aria-label="점검 목록">{([['dropout', `이용을 멈춘 화면 ${data.dropout.length}`], ['quality', `품질 요소 ${data.quality.length}`], ['pages', `모든 페이지 ${data.pages.length}`]] as const).map(([id, label]) => <button type="button" key={id} aria-pressed={tab === id} onClick={() => setTab(id)}>{label}</button>)}</div>
      <div className="quality-filters"><label>항목·경로 검색 <input value={query} onChange={e => setQuery(e.target.value)} placeholder="예: 결제, /pay" /></label>
        <label>상태 <select value={filter} onChange={e => setFilter(e.target.value as typeof filter)}><option value="all">전체</option>{Object.entries(labels).map(([s, label]) => <option key={s} value={s}>{label}</option>)}</select></label></div>
      <p aria-live="polite">{rows.length}개 · 아직 검사하지 않음, 낮은 점수 순</p>
      <div className="quality-scroll" role="region" aria-label="품질 점수표" tabIndex={0}><table><thead><tr><th scope="col">항목 / 페이지</th><th scope="col">점수</th><th scope="col">상태</th><th scope="col">근거 / 상세</th></tr></thead>
        <tbody>{rows.map(row => <tr key={row.name}><th scope="row">{row.name}{'route' in row && row.route && <small>{row.route}</small>}</th><td>{point(row.score)}</td><td>{labels[row.status]}</td><td>{tab === 'pages' ? <button type="button" aria-expanded={selected === row.name} onClick={() => setSelected(selected === row.name ? null : row.name)}>12개 요소 보기 · {row.name}</button> : <Evidence row={row} />}</td></tr>)}</tbody></table></div>
      {rows.length === 0 && <p>조건에 맞는 항목이 없습니다.</p>}
      {tab === 'pages' && detail && <div className="quality-detail"><h3>{detail.name} · 12개 요소</h3><p>{detail.scope} · DOM {point(detail.dom_score)}</p><p>{data.page_definition}</p>
        <div className="quality-scroll"><table><thead><tr><th>요소</th><th>점수</th><th>근거</th></tr></thead><tbody>{detail.quality.map(q => <tr key={q.name}><th scope="row">{q.name}</th><td>{point(q.score)}</td><td><Evidence row={q} /></td></tr>)}</tbody></table></div>
        <p>연결된 이용을 멈춘 화면: {detail.dropout.map(r => r.name).join(' · ') || '정의된 지점 없음'}</p></div>}
    </>}
    <style jsx>{`
      .quality-board{margin:24px 0;padding:20px;border:1px solid #b9c7ba;border-radius:12px;background:#fafbf8;min-width:0;color:#23372b}
      .quality-heading,.quality-filters,.quality-tabs{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.quality-heading{justify-content:space-between}
      .quality-board h2{margin:0}.quality-board p{line-height:1.65}.quality-board button,.quality-board select,.quality-board input{min-height:44px;max-width:100%;padding:8px 12px;border:1px solid #8a9b8d;border-radius:6px;background:white;color:#23372b;font:inherit}
      .quality-board button{cursor:pointer}.quality-board button:disabled{opacity:.6;cursor:wait}.quality-board button[aria-pressed=true]{background:#244b37;color:white}.quality-board :focus-visible{outline:3px solid #88701c;outline-offset:3px}
      .quality-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:20px 0}.quality-stats>div{background:#eaf0e7;padding:16px;border-radius:8px}.quality-stats strong,.quality-stats span{display:block}.quality-stats strong{font-size:24px;margin-top:6px}
      .quality-tabs{margin:20px 0}.quality-filters label{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.quality-scroll{overflow-x:auto;max-width:100%}.quality-scroll table{width:100%;border-collapse:collapse;min-width:560px;font-size:14px}.quality-scroll th,.quality-scroll td{text-align:left;vertical-align:top;border-bottom:1px solid #ced8cc;padding:12px}.quality-scroll th{font-weight:600}.quality-scroll thead{background:#eaf0e7}.quality-scroll small{display:block;font-weight:400;margin-top:5px}
      .quality-detail{padding-top:16px}.quality-hash{overflow-wrap:anywhere}.quality-board details{line-height:1.7}.quality-board summary{cursor:pointer;min-height:32px}.quality-board code{overflow-wrap:anywhere}
      @media(max-width:600px){
        .quality-board{padding:12px}.quality-heading{align-items:flex-start}.quality-filters{align-items:flex-start;flex-direction:column}
        .quality-scroll table{min-width:0}.quality-scroll table,.quality-scroll tbody{display:block}
        .quality-scroll thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
        .quality-scroll tr{display:grid;grid-template-columns:1fr 1fr;border:1px solid #ced8cc;border-radius:8px;margin-bottom:12px;padding:8px}
        .quality-scroll th,.quality-scroll td{display:block;min-width:0;border:0;padding:6px;overflow-wrap:anywhere}
        .quality-scroll th:first-child,.quality-scroll td:last-child{grid-column:1 / -1}
        .quality-scroll button{width:100%;white-space:normal}
      }
    `}</style>
  </section>;
}
