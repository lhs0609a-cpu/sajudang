"use client";
import { useRef } from 'react';
import { useAmbience } from '@/lib/ambience';
import type { Concern } from '@/lib/store';
import { PUNGUN_PORTRAIT } from '@/lib/character-media';

export const ENTRY_QUESTIONS: Record<Concern, { question: string; promise: string; next: string }> = {
  money:{question:'열심히 버는데, 내 몫은 왜 남지 않을까?',promise:'버는 방식과 남기는 조건을 나눠 읽어요.',next:'내 돈 고민의 답과 행동 기준 읽기'},
  work:{question:'책임은 늘어나는데, 내 자리는 그대로일까?',promise:'잘하는 일과 계속 맡아도 되는 일을 나눠 봐요.',next:'내 일 고민의 답과 선택 기준 읽기'},
  love:{question:'마음은 주는데, 왜 나만 애쓰는 것 같을까?',promise:'내가 바라는 관계와 실제 약속을 함께 봐요.',next:'내 관계에서 확인할 조건 읽기'},
  people:{question:'좋은 사람으로 남느라, 내 선을 넘고 있을까?',promise:'도울 수 있는 몫과 지킬 경계를 함께 봐요.',next:'내 관계의 답과 경계 읽기'},
  dir:{question:'더 버텨야 할까, 방향을 바꿔야 할까?',promise:'계속할 이유와 바뀐 조건을 나눠 봐요.',next:'내 선택을 가르는 조건 읽기'},
  health:{question:'요즘 몸이나 마음이 지쳐 있나요?',promise:'진단 대신 지금 쉬는 데 필요한 것을 돌아봐요.',next:'건강과 휴식의 무료 풀이 읽기'},
  real_estate:{question:'집을 구하거나 팔려는 고민이 있나요?',promise:'매매나 이사 등 고른 상황에 맞춰 확인할 내용을 살펴봐요.',next:'집과 부동산의 무료 풀이 읽기'},
};

export default function EntryArt({ scene, caption, priority = false }: {
  scene: 'threshold' | 'desk' | 'night' | 'reading'; caption?: string; priority?: boolean;
}) {
  const artRef = useRef<HTMLElement>(null);
  useAmbience(scene === 'threshold' ? 'outside' : scene === 'reading' ? 'hall' : 'study', artRef);
  return <figure ref={artRef} className={`entry-art entry-art-${scene}`}>
    <img src={scene === 'reading' ? PUNGUN_PORTRAIT : `/images/entry-v2/${scene}.webp`} alt={scene === 'reading' ? '풍운도령' : ''} width={scene === 'reading' ? 768 : 1200} height={scene === 'reading' ? 1024 : scene === 'threshold' ? 1800 : 800}
      loading={priority ? 'eager' : 'lazy'} fetchPriority={priority ? 'high' : 'auto'} decoding="async" />
    {caption && <figcaption>{caption}</figcaption>}
  </figure>;
}
