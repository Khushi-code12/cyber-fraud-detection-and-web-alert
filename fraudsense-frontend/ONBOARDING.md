# Developer Onboarding Guide

Welcome to FraudSense! This guide will help you get up to speed quickly.

## Day 1: Setup & Understanding

### Morning: Environment Setup (1-2 hours)

1. **Clone the Repository**
   ```bash
   cd d:\Project\fraud
   ```

2. **Install Dependencies**
   ```bash
   cd fraudsense-frontend
   npm install
   ```

3. **Configure Environment**
   ```bash
   # Copy environment template
   copy .env.example .env.local
   
   # Or create manually:
   # NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
   ```

4. **Start Development Server**
   ```bash
   npm run dev
   # Open http://localhost:3000
   ```

5. **Verify Setup**
   - See login page
   - No errors in console
   - Try signup (will fail without backend)

### Afternoon: Project Overview (2-3 hours)

1. **Read Core Documentation**
   - [README.md](README.md) (10 min) - Project overview
   - [ARCHITECTURE.md](ARCHITECTURE.md) (20 min) - System design
   - [QUICK_REFERENCE.md](QUICK_REFERENCE.md) (15 min) - Quick lookup

2. **Understand the Codebase**
   - Browse `app/` folder
   - Look at `components/` folder
   - Check `utils/` and `hooks/` files
   - Review test files in `__tests__/`

3. **Key File Review**
   - `app/page.js` - Login/signup page
   - `app/dashboard/page.js` - Analysis page
   - `utils/api.js` - API calls
   - `utils/validation.js` - Form rules

### Evening: First Task

Choose one:
- [ ] Run tests: `npm test`
- [ ] Create a simple component modification
- [ ] Read through one complete component

## Day 2: Deeper Dive

### Morning: Testing (2 hours)

1. **Read [TESTING.md](TESTING.md)**
   - Testing setup
   - How to write tests
   - Running tests

2. **Run Tests**
   ```bash
   npm test                    # Watch mode
   npm run test:coverage       # With report
   ```

3. **Examine Test Files**
   - Open `__tests__/Button.test.js`
   - Open `__tests__/validation.test.js`
   - Understand patterns

4. **Write First Test**
   - Create simple utility test
   - Run it successfully
   - Understand test structure

### Afternoon: Building Components (3 hours)

1. **Study Existing Components**
   - Button.js (simple, straightforward)
   - FormField.js (with props & logic)
   - Alert.js (with variants)

2. **Review Component Patterns**
   - Props interface
   - Styling approach
   - Error handling
   - Accessibility features

3. **Task: Modify a Component**
   - Add a new prop to Button
   - Update test file
   - Verify it works

## Day 3: Real Work

### Morning: Code Review (1 hour)

- [ ] Review one complete feature end-to-end
- [ ] Trace data flow from page to API
- [ ] Understand state management

### Afternoon: Tackle First Ticket (3-4 hours)

Suggested easy tasks for first day:
1. Fix a bug in a component
2. Add a new test case
3. Improve a component's styling
4. Update documentation
5. Refactor a utility function

## Weekly Checklist

### Week 1
- [ ] Environment setup complete
- [ ] Can run dev server
- [ ] Tests passing
- [ ] Understand architecture
- [ ] Completed first task
- [ ] Familiar with components
- [ ] Know where to find documentation

### Week 2
- [ ] Written new component/feature
- [ ] Added tests for work
- [ ] Familiar with all npm scripts
- [ ] Participated in code review
- [ ] Debugged an issue
- [ ] Optimized something
- [ ] Know TypeScript types

### Week 3
- [ ] Leading small features
- [ ] Mentoring others
- [ ] Contributing to docs
- [ ] Performance improvements
- [ ] a11y improvements
- [ ] Familiar with entire codebase

### Week 4
- [ ] Full contributor
- [ ] Can pick up complex tasks
- [ ] Architectural understanding
- [ ] Familiar with all tools

## Essential Commands

Bookmark these:

```bash
# Development
npm run dev                 # Start dev server
npm run lint               # Fix linting issues
npm run format             # Auto-format code

# Testing
npm test                   # Run tests (watch)
npm run test:coverage      # Coverage report

# Building
npm run build              # Production build
npm start                  # Run production

# Utilities
npm run type-check         # Check types
npm run clean              # Clean all artifacts
```

## Project Structure at a Glance

```
fraudsense-frontend/
├── 📁 app/                  # Pages
├── 📁 components/           # Reusable UI
├── 📁 hooks/                # Custom hooks
├── 📁 utils/                # Utilities
├── 📁 __tests__/            # Tests
└── 📄 types.ts              # Type definitions
```

## Key Technologies

- **Next.js 16** - React framework
- **React 19** - UI library
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Jest** - Testing
- **FastAPI** - Backend (external)

## Important Concepts

### Components
Think: "Reusable UI pieces"
- Button, FormField, Card, Badge, Alert
- Props for customization
- Styling with CSS classes

### Hooks
Think: "State management patterns"
- useApi - Handle API calls
- useAuth - Authentication
- useForm - Form state
- useState, useEffect - React hooks

