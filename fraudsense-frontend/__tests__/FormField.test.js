/**
 * Tests for FormField component
 */

import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import FormField from '@/components/FormField';

describe('FormField', () => {
  test('renders label and input', () => {
    render(
      <FormField
        label="Email"
        type="email"
        placeholder="Enter email"
      />
    );

    expect(screen.getByText('Email')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Enter email')).toBeInTheDocument();
  });

  test('displays required asterisk', () => {
    render(
      <FormField
        label="Password"
        required={true}
      />
    );

    const label = screen.getByText(/Password/);
    expect(label.innerHTML).toContain('*');
  });

  test('shows error message when provided', () => {
    render(
      <FormField
        label="Email"
        error="Invalid email format"
      />
    );

    expect(screen.getByText('Invalid email format')).toBeInTheDocument();
  });

  test('calls onChange handler', () => {
    const handleChange = jest.fn();
    render(
      <FormField
        label="Username"
        onChange={handleChange}
      />
    );

    const input = screen.getByPlaceholderText('');
    fireEvent.change(input, { target: { value: 'testuser' } });

    expect(handleChange).toHaveBeenCalled();
  });

  test('applies error styling when error prop exists', () => {
    const { container } = render(
      <FormField
        label="Email"
        error="Invalid"
      />
    );

    const input = container.querySelector('input');
    expect(input).toHaveStyle({ borderColor: '#ff6a6a' });
  });

  test('accepts custom className', () => {
    const { container } = render(
      <FormField
        label="Test"
        className="custom-class"
      />
    );

    const input = container.querySelector('input');
    expect(input).toHaveClass('custom-class');
  });

  test('supports different input types', () => {
    const { container } = render(
      <FormField
        label="Password"
        type="password"
      />
    );

    const input = container.querySelector('input');
    expect(input).toHaveAttribute('type', 'password');
  });
});
