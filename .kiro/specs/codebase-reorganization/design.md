# Design Document: Codebase Reorganization

## Overview

This design outlines a comprehensive reorganization of the FraudSense codebase to improve maintainability, scalability, and developer experience. The reorganization follows modern React/Next.js best practices with feature-based architecture, centralized state management, and clear separation of concerns.

The current codebase has functional components scattered across pages with mixed responsibilities. This design creates a structured approach that separates UI components, business logic, data services, and feature modules while maintaining all existing functionality.

## Architecture

### High-Level Structure

```
fraudsense-frontend/
├── app/                          # Next.js App Router (pages only)
│   ├── (auth)/                   # Auth route group
│   │   ├── login/
│   │   └── signup/
│   ├── (dashboard)/              # Dashboard route group  
│   │   ├── dashboard/
│   │   ├── fraud-risk-manager/
│   │   ├── message-analysis/
│   │   └── profile/
│   ├── layout.tsx                # Root layout
│   └── globals.css               # Global styles
├── src/                          # Source code
│   ├── components/               # Shared UI components
│   │   ├── ui/                   # Basic UI primitives
│   │   ├── forms/                # Form components
│   │   ├── data-display/         # Data visualization
│   │   └── feedback/             # Alerts, notifications
│   ├── features/                 # Feature modules
│   │   ├── auth/                 # Authentication
│   │   ├── fraud-detection/      # Core fraud analysis
│   │   ├── risk-management/      # Risk monitoring
│   │   ├── trust-verification/   # Trust checker
│   │   └── safety-assistant/     # AI assistant
│   ├── services/                 # API and data services
│   ├── hooks/                    # Shared custom hooks
│   ├── utils/                    # Utility functions
│   ├── types/                    # TypeScript definitions
│   └── store/                    # State management
└── tests/                        # Test files
```

### Design Principles

1. **Feature-First Organization**: Group code by business features rather than technical layers
2. **Separation of Concerns**: Clear boundaries between UI, business logic, and data layers
3. **Reusability**: Shared components and utilities to reduce duplication
4. **Type Safety**: Comprehensive TypeScript coverage for better developer experience
5. **Performance**: Code splitting and lazy loading for optimal bundle sizes

## Components and Interfaces

### Shared Component Library

#### UI Components (`src/components/ui/`)
- **Button**: Enhanced with variants, sizes, loading states
- **Input**: Form inputs with validation and error states  
- **Card**: Container component with consistent styling
- **Badge**: Status indicators with semantic colors
- **Modal**: Overlay components for dialogs and confirmations

#### Form Components (`src/components/forms/`)
- **FormField**: Complete form input with label, validation, and error display
- **FormProvider**: Context provider for form state management
- **ValidationMessage**: Consistent error and success message display

#### Data Display Components (`src/components/data-display/`)
- **DataTable**: Sortable, filterable table for analysis history
- **StatCard**: Metric display cards for analytics
- **Chart**: Visualization components for risk scores and trends
- **Timeline**: Activity and history timeline display

#### Feedback Components (`src/components/feedback/`)
- **Alert**: System notifications and status messages
- **Toast**: Temporary notification system
- **LoadingSpinner**: Loading state indicators
- **EmptyState**: No-data state displays

### Feature Modules

#### Authentication Feature (`src/features/auth/`)
```typescript
// Structure
auth/
├── components/
│   ├── LoginForm.tsx
│   ├── SignupForm.tsx
│   └── AuthLayout.tsx
├── hooks/
│   ├── useAuth.ts
│   └── useAuthForm.ts
├── services/
│   └── authService.ts
├── types/
│   └── auth.types.ts
└── index.ts

// Public API
export interface AuthFeature {
  components: {
    LoginForm: React.ComponentType<LoginFormProps>;
    SignupForm: React.ComponentType<SignupFormProps>;
  };
  hooks: {
    useAuth: () => AuthState;
    useAuthForm: (type: 'login' | 'signup') => AuthFormState;
  };
  services: {
    login: (credentials: LoginCredentials) => Promise<AuthResult>;
    signup: (userData: SignupData) => Promise<AuthResult>;
  };
}
```

#### Fraud Detection Feature (`src/features/fraud-detection/`)
```typescript
// Structure  
fraud-detection/
├── components/
│   ├── AnalysisForm.tsx
│   ├── ResultDisplay.tsx
│   ├── HistoryList.tsx
│   └── SampleMessages.tsx
├── hooks/
│   ├── useAnalysis.ts
│   ├── useAnalysisHistory.ts
│   └── useMessageSamples.ts
├── services/
│   └── analysisService.ts
├── types/
│   └── analysis.types.ts
└── index.ts

// Public API
export interface FraudDetectionFeature {
  components: {
    AnalysisForm: React.ComponentType<AnalysisFormProps>;
    ResultDisplay: React.ComponentType<ResultDisplayProps>;
    HistoryList: React.ComponentType<HistoryListProps>;
  };
  hooks: {
    useAnalysis: () => AnalysisState;
    useAnalysisHistory: () => HistoryState;
  };
  services: {
    analyzeMessage: (text: string) => Promise<AnalysisResult>;
    getHistory: () => Promise<AnalysisHistory[]>;
  };
}
```

