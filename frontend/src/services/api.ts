import type {
  ApiErrorResponse,
  HealthResponse,
  RecommendationRequest,
  RecommendationResponse,
} from '../types/career';

const RAW_API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.trim() || 'http://localhost:5000';

export const API_BASE_URL = RAW_API_BASE_URL.replace(/\/+$/, '');

export class ApiClientError extends Error {
  public readonly statusCode: number;
  public readonly code: string;
  public readonly details: string[];

  constructor(
    message: string,
    statusCode: number,
    code = 'UNKNOWN_ERROR',
    details: string[] = [],
  ) {
    super(message);
    this.name = 'ApiClientError';
    this.statusCode = statusCode;
    this.code = code;
    this.details = details;
  }
}

async function parseErrorResponse(response: Response): Promise<ApiClientError> {
  try {
    const data = (await response.json()) as Partial<ApiErrorResponse>;
    if (data.error) {
      return new ApiClientError(
        data.error.message || 'Yêu cầu thất bại.',
        response.status,
        data.error.code || 'API_ERROR',
        data.error.details || [],
      );
    }
  } catch {
    // Fallback to HTTP status text if body is not JSON.
  }
  return new ApiClientError(
    `HTTP ${response.status}: ${response.statusText || 'Yêu cầu thất bại'}`,
    response.status,
  );
}

/**
 * Call GET /api/health to verify connectivity with the Flask backend.
 */
export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/api/health`, {
    method: 'GET',
    headers: { Accept: 'application/json' },
  });

  if (!response.ok) {
    throw await parseErrorResponse(response);
  }

  return (await response.json()) as HealthResponse;
}

/**
 * Call POST /api/recommend to run Forward Chaining career guidance inference.
 */
export async function getRecommendation(
  payload: RecommendationRequest,
): Promise<RecommendationResponse> {
  const response = await fetch(`${API_BASE_URL}/api/recommend`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json',
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw await parseErrorResponse(response);
  }

  return (await response.json()) as RecommendationResponse;
}
