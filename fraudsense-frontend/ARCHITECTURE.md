# Project Structure & Architecture

## Directory Tree

```
fraudsense-frontend/
│
├── 📄 README.md                      # Project overview
├── 📄 package.json                   # Dependencies & scripts
├── 📄 tsconfig.json                  # TypeScript config
├── 📄 next.config.ts                 # Next.js config
├── 📄 jest.config.js                 # Jest configuration
├── 📄 jest.setup.js                  # Test setup & mocks
├── 📄 postcss.config.mjs             # PostCSS for Tailwind
├── 📄 eslint.config.mjs              # ESLint rules
├── 📄 types.ts                       # TypeScript definitions
│
├── 📋 Documentation/
│   ├── 📄 API.md                     # API reference
│   ├── 📄 TESTING.md                 # Testing guide
│   ├── 📄 PERFORMANCE.md             # Optimization guide
│   ├── 📄 ACCESSIBILITY.md           # a11y compliance
│   ├── 📄 ENHANCEMENTS.md            # Enhancement summary
│   └── 📄 QUICK_REFERENCE.md         # Quick lookup
│
├── 📁 app/                           # Next.js App Router
│   ├── 📄 layout.tsx                 # Root layout
│   ├── 📄 page.js                    # Login/signup page
│   ├── 📄 globals.css                # Global styles & animations
│   └── 📁 dashboard/
│       └── 📄 page.js                # Analysis dashboard
│
├── 📁 components/                    # Reusable UI components
│   ├── 📄 Button.js                  # Generic button
│   ├── 📄 FormField.js               # Form input field
│   ├── 📄 Card.js                    # Container component
│   ├── 📄 Badge.js                   # Risk level badge
│   └── 📄 Alert.js                   # Alert messages
│
├── 📁 hooks/                         # Custom React hooks
│   ├── 📄 useApi.js                  # API & auth state
│   └── 📄 useForm.js                 # Form state management
│
├── 📁 utils/                         # Utility functions
│   ├── 📄 api.js                     # API calls wrapper
│   └── 📄 validation.js              # Form validation
│
├── 📁 __tests__/                     # Test files
│   ├── 📄 validation.test.js         # Validation tests
│   ├── 📄 Button.test.js             # Button component tests
│   ├── 📄 FormField.test.js          # FormField tests
│   ├── 📄 Badge.test.js              # Badge tests
│   ├── 📄 Alert.test.js              # Alert tests
│   ├── 📄 Card.test.js               # Card tests
│   └── 📄 integration.test.js        # API integration tests
│
├── 📁 public/                        # Static files
│   └── (images, fonts, etc.)
│
└── .env.example                      # Environment template
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                       Browser / Client                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │      Next.js App Router (React)         │
        │  - app/page.js (Auth)                   │
        │  - app/dashboard/page.js (Analysis)     │
        └─────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
        ┌────────────────┐        ┌────────────────┐
        │   Components   │        │     Hooks      │
        │  ┌──────────┐  │        │ ┌────────────┐ │
        │  │ Button   │  │        │ │ useApi     │ │
        │  │ FormFld  │  │        │ │ useAuth    │ │
        │  │ Card     │  │        │ │ useForm    │ │
        │  │ Badge    │  │        │ │ useAsync   │ │
        │  │ Alert    │  │        │ └────────────┘ │
        │  └──────────┘  │        └────────────────┘
        └────────────────┘                │
                │                         │
                └────────────┬────────────┘
                             ▼
                    ┌────────────────┐
                    │    Utils       │
                    │ ┌────────────┐ │
                    │ │ api.js     │ │ ◄── HTTP calls
                    │ │ validation │ │ ◄── Form rules
                    │ └────────────┘ │
                    └────────────────┘
                             │
                             ▼
        ┌────────────────────────────────────┐
        │    FastAPI Backend (Port 8000)     │
        │  - /signup, /login, /analyze       │
        └────────────────────────────────────┘
                             │
                             ▼
        ┌────────────────────────────────────┐
        │    Database (SQLite)               │
        │  - users table                     │
        │  - analyses table                  │
        └────────────────────────────────────┘
```

## Data Flow

### Authentication Flow
```
User Input → Validation → API Call → Backend Auth → Store Token → Navigation
   [page.js] → [validation.js] → [api.js] → [/signup|login] → [localStorage] → [/dashboard]
```

### Analysis Flow
```
Message Input → Validation → API Call → Backend Detection → Display Result
 [dashboard] → [validation.js] → [api.js] → [/analyze] → [Badge + Card]
```

### State Management
```
Component State (useState)
        │
        ├─► useForm (for multi-field forms)
        ├─► useApi (for API calls + loading/error)
        ├─► useAuth (for authentication state)
        ├─► useLocalStorage (for persistence)
        └─► useAsync (for async operations)
```

## Component Hierarchy

```
<Layout>
  ├─ <Page>
  │  ├─ <FormField> (email)
  │  ├─ <FormField> (password)
  │  ├─ <Button> (submit)
  │  └─ <Alert> (messages)
  │
  └─ <Dashboard>
     ├─ <FormField> (message input)
     ├─ <Button> (analyze)
     ├─ <Card>
     │  ├─ <Badge> (risk level)
     │  ├─ <Alert> (errors)
     │  └─ (results)
     └─ <Alert> (safe message)
```

## File Dependencies

