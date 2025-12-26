export interface User {
  auth0_id: string;
  email: string;
  name?: string;
  created_at: string;
}

export interface Category {
  id: number;
  name: string;
  is_default: boolean;
  created_at: string;
}

export interface Expense {
  id: number;
  amount: number;
  description: string;
  date: string;
  category_id: number;
  category_name: string;
  is_recurring: boolean;
  recurrence_day?: number;
  created_at: string;
}

export interface Budget {
  id: number;
  month: string;
  amount: number;
  created_at: string;
}

export interface CategoryBreakdown {
  category_id: number;
  category_name: string;
  total: number;
  percentage: number;
}

export interface MonthlyOverview {
  month: string;
  total_spent: number;
  budget: number;
  budget_remaining: number;
  category_breakdown: CategoryBreakdown[];
}

export interface ExpenseFormData {
  amount: number;
  description: string;
  category_id: number;
  date: string;
  is_recurring?: boolean;
  recurrence_day?: number;
}
