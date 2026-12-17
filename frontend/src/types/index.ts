export interface User { id: string; tenant_id: string; name: string; email: string; role: string; is_active: boolean }
export interface Tenant { id: string; name: string; slug: string; email: string; phone: string | null; is_active: boolean }
