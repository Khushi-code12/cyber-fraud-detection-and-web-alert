# FraudSense Frontend

Modern, interactive fraud detection dashboard built with Next.js 16 & React 19.

## Features

✨ **Interactive UI**
- Login & signup with validation
- Real-time message analysis
- Risk score visualization (0-100)
- Smart sample messages
- Copy & clear actions
- Responsive mobile design

🎨 **Design**
- Black & orange theme
- Smooth animations (fade-in, slide-in)
- Form error states
- Risk level badges (Safe/Suspicious/High Risk)
- Toast-like alerts

🔧 **Architecture**
- Reusable components (Button, FormField, Badge, Card, Alert)
- Custom hooks (useApi, useAuth)
- Utility functions (validation, API calls)
- Component tests with Jest
- Full TypeScript config with path aliases

## Quick Start

```bash
npm install
npm run dev
```

Visit http://localhost:3000

## Environment

Create `.env.local`:
```
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

## Project Structure

```
app/                 # Next.js App Router
├── page.js         # Login/signup
├── dashboard/page.js # Analysis UI
├── layout.tsx      # Root layout
└── globals.css     # Styles & animations

components/        # Reusable UI
├── Button.js       # Generic button
├── FormField.js    # Input with validation
├── Badge.js        # Risk level badge
├── Card.js         # Content container
└── Alert.js        # Toast-like alerts

utils/            # Utilities
├── validation.js  # Form validation
└── api.js         # API calls

hooks/            # Custom hooks
└── useApi.js      # API & auth hooks

__tests__/        # Jest tests
├── validation.test.js
└── Button.test.js
```

## Scripts

```bash
npm run dev        # Development server
npm run build      # Production build
npm start          # Production mode
npm run lint       # ESLint check
npm test           # Run Jest tests
npm run test:ci    # Tests with coverage
```

## Components

### Button
```jsx
<Button onClick={handleClick} variant="secondary" disabled={false}>
  Click me
</Button>
```

### FormField
```jsx
<FormField 
  label="Email"
  type="email"
  placeholder="Enter email"
  value={value}
  onChange={handleChange}
  error={error}
  required
/>
```

### Badge
```jsx
<Badge level="High Risk">
  High Risk
</Badge>
```

### Alert
```jsx
<Alert type="success">Operation successful!</Alert>
```

### Card
```jsx
<Card>
  Content here
</Card>
```

## Utilities

### API Calls
```js
import { signup, login, analyze } from '@/utils/api';

await signup('user@example.com', 'password');
await login('user@example.com', 'password');
const result = await analyze('Check this message');
```

### Validation
```js
import { validateEmail, validatePassword } from '@/utils/validation';

validateEmail('test@example.com');    // true/false
validatePassword('securepass');       // true/false
```

## Customization

### Theme Colors
Edit `app/globals.css`:
```css
:root {
  --bg-black: #0a0a0a;
  --orange: #ff6a00;
  --orange-2: #ff8a33;
  --muted: #9e9e9e;
}
```

### Animations
```css
@keyframes slideIn {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}
```

## Testing

```bash
npm test                    # Watch mode
npm run test:ci             # CI mode with coverage
```

Tests cover:
- Form validation
- Component rendering
- User interactions

## Performance

- Next.js Turbopack for fast builds
- Path aliases (`@/*`) for clean imports
- Component-level code splitting
- Responsive images

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers

## Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md)

## License

MIT

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
# or
bun dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

Environment variables

- Create a `.env.local` file at the project root (this is ignored by git). You can copy from `.env.local.example`.
- Set `NEXT_PUBLIC_API_URL` to your backend URL (e.g. `http://127.0.0.1:8000`).

This allows the frontend to use different backend endpoints per environment.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.
