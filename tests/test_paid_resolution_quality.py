"""Regressions found by the v10 purchase-value editorial audit."""
from datetime import date
from copy import deepcopy
import re
from html import unescape
import pytest
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.rule_reading import analyze
from engine.guard import SAFE_FALLBACK
from engine.paid_life_review import stage_text,timeline,retrospective
from engine.paid_resolution import select,render
from engine.rule_speech import render as speech

TOPICS=[('money',{'choice':'pay'},'salary'),('money',{'choice':'biz'},'money'),
 ('money',{'choice3':'keep'},'saving'),('money',{'choice':'invest'},'invest'),
 ('real_estate',{},'real_estate'),('work',{},'work'),('work',{'choice':'exam'},'exam'),
 ('love',{},'love'),('people',{},'people'),('dir',{},'dir'),('health',{},'health')]

@pytest.fixture(scope='module')
def f():
 return build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,12))

@pytest.mark.parametrize('concern,topic,key',TOPICS)
def test_paid_failure_analysis_is_a_new_answer_and_fulfills_its_offer(f,concern,topic,key):
 free=build_report(f,'paid-resolution','pungun','free',concern,extras={'topic':topic})
 paid=build_report(f,'paid-resolution','pungun','one',concern,extras={'topic':topic})
 v=select(analyze(f,'pungun',concern,topic))['case']
 locked=next(c for c in free['locked'] if c['id']=='counter')
 actual=next(c for c in paid['cuts'] if c['id']=='counter')
 assert locked['reader_question']==v.question
 assert v.question in actual['html']
 for text in (v.evidence,v.action,v.switch,v.next_action):
  rendered=speech(text,'pungun',concern,f.sex,'')
  assert rendered in actual['html']
  assert all(rendered not in c['html'] for c in free['cuts'])
 assert SAFE_FALLBACK not in str(paid)

def test_childhood_does_not_receive_present_day_salary_advice(f):
 p=analyze(f,'pungun','money',{'choice':'pay'})
 for d in f.daeun:
  if d['start_age']<18:
   stage,text=stage_text(f,p,d)
   assert not any(s in text for s in ('급여','평가 항목','상사','인상','납품','거래'))
   assert '현재 구간' not in stage
 assert '용돈' in timeline(f,p)
 assert '4~13세' in timeline(f,p)

def test_retrospective_does_not_repeat_the_decade_table(f):
 p=analyze(f,'pungun','money',{'choice':'pay'})
 now=timeline(f,p);past=retrospective(f,p)
 assert '<table' in now and '<table' not in past
 assert '결과가 달랐던 두 장면' in past
 assert '맞지 않았던 장면' in past
 plain=lambda s:unescape(re.sub('<[^>]*>','',s))
 assert plain(past) not in plain(now)

def test_missing_self_report_is_not_a_paid_chapter(f):
 for tier in ('free','one','all'):
  report=build_report(f,'axis-omitted','pungun',tier,'work')
  assert all(c['id']!='axis' for c in report['cuts']+report['locked'])
 report=build_report(f,'axis-used','pungun','one','work',axis4='INTJ')
 body=next(c['html'] for c in report['cuts'] if c['id']=='axis')
 assert 'INTJ' in body and '실제 행동이 이 선호와 다르면' in body
 assert '일치한다고 판정하지' in body

def test_generic_lens_chapters_do_not_sell_axes_already_explained(f):
 report=build_report(f,'dedup','pungun','one','work')
 ids={c['id'] for c in report['cuts']}
 assert {'yongsin','daeun_now','place','concern_pattern'}<=ids
 assert not ids.intersection({'lc_pungun_bowl','lc_pungun_turn','lc_pungun_ask'})

@pytest.mark.parametrize('topic',[{'choice5':'pause'},{'choice4':'overloaded'}])
def test_new_workbooks_respect_rest(f,topic):
 p=analyze(f,'pungun','work',topic)
 assert 'paid-resolution' not in render(p)
 assert '두 장면' not in retrospective(f,p)
 assert '과제를 더하지 않습니다' in timeline(f,p)

def test_child_and_no_completed_period_do_not_gain_adult_retrospective():
 f=build_features(build_chart(2020,11,25,None,None,'F',False),as_of=date(2026,10,12))
 p=analyze(f,'pungun','money',{'choice':'pay'})
 assert '아직 끝난 대운 구간이 없습니다' in retrospective(f,p)
