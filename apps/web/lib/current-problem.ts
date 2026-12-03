export type CurrentProblem={version:'problem-v1';topic:string;situation:string;reason?:'a'|'b'|'unknown';constraint?:'resource'|'facts'|'others'|'unknown';resonance?:'fits'|'different'|'unknown';detail_reason?:'a'|'b'};
export type ProblemDepth={scene:string;perspective:string;comparison:string;check:string;boundary:string;basis:string};
export type ProblemSpec={version:'problem-v1';topic:string;question:string;constraints?:{id:NonNullable<CurrentProblem['constraint']>;label:string;insight:string;action:string}[];options:{id:string;label:string;question:string;reasons:{id:'a'|'b';label:string;insight:string;action:string;base_action?:string;depth?:ProblemDepth}[]}[]};
export function cleanProblem(raw:unknown,topic?:string):CurrentProblem|undefined{
 if(!raw||typeof raw!=='object')return;
 const v=raw as Record<string,unknown>;
 if(v.version!=='problem-v1'||typeof v.topic!=='string'||!['saving','money','biz','invest','work','exam','love','people','dir','health','real_estate'].includes(v.topic)||topic&&v.topic!==topic)return;
 if(typeof v.situation!=='string'||!(/^[a-z_]{1,24}$/).test(v.situation))return;
 const reason=v.situation!=='unknown'&&['a','b','unknown'].includes(String(v.reason))?v.reason as CurrentProblem['reason']:undefined;
 const bound=(reason==='a'||reason==='b')&&v.detail_reason===reason;
 return {version:'problem-v1',topic:v.topic,situation:v.situation,reason,
  detail_reason:bound?reason:undefined,
  constraint:bound&&['resource','facts','others','unknown'].includes(String(v.constraint))?v.constraint as CurrentProblem['constraint']:undefined,
  resonance:bound&&['fits','different','unknown'].includes(String(v.resonance))?v.resonance as CurrentProblem['resonance']:undefined};
}
export function changeProblemReason(v:CurrentProblem,reason:CurrentProblem['reason']):CurrentProblem{
 return {version:v.version,topic:v.topic,situation:v.situation,reason};
}
export function problemSelection(spec:ProblemSpec|undefined,value:CurrentProblem|undefined){
 const checked=cleanProblem(value,spec?.topic);
 const situation=spec?.options.find(o=>o.id===checked?.situation);
 return {checked,situation,reason:situation?.reasons.find(r=>r.id===checked?.reason)};
}
