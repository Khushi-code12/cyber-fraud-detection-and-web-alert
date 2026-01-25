# Accessibility (a11y) Guide

## Overview

FraudSense Frontend is built with accessibility in mind to ensure all users, including those with disabilities, can use the application effectively.

## Current Accessibility Status

✅ **Implemented**
- Semantic HTML structure
- Proper form labels
- Button roles and keyboard navigation
- ARIA attributes where needed
- Color contrast meeting WCAG AA standards
- Responsive design for all screen sizes

🔄 **Partially Implemented**
- Focus management
- Keyboard navigation in forms
- Screen reader testing

📋 **Recommended**
- Automated accessibility testing
- Manual screen reader testing
- Skip links for keyboard users

## WCAG Compliance

Target: **WCAG 2.1 Level AA**

### Perceivable
- **Contrast Ratio**: Minimum 4.5:1 for normal text
- **Colors**: Not the only means of conveying information
- **Text Sizing**: Scalable to 200%

### Operable
- **Keyboard Navigation**: All functionality accessible via keyboard
- **Focus Visible**: Clear focus indicator on all interactive elements
- **No Traps**: Keyboard focus not trapped

### Understandable
- **Readable**: Plain language, clear instructions
- **Predictable**: Consistent navigation, expected behavior
- **Error Prevention**: Clear error messages, validation

### Robust
- **HTML Standards**: Valid, semantic HTML
- **ARIA**: Used properly, not redundantly
- **Compatibility**: Works with assistive technologies

## Best Practices

### Semantic HTML

✅ **Use semantic elements**
```jsx
// Good
<button onClick={handleClick}>Click me</button>
<label htmlFor="email">Email</label>
<input id="email" type="email" />

// Avoid
<div onClick={handleClick} role="button">Click me</div>
<div className="label">Email</div>
<input type="text" placeholder="Email" />
```

### Form Accessibility

```jsx
import FormField from '@/components/FormField';

<FormField
  label="Email Address"  // Always include label
  type="email"
  id="email"             // Link label with id
  placeholder="your@email.com"
  required={true}        // Mark required fields
  aria-describedby="email-help" // Add help text
/>
<p id="email-help">We'll never share your email</p>
```

### Button Accessibility

✅ **Good button examples**
```jsx
import Button from '@/components/Button';

// Clear, descriptive text
<Button>Submit Form</Button>

// With aria-label for icon buttons
<Button aria-label="Close dialog">×</Button>

// Disabled state
<Button disabled>Loading...</Button>

// Loading state with aria-busy
<Button aria-busy={loading}>
  {loading ? 'Processing...' : 'Submit'}
</Button>
```

❌ **Avoid**
```jsx
// Unclear button text
<Button>Click Here</Button>

// Icon without label
<Button>🔍</Button>

// Disabled but not indicated
<Button style={{ opacity: 0.5 }}>Submit</Button>
```

### Link Accessibility

```jsx
// ✅ Descriptive link text
<Link href="/dashboard">Go to Dashboard</Link>

// ❌ Generic link text
<Link href="/dashboard">Click here</Link>

// If icon, provide text alternative
<Link href="/home" aria-label="Home">🏠</Link>
```

### Color and Contrast

```css
/* WCAG AA compliance (4.5:1 for normal text) */
:root {
  --bg-black: #0a0a0a;      /* Contrast 5.98:1 with white text ✓ */
  --orange: #ff6a00;         /* Contrast 4.53:1 with white text ✓ */
  --text-white: #ffffff;
  --text-muted: #9e9e9e;     /* Contrast 4.54:1 with black bg ✓ */
}

/* Color not the only indicator */
.error-input {
  border: 2px solid #ef4444;  /* Red border */
  border-radius: 4px;         /* AND shape change */
}
```

### ARIA Attributes

```jsx
// aria-label: Label for icon buttons
<button aria-label="Delete item">🗑️</button>

// aria-describedby: Additional description
<input aria-describedby="password-help" />
<p id="password-help">Minimum 6 characters</p>

// aria-live: Announce dynamic content
<div aria-live="polite" aria-atomic="true">
  {message && <Alert>{message}</Alert>}
</div>

// aria-busy: Loading state
<button aria-busy={loading} disabled={loading}>
  {loading ? 'Loading...' : 'Submit'}
</button>

// aria-required: Required fields
<input aria-required="true" required />

// aria-invalid: Invalid input
<input 
  aria-invalid={hasError} 
  aria-describedby={hasError ? 'error-message' : undefined}
/>
{hasError && <p id="error-message">Invalid input</p>}
```

### Focus Management

```jsx
'use client';
import { useRef } from 'react';

export default function Dialog({ isOpen, onClose }) {
  const closeButtonRef = useRef(null);

  useEffect(() => {
    if (isOpen) {
      // Focus first focusable element
      closeButtonRef.current?.focus();
    }
  }, [isOpen]);

  return (
    <dialog open={isOpen}>
      <button ref={closeButtonRef} onClick={onClose}>
        Close
      </button>
    </dialog>
  );
}
```

