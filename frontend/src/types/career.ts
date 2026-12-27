/**
 * Shared TypeScript interfaces matching the Backend API Contract (v1.0).
 */

export type FactValue = string | number | boolean | string[];

export interface HealthResponse {
  status: string;
  service: string;
}

export interface StudentScores {
  math: number;
  informatics: number;
  physics?: number;
  literature?: number;
  english?: number;
  [subject: string]: number | undefined;
}

export interface RecommendationRequest {
  student_name?: string;
  scores: Record<string, number>;
  interests: string[];
  personality?: string;
}

export interface MatchedCondition {
  fact: string;
  op: '>=' | '<=' | '==' | 'in' | string;
  value: FactValue;
  actual: FactValue;
}

export interface RuleConclusion {
  fact: string;
  value: FactValue;
}

export interface ExplanationStep {
  step: number;
  rule_id: string;
  rule_name: string;
  matched_conditions: MatchedCondition[];
  conclusion: RuleConclusion;
  priority: number;
  confidence: number;
  message: string;
}

export interface CareerRecommendation {
  career_group: string;
  rule_id: string;
  rule_name: string;
  priority: number;
  confidence: number;
  description: string;
}

export interface RecommendationResponse {
  status: 'ok';
  student_name: string | null;
  input_facts: Record<string, FactValue>;
  derived_facts: Record<string, FactValue>;
  recommendations: CareerRecommendation[];
  explanation_trace: ExplanationStep[];
  note: string;
}

export interface ApiErrorResponse {
  status: 'error';
  error: {
    code: string;
    message: string;
    details: string[];
  };
}