#### Trust Verification Feature (`src/features/trust-verification/`)
```typescript
// Structure
trust-verification/
├── components/
│   ├── TrustChecker.tsx
│   ├── VerificationForm.tsx
│   ├── TrustResult.tsx
│   └── SearchHistory.tsx
├── hooks/
│   ├── useTrustVerification.ts
│   ├── useVoiceInput.ts
│   └── useSearchHistory.ts
├── services/
│   └── trustService.ts
├── types/
│   └── trust.types.ts
└── index.ts
```

#### Safety Assistant Feature (`src/features/safety-assistant/`)
```typescript
// Structure
safety-assistant/
├── components/
│   ├── ChatInterface.tsx
│   ├── MessageBubble.tsx
│   ├── LanguageSelector.tsx
│   └── SafetyTips.tsx
├── hooks/
│   ├── useSafetyChat.ts
│   └── useLanguage.ts
├── services/
│   └── assistantService.ts
├── data/
│   └── safetyTips.ts
├── types/
│   └── assistant.types.ts
└── index.ts
```

### Service Layer Architecture

#### API Service (`src/services/api/`)
```typescript
// Base API client with interceptors
export class ApiClient {
  private baseURL: string;
  private timeout: number;
  
  async request<T>(config: RequestConfig): Promise<ApiResponse<T>>;
  setAuthToken(token: string): void;
  clearAuthToken(): void;
}

// Feature-specific services
export interface AuthService {
  login(credentials: LoginCredentials): Promise<AuthResult>;
  signup(userData: SignupData): Promise<AuthResult>;
  logout(): Promise<void>;
}

export interface AnalysisService {
  analyzeMessage(text: string): Promise<AnalysisResult>;
  getAnalysisHistory(): Promise<AnalysisHistory[]>;
  emergencyLockdown(request: EmergencyRequest): Promise<LockdownResult>;
}

export interface TrustService {
  verifyContact(input: string, type: ContactType): Promise<TrustResult>;
  reportFraud(report: FraudReport): Promise<ReportResult>;
}
```

#### Storage Service (`src/services/storage/`)
```typescript
export interface StorageService {
  // Local storage with type safety
  setItem<T>(key: string, value: T): void;
  getItem<T>(key: string): T | null;
  removeItem(key: string): void;
  
  // Specific storage methods
  saveAnalysisHistory(history: AnalysisHistory[]): void;
  getAnalysisHistory(): AnalysisHistory[];
  saveSearchHistory(history: SearchHistory[]): void;
  getSearchHistory(): SearchHistory[];
  saveUserPreferences(prefs: UserPreferences): void;
  getUserPreferences(): UserPreferences;
}
```

## Data Models

### Core Types (`src/types/`)

```typescript
// Analysis Types
export interface AnalysisResult {
  id: number;
  score: number;
  risk_level: RiskLevel;
  reasons: string[];
  timestamp: string;
}

export type RiskLevel = 'Safe' | 'Suspicious' | 'High Risk' | 'EMERGENCY';

export interface AnalysisHistory {
  id: number;
  text: string;
  risk: RiskLevel;
  score: number;
  timestamp: string;
  status: 'Safe' | 'Flagged' | 'Emergency';
}

// Trust Verification Types
export interface TrustResult {
  type: ContactType;
  input: string;
  status: TrustStatus;
  reports: number;
  warning: string;
  details: string;
}

export type ContactType = 'phone' | 'email' | 'url';
export type TrustStatus = 'Trusted' | 'Suspicious' | 'Fraud';

// User Types
export interface User {
  id: string;
  email: string;
  preferences: UserPreferences;
}

export interface UserPreferences {
  elderMode: boolean;
  language: 'en' | 'hi';
  notifications: boolean;
  theme: 'dark' | 'light';
}

// API Response Types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, any>;
}
```

### State Management (`src/store/`)