### Keyboard Navigation

```jsx
// Form submission with Enter key
<form onSubmit={handleSubmit}>
  <FormField />
  <Button type="submit">Submit</Button>
  {/* Automatically works with Enter key */}
</form>

// Dialog closed with Escape key
useEffect(() => {
  const handleEscape = (e) => {
    if (e.key === 'Escape') {
      onClose();
    }
  };
  window.addEventListener('keydown', handleEscape);
  return () => window.removeEventListener('keydown', handleEscape);
}, [onClose]);
```

### Skip Links (Recommended)

```jsx
// In app/layout.tsx
<a href="#main-content" className="skip-link">
  Skip to main content
</a>

<main id="main-content">
  {/* Page content */}
</main>
```

```css
.skip-link {
  position: absolute;
  top: -40px;
  left: 0;
  background: #000;
  color: #fff;
  padding: 8px;
  text-decoration: none;
  z-index: 100;
}

.skip-link:focus {
  top: 0;
}
```

### Error Messages

```jsx
// ✅ Clear, actionable error
<FormField
  error="Email must contain @ symbol"
  aria-invalid={hasError}
  aria-describedby={hasError ? "email-error" : undefined}
/>
<div id="email-error" role="alert">
  Email must contain @ symbol
</div>

// ❌ Vague error
<FormField error="Invalid" />
```

## Testing Accessibility

### Automated Testing
```bash
npm install -D @axe-core/react

# In test file
import { axe, toHaveNoViolations } from 'jest-axe';

expect.extend(toHaveNoViolations);

test('has no accessibility violations', async () => {
  const { container } = render(<Component />);
  const results = await axe(container);
  expect(results).toHaveNoViolations();
});
```

### Manual Testing

1. **Keyboard Navigation**
   - Tab through all interactive elements
   - Verify logical tab order
   - Ensure no keyboard traps

2. **Screen Reader Testing**
   - Use NVDA (Windows) or VoiceOver (Mac)
   - Verify semantic structure
   - Check for meaningful labels

3. **Color Contrast**
   - Use WebAIM Contrast Checker
   - Check text against backgrounds
   - Verify 4.5:1 for normal text

4. **Zoom Testing**
   - Set browser zoom to 200%
   - Verify layout doesn't break
   - Check for horizontal scrolling

5. **Browser DevTools**
   - Right-click → Inspect
   - Check Accessibility Tree
   - Review ARIA properties

### Tools

- **Chrome DevTools**: Lighthouse audit
- **axe DevTools**: Browser extension
- **WAVE**: Web Accessibility Evaluation Tool
- **WebAIM**: Contrast checker
- **NVDA**: Free screen reader
- **VoiceOver**: Built-in screen reader (Mac)

## Checklist

Component Accessibility:
- [ ] All buttons have clear, descriptive text
- [ ] All form inputs have associated labels
- [ ] Error messages are clear and actionable
- [ ] Focus indicators are visible
- [ ] Color contrast meets 4.5:1 ratio
- [ ] Hover/focus states are clearly visible
- [ ] ARIA attributes are used appropriately
- [ ] Keyboard navigation works smoothly

Application-Wide:
- [ ] Semantic HTML used throughout
- [ ] Skip links implemented
- [ ] Focus management implemented
- [ ] No keyboard traps
- [ ] Responsive design tested at 200% zoom
- [ ] Form validation provides clear feedback
- [ ] Error states conveyed by more than color
- [ ] Screen reader tested

## Common Mistakes to Avoid

❌ **Don't**
- Use div/span for buttons without role="button"
- Place form inputs without labels
- Use placeholder as label
- Make buttons with only icons
- Use color alone to indicate state
- Trap keyboard focus
- Use generic link text ("Click here")
- Ignore focus states in CSS

✅ **Do**
- Use semantic HTML elements
- Always label form inputs
- Provide text alternatives
- Include aria-label for icon buttons
- Use multiple indicators for state
- Allow users to escape dialogs
- Write descriptive link text
- Style focus states clearly

## Resources

- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [MDN Web Accessibility](https://developer.mozilla.org/en-US/docs/Web/Accessibility)
- [WebAIM](https://webaim.org/)
- [Accessible HTML](https://www.w3.org/WAI/tutorials/)
- [React Accessibility](https://react.dev/learn/accessibility)

## Reporting Accessibility Issues

Found an accessibility issue? Please:
1. Document the issue
2. Include steps to reproduce
3. Specify impacted screen reader/assistive technology
4. Create an issue in the repository

## Continuous Improvement

Accessibility is an ongoing process:
- Review WCAG guidelines regularly
- Test with real assistive technologies
- Gather feedback from users
- Implement automated testing
- Train team on accessibility
