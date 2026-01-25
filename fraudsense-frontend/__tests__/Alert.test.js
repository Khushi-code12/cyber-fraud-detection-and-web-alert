/**
 * Tests for Alert component
 */

import React from 'react';
import { render, screen } from '@testing-library/react';
import Alert from '@/components/Alert';

describe('Alert', () => {
  test('renders success alert', () => {
    render(<Alert type="success">Operation successful!</Alert>);
    expect(screen.getByText('Operation successful!')).toBeInTheDocument();
  });

  test('renders error alert', () => {
    render(<Alert type="error">An error occurred</Alert>);
    expect(screen.getByText('An error occurred')).toBeInTheDocument();
  });

  test('renders warning alert', () => {
    render(<Alert type="warning">Warning message</Alert>);
    expect(screen.getByText('Warning message')).toBeInTheDocument();
  });

  test('renders info alert', () => {
    render(<Alert type="info">Information</Alert>);
    expect(screen.getByText('Information')).toBeInTheDocument();
  });

  test('success alert has correct colors', () => {
    const { container } = render(<Alert type="success">Success</Alert>);
    const alert = container.querySelector('div');
    expect(alert).toHaveStyle({
      backgroundColor: 'rgba(16, 185, 129, 0.1)',
      borderColor: '#10b981',
    });
  });

  test('error alert has correct colors', () => {
    const { container } = render(<Alert type="error">Error</Alert>);
    const alert = container.querySelector('div');
    expect(alert).toHaveStyle({
      backgroundColor: 'rgba(239, 68, 68, 0.1)',
      borderColor: '#ef4444',
    });
  });

  test('alert has animation class', () => {
    const { container } = render(<Alert type="success">Animated</Alert>);
    const alert = container.querySelector('div');
    expect(alert).toHaveClass('slideIn');
  });

  test('displays correct icon for each type', () => {
    const { rerender, container } = render(<Alert type="success">Success</Alert>);
    let alert = container.querySelector('div');
    expect(alert.textContent).toContain('✓');

    rerender(<Alert type="error">Error</Alert>);
    alert = container.querySelector('div');
    expect(alert.textContent).toContain('✕');

    rerender(<Alert type="warning">Warning</Alert>);
    alert = container.querySelector('div');
    expect(alert.textContent).toContain('!');

    rerender(<Alert type="info">Info</Alert>);
    alert = container.querySelector('div');
    expect(alert.textContent).toContain('ℹ');
  });
});
