// Shared TypeScript types mirroring backend Read schemas.

export interface FirmRead {
  id: string;
  name: string;
  legal_name?: string | null;
  firm_type?: string | null;
  crd_number?: string | null;
  aum?: number | string | null;
  email?: string | null;
  phone?: string | null;
  website?: string | null;
  address?: {
    street?: string;
    city?: string;
    state?: string;
    zip?: string;
  } | null;
  status?: string | null;
}

export interface PracticeRead {
  id: string;
  firm_id: string;
  name: string;
  description?: string | null;
  office_location?: string | null;
  email?: string | null;
  phone?: string | null;
  status?: string | null;
}

export interface AdvisorRead {
  id: string;
  firm_id: string;
  practice_id?: string | null;
  first_name: string;
  last_name: string;
  title?: string | null;
  email?: string | null;
  phone?: string | null;
  specialties?: string[] | null;
  bio?: string | null;
  status?: string | null;
}

export interface PracticeWithAdvisors extends PracticeRead {
  advisors: AdvisorRead[];
}

export interface AdvisorMe {
  id: string;
  firm_id: string;
  first_name: string;
  last_name: string;
  title?: string | null;
  email?: string | null;
  specialties?: string[] | null;
  status?: string | null;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}