```typescript
// Global State Structure
export interface AppState {
  auth: AuthState;
  analysis: AnalysisState;
  trust: TrustState;
  ui: UIState;
}

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

export interface AnalysisState {
  currentResult: AnalysisResult | null;
  history: AnalysisHistory[];
  isAnalyzing: boolean;
  error: string | null;
}

export interface TrustState {
  currentResult: TrustResult | null;
  searchHistory: SearchHistory[];
  duplicates: Record<string, number>;
  isChecking: boolean;
}

export interface UIState {
  elderMode: boolean;
  language: 'en' | 'hi';
  notifications: Toast[];
  modals: ModalState[];
}

// State Management with Zustand
export const useAuthStore = create<AuthState>((set, get) => ({
  // Auth state and actions
}));

export const useAnalysisStore = create<AnalysisState>((set, get) => ({
  // Analysis state and actions  
}));

export const useTrustStore = create<TrustState>((set, get) => ({
  // Trust verification state and actions
}));
```

## Layout System

### Layout Components (`src/components/layouts/`)

```typescript
// Base Layout
export interface BaseLayoutProps {
  children: React.ReactNode;
  title?: string;
  description?: string;
  showNavigation?: boolean;
}

export const BaseLayout: React.FC<BaseLayoutProps> = ({
  children,
  title,
  description,
  showNavigation = true
}) => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800">
      {showNavigation && <Navigation />}
      <Header title={title} description={description} />
      <main className="container mx-auto px-4 py-8">
        {children}
      </main>
      <Footer />
    </div>
  );
};

// Dashboard Layout
export const DashboardLayout: React.FC<DashboardLayoutProps> = ({
  children,
  sidebar = true,
  emergencyButton = true
}) => {
  return (
    <BaseLayout showNavigation={true}>
      {emergencyButton && <EmergencyButton />}
      <div className="flex gap-6">
        {sidebar && <Sidebar />}
        <div className="flex-1">
          {children}
        </div>
      </div>
    </BaseLayout>
  );
};

// Auth Layout
export const AuthLayout: React.FC<AuthLayoutProps> = ({ children }) => {
  return (
    <BaseLayout showNavigation={false}>
      <div className="flex items-center justify-center min-h-[80vh]">
        <div className="w-full max-w-md">
          {children}
        </div>
      </div>
    </BaseLayout>
  );
};
```

### Navigation System