### Utils
Think: "Helper functions"
- api.js - API calls
- validation.js - Form validation

### Types
Think: "Shape of data"
- Request/response formats
- Component prop interfaces
- State structures

## Common Tasks

### Build a New Component
1. Create file in `components/`
2. Write component code
3. Export it
4. Create test file
5. Add tests
6. Use in page

### Make an API Call
1. Add function to `utils/api.js`
2. Use in component with `useApi` hook
3. Handle loading/error states
4. Test with mocked responses

### Add Form Validation
1. Add validator to `utils/validation.js`
2. Use in component with `useForm` hook
3. Display errors in FormField
4. Test validation logic

### Add a Test
1. Create file in `__tests__/`
2. Import component/utility
3. Write test cases
4. Run with `npm test`
5. Verify passes

## Debugging Tips

### Browser DevTools
```
F12 or Ctrl+Shift+I
```
- Check console for errors
- Inspect elements
- Check network requests

### Next.js DevTools
```
http://localhost:3000
(Error overlays show on any error)
```

### React DevTools Extension
- Install from Chrome Web Store
- Inspect component state
- Track prop changes

### Terminal Debugging
```bash
npm run test:debug      # Node inspector
npm run type-check      # TypeScript errors
npm run lint:check      # Linting issues
```

## Code Review Checklist

When reviewing code, check:
- [ ] Follows existing patterns
- [ ] Has tests
- [ ] Passes linting
- [ ] TypeScript types correct
- [ ] Accessible (semantic HTML, ARIA)
- [ ] Comments for complex logic
- [ ] No console.logs
- [ ] Performance considered

## When You're Stuck

1. **Check Documentation**
   - [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for common tasks
   - [API.md](API.md) for API usage
   - [TESTING.md](TESTING.md) for testing

2. **Look at Examples**
   - Find similar component
   - Check test files
   - Review pages

3. **Use IDE**
   - TypeScript will highlight issues
   - Linter shows problems
   - Search for similar code

4. **Run Tests**
   - Tests verify your understanding
   - See how things are used
   - Catch errors early

5. **Ask for Help**
   - No question is dumb
   - Better to ask than guess wrong
   - Document and share answers

## Performance Tips

- Don't optimize prematurely
- Use DevTools to identify bottlenecks
- Follow React best practices
- Test performance impact
- Document optimization decisions

## Accessibility Reminders

- Always use semantic HTML
- Label form inputs
- Keyboard navigation works
- Color isn't only indicator
- Test with screen readers

## Security Considerations

- Never commit `.env.local` with secrets
- Validate all inputs
- Use environment variables for sensitive data
- Report security issues privately
- Keep dependencies updated

## Team Resources

| Resource | Location |
|----------|----------|
| Documentation | README.md, API.md, etc. |
| Code Examples | __tests__/ directory |
| Types | types.ts file |
| Architecture | ARCHITECTURE.md |
| Performance Tips | PERFORMANCE.md |

## What Success Looks Like

After this onboarding, you should:

✅ Run dev server without issues
✅ Understand project structure
✅ Write a simple component
✅ Write tests for your code
✅ Fix/improve something
✅ Understand data flow
✅ Know where to find answers
✅ Feel comfortable asking questions

## 30-Day Goals

### Week 1
- Environment working
- Understand basics
- First contribution

### Week 2
- Write multiple features
- Comfortable with testing
- No blockers

### Week 3
- Complex features
- Help others
- Improve documentation

### Week 4
- Lead features
- Mentor others
- Own areas of code

## Frequently Asked Questions

**Q: How do I run the tests?**
A: `npm test` for watch mode, `npm run test:coverage` for report

**Q: Where's the API documentation?**
A: See [API.md](API.md)

**Q: How do I debug?**
A: Browser DevTools (F12), Terminal output, React DevTools extension

**Q: How do I add a new component?**
A: Create file in `components/`, write component, add tests, use in page

**Q: Where do I put validation?**
A: Add to `utils/validation.js`

**Q: How do I make API calls?**
A: Add function to `utils/api.js`, use with `useApi` hook

**Q: What's the branching strategy?**
A: Ask your team lead

**Q: How do I deploy?**
A: Ask your team or check docs (TBD)

## Next Steps

1. ✅ Complete all onboarding steps
2. ✅ Set up your development environment
3. ✅ Run tests successfully
4. ✅ Make your first contribution
5. ✅ Get code reviewed
6. ✅ Celebrate! 🎉

## Final Checklist

Before considering onboarding complete:
- [ ] Dev server runs
- [ ] Tests pass
- [ ] Can modify a component
- [ ] Can write a test
- [ ] Understand data flow
- [ ] Know main npm commands
- [ ] Found documentation helpful
- [ ] Know where to ask questions
- [ ] Made first contribution
- [ ] Got positive code review

---

**Welcome to the team!**

You're now ready to start building FraudSense. The team is here to help if you get stuck. Don't hesitate to ask questions - we all benefit from sharing knowledge.

Happy coding! 🚀
