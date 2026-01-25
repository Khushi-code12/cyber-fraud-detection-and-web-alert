# Quick Reference Guide

A fast lookup guide for common tasks in FraudSense Frontend.

## 🚀 Getting Started

```bash
# First time
npm install
cp .env.example .env.local

# Development
npm run dev                # Start dev server
npm run lint              # Fix linting issues
npm run format            # Format code

# Testing
npm test                  # Run tests (watch mode)
npm run test:ci           # Run tests with coverage

# Production
npm run build             # Build
npm start                 # Start server
```

## 📁 File Locations

| Feature | Location |
|---------|----------|
| Pages | `app/` |
| Components | `components/` |
| API Calls | `utils/api.js` |
| Validation | `utils/validation.js` |
| Hooks | `hooks/` |
| Tests | `__tests__/` |
| Styles | `app/globals.css` |
| Types | `types.ts` |

## 🎯 Common Tasks

### Create a New Component

```jsx
// components/MyComponent.js
'use client';

export default function MyComponent({ prop1, prop2 }) {
  return <div>{prop1}</div>;
}
```

Add to `components/index.js` for easier imports:
```js
export { default as MyComponent } from './MyComponent';
```

### Add a New API Endpoint

```jsx
// In utils/api.js
export async function myEndpoint(param1) {
  return apiCall('/my-endpoint', 'POST', { param1 });
}

// In component
import { myEndpoint } from '@/utils/api';
const result = await myEndpoint(value);
```

### Create a New Test

```jsx
// __tests__/MyComponent.test.js
import { render, screen } from '@testing-library/react';
import MyComponent from '@/components/MyComponent';

describe('MyComponent', () => {
  test('renders correctly', () => {
    render(<MyComponent prop1="test" />);
    expect(screen.getByText('test')).toBeInTheDocument();
  });
});
```

### Use a Custom Hook

```jsx
import { useForm } from '@/hooks/useForm';

export default function MyForm() {
  const { values, errors, handleChange, handleSubmit } = useForm(
    { email: '', password: '' },
    async (values) => {
      await submitForm(values);
    }
  );

  return (
    <form onSubmit={handleSubmit}>
      {/* form fields */}
    </form>
  );
}
```

### Add Validation

```jsx
import { validateEmail, validatePassword } from '@/utils/validation';

// Use in component
const emailError = validateEmail(email) ? null : 'Invalid email';
```

### Make an API Call

```jsx
import { useApi } from '@/hooks/useApi';
import { analyze } from '@/utils/api';

export default function MyComponent() {
  const { loading, error, call } = useApi();

  const handleAnalyze = async (text) => {
    const result = await call(analyze, text);
    console.log(result);
  };

  return (
    <button onClick={() => handleAnalyze('test')}>
      {loading ? 'Loading...' : 'Analyze'}
    </button>
  );
}
```

## 🎨 Styling

### Colors
```css
/* In globals.css or component */
--bg-black: #0a0a0a;    /* Main background */
--orange: #ff6a00;       /* Primary accent */
--orange-2: #ff8a33;     /* Secondary accent */
--muted: #9e9e9e;        /* Secondary text */
```

### Common Patterns
```css
/* Button style */
background: var(--orange);
color: white;
padding: 12px 24px;
border-radius: 8px;
border: none;
cursor: pointer;
transition: all 0.3s ease;

/* Hover effect */
&:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(255, 106, 0, 0.3);
}

/* Focus/Disabled */
&:focus {
  outline: 2px solid var(--orange);
  outline-offset: 2px;
}

&:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
```

### Animations
```css
/* Built-in animations */
@keyframes slideIn { }    /* For modals, alerts */
@keyframes fadeIn { }     /* For content */
@keyframes spin { }       /* For loaders */
@keyframes pulse { }      /* For placeholders */

/* Usage */
animation: slideIn 0.3s ease;
```

## 📝 Component Props

### Button
```jsx
<Button 
  onClick={handleClick}
  variant="primary"  // or "secondary"
  disabled={false}
  type="button"      // or "submit", "reset"
  className="custom"
>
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
  onBlur={handleBlur}
  error={error}
  required
/>
```

### Badge
```jsx
<Badge level="Safe">Safe</Badge>
<Badge level="Suspicious">Suspicious</Badge>
<Badge level="High Risk">High Risk</Badge>
```

### Alert
```jsx
<Alert type="success">Success message</Alert>
<Alert type="error">Error message</Alert>
<Alert type="warning">Warning message</Alert>
<Alert type="info">Info message</Alert>
```

### Card
```jsx
<Card>
  <h2>Title</h2>
  <p>Content</p>
</Card>
```

## 🔍 Debugging

### Check Element in Browser
```jsx
const { debug } = render(<Component />);
debug(); // Prints DOM tree
```

### Check Test Rendering
```jsx
const { container } = render(<Component />);
console.log(container.innerHTML); // Check HTML
```

### See Mocked Calls
```jsx
const mockFunction = jest.fn();
expect(mockFunction).toHaveBeenCalled();
expect(mockFunction).toHaveBeenCalledWith(arg1, arg2);
console.log(mockFunction.mock.calls); // See all calls
```

## 🧪 Testing Shortcuts

```jsx
// Common assertions
expect(element).toBeInTheDocument();
expect(element).toHaveClass('active');
expect(element).toHaveAttribute('disabled');
expect(element).toHaveStyle({ color: 'red' });
expect(element).toBeVisible();

// Events
fireEvent.click(button);
fireEvent.change(input, { target: { value: 'text' } });
fireEvent.submit(form);

// Async
await waitFor(() => expect(element).toBeInTheDocument());
await userEvent.type(input, 'text');
```

## 🚨 Common Errors

### "Cannot find module '@/components/Button'"
**Solution**: Check path aliases in `jest.config.js` and `tsconfig.json`

### "useRouter is not defined"
**Solution**: Mock router in test: `jest.mock('next/navigation')`

### "fetch is not defined"
**Solution**: Ensure `jest.setup.js` includes fetch mock

### "Invalid <Link> with <a> child"
**Solution**: Remove nested `<a>` or `<button>` from Link component

### "Component not re-rendering"
**Solution**: Check if state is being updated correctly, not mutated

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Overview & quick start |
| `API.md` | API reference |
| `TESTING.md` | Testing guide |
| `PERFORMANCE.md` | Optimization |
| `ACCESSIBILITY.md` | a11y guidelines |
| `types.ts` | TypeScript definitions |
| `ENHANCEMENTS.md` | Enhancement summary |

## 🔗 Useful Links

- [Next.js Docs](https://nextjs.org/docs)
- [React Docs](https://react.dev)
- [Jest Docs](https://jestjs.io)
- [Testing Library](https://testing-library.com)
- [Tailwind CSS](https://tailwindcss.com)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

## 💡 Best Practices

✅ **Do**
- Use components for reusability
- Write tests alongside code
- Use TypeScript types
- Keep components small
- Use meaningful variable names
- Add comments for complex logic
- Use semantic HTML

❌ **Don't**
- Hard-code values (use env vars)
- Skip error handling
- Nest components deeply
- Leave console.log in code
- Make components too large
- Skip accessibility
- Ignore test failures

## 🎯 Performance Tips

- Use `useCallback` for event handlers
- Use `useMemo` for expensive computations
- Lazy load heavy components
- Optimize images with `next/image`
- Use dynamic imports for code splitting

## 📞 Support

Questions? Check:
1. Documentation files first
2. Test files for examples
3. Component source code
4. GitHub issues

---

**Last Updated**: 2024
**Version**: 1.0.0
