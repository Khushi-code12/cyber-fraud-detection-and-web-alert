/**
 * TypeScript type definitions for FraudSense Frontend
 * This file contains all shared types used across the application
 */

// ============================================================================
// API Response Types
// ============================================================================

export interface AuthResponse {
  success: boolean;
  message: string;
  email?: string;
}

export interface AnalysisResponse {
  id: string;
  score: number; // 0-100
  risk_level: 'Safe' | 'Suspicious' | 'High Risk';
  reasons: string[];
}

export interface HealthResponse {
  status: 'ok' | 'error';
}

// ============================================================================
// API Request Types
// ============================================================================

export interface SignupRequest {
  email: string;
  password: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface AnalyzeRequest {
  text: string;
}

// ============================================================================
// Error Types
// ============================================================================

export interface ApiError {
  message: string;
  status?: number;
  details?: Record<string, unknown>;
}

// ============================================================================
// Component Props Types
// ============================================================================

export interface ButtonProps {
  children: React.ReactNode;
  onClick?: () => void | Promise<void>;
  variant?: 'primary' | 'secondary';
  disabled?: boolean;
  type?: 'button' | 'submit' | 'reset';
  className?: string;
  [key: string]: unknown;
}

export interface FormFieldProps {
  label: string;
  type?: string;
  placeholder?: string;
  value?: string | number;
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onBlur?: (e: React.FocusEvent<HTMLInputElement>) => void;
  error?: string;
  required?: boolean;
  className?: string;
  disabled?: boolean;
  [key: string]: unknown;
}

export interface BadgeProps {
  level: 'Safe' | 'Suspicious' | 'High Risk';
  children: React.ReactNode;
  className?: string;
  [key: string]: unknown;
}

export interface CardProps {
  children: React.ReactNode;
  className?: string;
  style?: React.CSSProperties;
  [key: string]: unknown;
}

export interface AlertProps {
  type: 'success' | 'error' | 'warning' | 'info';
  children: React.ReactNode;
  className?: string;
  [key: string]: unknown;
}

// ============================================================================
// Hook Return Types
// ============================================================================

export interface UseApiReturn {
  loading: boolean;
  error: string | null;
  call: <T>(fn: (...args: unknown[]) => Promise<T>, ...args: unknown[]) => Promise<T>;
}

export interface UseAuthReturn {
  isAuthenticated: boolean;
  user: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

export interface UseFormReturn {
  values: Record<string, string>;
  errors: Record<string, string>;
  touched: Record<string, boolean>;
  isSubmitting: boolean;
  setErrors: (errors: Record<string, string>) => void;
  setValues: (values: Record<string, string>) => void;
  handleChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  handleBlur: (e: React.FocusEvent<HTMLInputElement>) => void;
  handleSubmit: (e: React.FormEvent<HTMLFormElement>) => Promise<void>;
}

export interface UseLocalStorageReturn<T> {
  0: T;
  1: (value: T | ((prev: T) => T)) => void;
}

export interface UseAsyncReturn<T> {
  execute: () => Promise<T>;
  status: 'idle' | 'pending' | 'success' | 'error';
  value: T | null;
  error: Error | null;
}

// ============================================================================
// State Types
// ============================================================================

export interface AuthState {
  isAuthenticated: boolean;
  email: string | null;
  loading: boolean;
  error: string | null;
}

export interface AnalysisState {
  text: string;
  result: AnalysisResponse | null;
  loading: boolean;
  error: string | null;
  isAnalyzed: boolean;
}

export interface FormState {
  email: string;
  password: string;
  isSignup: boolean;
  message: {
    type: 'success' | 'error' | 'warning' | 'info';
    text: string;
  } | null;
  errors: Record<string, string>;
  loading: boolean;
}

// ============================================================================
// Validation Types
// ============================================================================

export interface ValidationResult {
  isValid: boolean;
  error?: string;
}

export interface ValidationRules {
  email?: (value: string) => ValidationResult;
  password?: (value: string) => ValidationResult;
  text?: (value: string) => ValidationResult;
}

// ============================================================================
// Utility Types
// ============================================================================

export type ApiMethod = 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';

export type RiskLevel = 'Safe' | 'Suspicious' | 'High Risk';

export type AlertType = 'success' | 'error' | 'warning' | 'info';

export type ButtonVariant = 'primary' | 'secondary';

export type ComponentSize = 'sm' | 'md' | 'lg';

// ============================================================================
// Environment Types
// ============================================================================

export interface EnvironmentVariables {
  NEXT_PUBLIC_API_URL: string;
  NEXT_PUBLIC_GA_ID?: string;
  NODE_ENV: 'development' | 'production' | 'test';
}

// ============================================================================
// Configuration Types
// ============================================================================

export interface AppConfig {
  apiUrl: string;
  apiTimeout: number;
  maxMessageLength: number;
  minPasswordLength: number;
  theme: {
    bgBlack: string;
    orange: string;
    orange2: string;
    muted: string;
  };
}

// ============================================================================
// Database/API Model Types
// ============================================================================

export interface User {
  id: string;
  email: string;
  password: string; // hashed
  created_at: string;
}

export interface Analysis {
  id: string;
  user_id: string;
  text: string;
  score: number;
  risk_level: RiskLevel;
  reasons: string[];
  created_at: string;
}

export interface Message {
  id: string;
  text: string;
  user_id: string;
  created_at: string;
}
