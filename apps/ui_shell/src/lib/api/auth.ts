export interface SessionUser {
  principalId: string;
  principalType: 'HUMAN' | 'AGENT' | 'VENDOR' | 'CUSTOMER';
  tenantId: string;
  tenantGroupId?: string | null;
  roles: string[];
  scopes?: string[];
}

export interface SessionInfo {
  authenticated: boolean;
  user: SessionUser | null;
  session?: Record<string, unknown> | null;
}