```typescript
// Navigation Configuration
export const navigationConfig = {
  main: [
    { href: '/dashboard', label: 'Dashboard', icon: '🏠' },
    { href: '/fraud-risk-manager', label: 'Risk Manager', icon: '⚠️' },
    { href: '/message-analysis', label: 'Message Analysis', icon: '🔍' },
    { href: '/profile', label: 'Profile', icon: '👤' }
  ],
  auth: [
    { href: '/login', label: 'Login', icon: '🔑' },
    { href: '/signup', label: 'Sign Up', icon: '📝' }
  ]
};

// Navigation Component
export const Navigation: React.FC = () => {
  const { isAuthenticated } = useAuthStore();
  const items = isAuthenticated ? navigationConfig.main : navigationConfig.auth;
  
  return (
    <nav className="bg-slate-800 border-b border-slate-700">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Logo />
          <NavigationItems items={items} />
          <UserMenu />
        </div>
      </div>
    </nav>
  );
};
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Feature Interface Consistency
*For any* feature module interaction, the interfaces and service contracts should work correctly and maintain type safety across all feature boundaries.
**Validates: Requirements 2.4**

### Property 2: Global State Management Consistency  
*For any* state update operation, the global application state should be managed using consistent patterns and update mechanisms across all features.
**Validates: Requirements 3.1, 3.2**

### Property 3: Shared Data Access Efficiency
*For any* component requesting shared data, the state manager should provide efficient and consistent data access patterns without causing unnecessary re-renders.
**Validates: Requirements 3.4**

### Property 4: State Persistence Round Trip
*For any* user preference or analysis history data, saving to storage and then loading should produce equivalent data (round-trip property).
**Validates: Requirements 3.5**

### Property 5: API Error Handling Uniformity
*For any* API service call, error states and loading states should be handled uniformly across all service methods.
**Validates: Requirements 4.2**

### Property 6: Service Retry Logic Consistency
*For any* failed API request, the retry logic and error handling should follow consistent patterns across all service implementations.
**Validates: Requirements 4.5**

### Property 7: Layout Structure Consistency
*For any* page in the application, the layout should enforce consistent header, navigation, and footer structure according to the layout system.
**Validates: Requirements 5.2**

### Property 8: Responsive Design Compliance
*For any* screen size within the supported range, the layout system should maintain proper responsive design patterns and usability.
**Validates: Requirements 5.3**

### Property 9: Navigation Consistency
*For any* navigation action, the routing and breadcrumb patterns should work consistently across all pages and user flows.
**Validates: Requirements 5.4**

### Property 10: Accessibility Compliance
*For any* interactive element, keyboard navigation and screen reader support should work according to accessibility standards.
**Validates: Requirements 5.5**

### Property 11: Lazy Loading Behavior
*For any* non-critical feature component, lazy loading should work correctly and components should load when expected without blocking critical functionality.
**Validates: Requirements 7.2**

### Property 12: Re-rendering Efficiency
*For any* component update, the system should implement efficient re-rendering patterns that avoid unnecessary updates and maintain performance.
**Validates: Requirements 7.5**

### Property 13: Functionality Preservation
*For any* existing feature in the current system, the reorganized codebase should preserve all functionality without breaking changes.
**Validates: Requirements 10.1**

### Property 14: API Compatibility Maintenance
*For any* external API integration, the reorganization should maintain API compatibility and not break existing external contracts.
**Validates: Requirements 10.2**

## Error Handling

### Error Boundaries and Recovery

The reorganized system implements comprehensive error handling at multiple levels:

#### Component Level Error Handling
- **Error Boundaries**: React error boundaries wrap feature modules to catch and handle component errors gracefully
- **Fallback UI**: When errors occur, users see helpful fallback interfaces instead of blank screens
- **Error Reporting**: Errors are logged with context for debugging and monitoring

#### Service Layer Error Handling
- **Unified Error Types**: All API errors follow consistent error interfaces with proper typing
- **Retry Logic**: Failed requests are automatically retried with exponential backoff
- **Circuit Breaker**: Prevents cascading failures by temporarily disabling failing services
- **Graceful Degradation**: Features continue to work with cached data when services are unavailable

#### State Management Error Handling
- **State Validation**: All state updates are validated before being applied
- **Rollback Capability**: Failed state updates can be rolled back to previous valid states
- **Error Recovery**: The system can recover from corrupted state by resetting to defaults

#### Migration Error Handling
- **Validation Checks**: Pre-migration validation ensures the system is ready for reorganization
- **Incremental Migration**: Changes are applied incrementally with validation at each step
- **Rollback Plan**: Complete rollback capability if issues are discovered during migration
- **Data Integrity**: All user data and preferences are preserved during the reorganization process

## Testing Strategy

### Dual Testing Approach

The reorganization includes both unit testing and property-based testing to ensure comprehensive coverage:

#### Unit Testing Strategy
- **Component Tests**: Test individual components with React Testing Library for user interactions
- **Hook Tests**: Test custom hooks in isolation with proper mocking
- **Service Tests**: Test API services with mocked backend responses
- **Utility Tests**: Test utility functions with edge cases and error conditions
- **Integration Tests**: Test feature modules working together

#### Property-Based Testing Strategy
- **Interface Contracts**: Test that feature interfaces work correctly across all valid inputs
- **State Consistency**: Test that state management works correctly across all possible state transitions
- **API Behavior**: Test that API services handle all types of responses consistently
- **Layout Behavior**: Test that layouts work correctly across all screen sizes and configurations
- **Migration Integrity**: Test that reorganization preserves functionality across all existing features

#### Testing Configuration
- **Minimum 100 iterations** per property test to ensure comprehensive coverage
- **Test Tags**: Each property test references its design document property using format:
  - **Feature: codebase-reorganization, Property 1: Feature Interface Consistency**
- **Coverage Requirements**: Maintain 90%+ code coverage across all reorganized modules
- **Performance Testing**: Ensure reorganization doesn't negatively impact application performance

#### Test Organization
```
tests/
├── unit/                     # Unit tests
│   ├── components/
│   ├── hooks/
│   ├── services/
│   └── utils/
├── integration/              # Integration tests
│   ├── features/
│   └── workflows/
├── property/                 # Property-based tests
│   ├── interfaces.test.ts
│   ├── state-management.test.ts
│   ├── api-behavior.test.ts
│   └── migration.test.ts
└── e2e/                      # End-to-end tests
    ├── user-workflows/
    └── migration-scenarios/
```

### Migration Testing Strategy

#### Pre-Migration Validation
- **Functionality Audit**: Comprehensive testing of all existing features before reorganization
- **Performance Baseline**: Establish performance metrics to ensure no regression
- **Data Backup**: Ensure all user data and preferences are safely backed up

#### During Migration Testing
- **Incremental Validation**: Test each step of the reorganization process
- **Rollback Testing**: Verify rollback procedures work at each migration checkpoint
- **Integration Testing**: Ensure reorganized components integrate correctly

#### Post-Migration Validation
- **Functionality Verification**: Confirm all features work exactly as before
- **Performance Validation**: Ensure performance meets or exceeds baseline metrics
- **User Acceptance**: Validate that user experience is maintained or improved

The testing strategy ensures that the reorganization maintains all existing functionality while improving code quality, maintainability, and developer experience.