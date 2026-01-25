# Frontend Testing Guide

## Overview

FraudSense Frontend uses Jest and React Testing Library for comprehensive test coverage.

## Setup

```bash
npm install --save-dev jest @testing-library/react @testing-library/jest-dom
```

Jest configuration in `jest.config.js` and setup in `jest.setup.js`.

## Running Tests

```bash
# Watch mode (recommended for development)
npm test

# Single run with coverage
npm run test:ci

# Run specific test file
npm test Button.test.js

# Run tests matching pattern
npm test -- --testNamePattern="Button"

# Run tests in coverage mode with report
npm run test:ci -- --coverage
```

## Test Files

| Test File | Coverage |
|-----------|----------|
| `validation.test.js` | Email, password, message validation |
| `Button.test.js` | Button component rendering & interaction |
| `FormField.test.js` | Form input with validation display |
| `Badge.test.js` | Risk level badge variants |
| `Alert.test.js` | Alert component with types |
| `Card.test.js` | Card container component |
| `integration.test.js` | API endpoint mocking |

## Writing Tests

### Basic Component Test
```jsx
import { render, screen } from '@testing-library/react';
import Button from '@/components/Button';

describe('Button', () => {
  test('renders with text', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });
});
```

### Testing User Interactions
```jsx
import { render, screen, fireEvent } from '@testing-library/react';
import Button from '@/components/Button';

test('calls onClick handler', () => {
  const handleClick = jest.fn();
  render(<Button onClick={handleClick}>Click</Button>);
  
  fireEvent.click(screen.getByText('Click'));
  expect(handleClick).toHaveBeenCalled();
});
```

### Testing Form Input
```jsx
import { render, screen, fireEvent } from '@testing-library/react';
import FormField from '@/components/FormField';

test('updates value on input', () => {
  const handleChange = jest.fn();
  render(
    <FormField
      label="Email"
      onChange={handleChange}
    />
  );
  
  const input = screen.getByRole('textbox');
  fireEvent.change(input, { target: { value: 'test@example.com' } });
  
  expect(handleChange).toHaveBeenCalled();
});
```

### Testing Error States
```jsx
test('shows error message', () => {
  render(
    <FormField
      label="Email"
      error="Invalid email"
    />
  );
  
  expect(screen.getByText('Invalid email')).toBeInTheDocument();
});
```

### Testing with Async
```jsx
import { render, screen, waitFor } from '@testing-library/react';

test('loads and displays data', async () => {
  global.fetch = jest.fn(() =>
    Promise.resolve({
      json: () => Promise.resolve({ score: 50 })
    })
  );

  render(<MyComponent />);
  
  const element = await waitFor(() => 
    screen.getByText('Score: 50')
  );
  
  expect(element).toBeInTheDocument();
});
```

## Mocking

### Mock Functions
```jsx
const mockFunction = jest.fn();
mockFunction.mockReturnValue('value');
mockFunction.mockResolvedValue({ data: 'test' });
```

### Mock Modules
```jsx
jest.mock('@/utils/api', () => ({
  signup: jest.fn(),
  login: jest.fn(),
  analyze: jest.fn()
}));
```

### Mock Next.js Router
```jsx
jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: jest.fn(),
    back: jest.fn()
  })
}));
```

## Common Queries

### By Text
```jsx
screen.getByText('Click me');
screen.queryByText('Not found'); // Returns null if not found
screen.getAllByText('Multiple');
```

### By Role
```jsx
screen.getByRole('button', { name: /click/i });
screen.getByRole('textbox');
screen.getByRole('heading', { level: 1 });
```

### By Label
```jsx
screen.getByLabelText('Email');
```

### By Placeholder
```jsx
screen.getByPlaceholderText('Enter email');
```

### Container Query
```jsx
const { container } = render(<Component />);
container.querySelector('input');
container.querySelector('.css-class');
```

## Best Practices

1. **Test behavior, not implementation**
   - ❌ Don't test internal state
   - ✅ Test what user sees and does

2. **Use semantic queries**
   - ✅ `getByRole('button')` 
   - ❌ `getByTestId('submit-btn')`

3. **Test error cases**
   - Test validation errors
   - Test API errors
   - Test edge cases

4. **Mock external dependencies**
   - Mock API calls
   - Mock router navigation
   - Mock localStorage

5. **Meaningful test names**
   ```jsx
   // ❌ Bad
   test('it works', () => {});
   
   // ✅ Good
   test('displays error message when email is invalid', () => {});
   ```

6. **Use beforeEach for setup**
   ```jsx
   beforeEach(() => {
     global.fetch = jest.fn();
     localStorage.clear();
   });
   ```

7. **Test accessibility**
   ```jsx
   test('button is keyboard accessible', () => {
     render(<Button>Click</Button>);
     const button = screen.getByRole('button');
     expect(button).not.toHaveAttribute('disabled');
   });
   ```

## Debugging Tests

### Print element
```jsx
render(<Component />);
screen.debug(); // Prints DOM tree
```

### Use testing playground
```jsx
screen.logTestingPlaygroundURL(); // Print URL to testing playground
```

### Check if element exists
```jsx
expect(screen.queryByText('Text')).not.toBeInTheDocument();
```

## Coverage

View coverage report:
```bash
npm run test:ci -- --coverage
```

Coverage file in `coverage/lcov-report/index.html`.

Target: **>80% statement coverage**

Currently covered:
- Validation utilities (100%)
- Button component (100%)
- FormField component (90%)
- Badge component (95%)
- Alert component (90%)
- Card component (85%)

## Continuous Integration

Tests run in CI via GitHub Actions. See `.github/workflows/test.yml`:
- Runs `npm test -- --coverage` for all tests
- Generates coverage report
- Fails build if tests fail

## Resources

- [Jest Docs](https://jestjs.io/)
- [Testing Library Docs](https://testing-library.com/)
- [React Testing Best Practices](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library)

## Troubleshooting

### "Cannot find module '@/components/Button'"
- Check path alias in `jest.config.js`
- Ensure file exists

### "ReferenceError: fetch is not defined"
- Check `jest.setup.js` for fetch mock
- Mock fetch in test: `global.fetch = jest.fn()`

### "useRouter is not defined"
- Mock `next/navigation` in setup or test
- Don't use router in pure components

### Tests timeout
- Increase Jest timeout: `jest.setTimeout(10000)`
- Check for unresolved promises
