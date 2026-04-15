/**
 * Annotation request helpers for the Collaboration Foundation.
 */
import { apiGet, apiPost } from '$lib/api/client';

export interface AnnotationRequest {
  resource_urn: string;
  selector_type: string;
  target_selector_json: Record<string, unknown>;
  body_markdown?: string | null;
  thread_id?: string | null;
  visibility_scope?: string;
}

export interface AnnotationResponse {
  annotation_id: string;
  tenant_id: string;
  resource_urn: string;
  thread_id: string | null;
  author_principal_id: string;
  body_markdown: string | null;
  target_selector_json: Record<string, unknown>;
  selector_type: string;
  state_json: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export async function createAnnotation(request: AnnotationRequest): Promise<AnnotationResponse> {
  return apiPost('/v1/collab/annotations', request) as Promise<AnnotationResponse>;
}

export async function getAnnotations(resourceUrn: string): Promise<AnnotationResponse[]> {
  return apiGet(`/v1/collab/annotations?resource_urn=${encodeURIComponent(resourceUrn)}`) as Promise<AnnotationResponse[]>;
}

/** Build a selector JSON payload for common types. */
export function buildSelector(
  type: 'WHOLE_RESOURCE' | 'TEXT_QUOTE' | 'TEXT_POSITION',
  params: Record<string, unknown> = {},
): { selector_type: string; target_selector_json: Record<string, unknown> } {
  return { selector_type: type, target_selector_json: params };
}
