/** A skipped first question does not discard independently selected answers. */
export type TopicAnswers = {choice: string; choice2?: string; choice3?: string; choice4?: string; choice5?: string; tarot?: string; visual?: string; intent?: string; stage?: string; reaction?: string; note?: string};
export const ANSWER_KEYS = ['choice','choice2','choice3','choice4','choice5','intent','note','stage','reaction','visual','tarot'] as const;
export function hasTopicAnswers(topic?: Partial<TopicAnswers> | null): boolean {
  return !!topic && ANSWER_KEYS.some(key => !!topic[key]);
}
export function topicAnswers(topic?: Partial<TopicAnswers> | null): TopicAnswers | null {
  if (!hasTopicAnswers(topic)) return null;
  return {choice: topic?.choice ?? '', ...Object.fromEntries(ANSWER_KEYS.filter(key => topic?.[key]).map(key => [key, topic![key]]))};
}