### page.js (Login/Signup)
```
page.js
├─ useRouter (next/navigation)
├─ useState, useEffect
├─ FormField (component)
├─ Button (component)
├─ Alert (component)
├─ useApi (hook)
├─ signup, login (api.js)
├─ validateEmail, validatePassword (validation.js)
└─ getErrorMessage (validation.js)
```

### dashboard/page.js (Analysis)
```
dashboard/page.js
├─ useRouter (next/navigation)
├─ useState
├─ Button (component)
├─ Badge (component)
├─ Card (component)
├─ Alert (component)
├─ useApi (hook)
├─ analyze (api.js)
├─ validateMessage (validation.js)
└─ getErrorMessage (validation.js)
```

### validation.js
```
validation.js (utility module)
├─ validateEmail (function)
├─ validatePassword (function)
├─ validateMessage (function)
└─ getErrorMessage (function)
```

### api.js
```
api.js (utility module)
├─ apiCall (base function)
├─ signup (function)
├─ login (function)
├─ analyze (function)
├─ health (function)
└─ (exports all)
```

### useApi.js
```
hooks/useApi.js
├─ useApi (custom hook)
├─ useAuth (custom hook)
└─ (depends on: useState, useCallback, localStorage)
```

## Type System

```
types.ts
├─ API Types
│  ├─ AuthResponse
│  ├─ AnalysisResponse
│  ├─ SignupRequest
│  ├─ LoginRequest
│  └─ AnalyzeRequest
│
├─ Component Props
│  ├─ ButtonProps
│  ├─ FormFieldProps
│  ├─ BadgeProps
│  ├─ CardProps
│  └─ AlertProps
│
├─ Hook Returns
│  ├─ UseApiReturn
│  ├─ UseAuthReturn
│  ├─ UseFormReturn
│  └─ ...
│
└─ State Types
   ├─ AuthState
   ├─ AnalysisState
   └─ FormState
```

## Testing Structure

```
__tests__/
├─ validation.test.js          ◄── Utils tests
│  ├─ validateEmail tests
│  ├─ validatePassword tests
│  └─ validateMessage tests
│
├─ Button.test.js              ◄── Component tests
│  ├─ Rendering tests
│  ├─ Event tests
│  └─ Props tests
│
├─ FormField.test.js
├─ Badge.test.js
├─ Alert.test.js
├─ Card.test.js
│
└─ integration.test.js         ◄── API integration tests
   ├─ Signup endpoint
   ├─ Login endpoint
   ├─ Analyze endpoint
   └─ Health endpoint
```

## Build Output

```
.next/ (generated)
├─ server/           # Server-side code
├─ static/           # Static assets
│  ├─ chunks/        # Code chunks
│  └─ css/           # CSS files
└─ image-opt-cache/  # Image cache
```

## Styling Architecture

```
globals.css
├─ CSS Variables (--bg-black, --orange, etc.)
├─ @keyframes animations
│  ├─ slideIn
│  ├─ fadeIn
│  ├─ spin
│  └─ pulse
├─ Base styles (body, input, button)
├─ Utility classes
│  ├─ Button variants
│  ├─ Form states
│  └─ Animations
└─ Media queries (responsive design)

Component CSS (inline/className)
├─ Component-specific styles
├─ Tailwind classes
└─ Global CSS classes
```

## Environment & Config

```
Configuration Files:
├─ .env.local               # Local environment
├─ .env.example             # Template
├─ tsconfig.json            # TypeScript
├─ next.config.ts           # Next.js
├─ jest.config.js           # Jest
├─ jest.setup.js            # Test setup
├─ postcss.config.mjs       # PostCSS
├─ eslint.config.mjs        # ESLint
└─ package.json             # Dependencies & scripts
```

## Performance Considerations

```
Code Splitting:
├─ Route-level (automatic)
│  ├─ / (auth bundle)
│  └─ /dashboard (analysis bundle)
├─ Component-level (manual via dynamic import)
└─ Utility-level (tree-shaking)

Caching:
├─ HTTP caching (server-side)
├─ Browser caching (assets)
└─ API response caching (optional)

Optimization:
├─ CSS minification (Tailwind)
├─ JS minification (SWC)
├─ Image optimization (next/image)
└─ Font optimization (next/font)
```

## Deployment Architecture

```
Development:
localhost:3000 ◄─────────────► localhost:8000 (backend)

Production:
Vercel/AWS ◄──────────► API Server (separate deployment)
   (Frontend)              (Backend)
```

## Key Metrics

- **Total Files**: ~30 (src files + tests + docs)
- **Components**: 5 reusable
- **Custom Hooks**: 5 (useApi, useAuth, useForm, useAsync, etc.)
- **Test Files**: 7
- **Test Cases**: 39
- **Documentation Files**: 7
- **Lines of Code**: ~2000 (components + utils + tests)

## Documentation Map

```
README.md ──────────► Quick start & overview
  │
  ├─► QUICK_REFERENCE.md ──────► Common tasks & shortcuts
  ├─► API.md ──────────────────► API documentation
  ├─► TESTING.md ───────────────► Testing guide
  ├─► PERFORMANCE.md ──────────► Optimization strategies
  ├─► ACCESSIBILITY.md ────────► a11y compliance
  ├─► ENHANCEMENTS.md ─────────► What was enhanced
  └─► types.ts ────────────────► TypeScript definitions
```

---

This structure enables:
✅ Scalability (modular components)
✅ Maintainability (clear organization)
✅ Testability (isolated utilities)
✅ Performance (code-splitting ready)
✅ Developer Experience (comprehensive docs)
