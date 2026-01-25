/**
 * Tests for Badge component
 */

import React from 'react';
import { render, screen } from '@testing-library/react';
import Badge from '@/components/Badge';

describe('Badge', () => {
  test('renders Safe level badge', () => {
    render(<Badge level="Safe">Safe Message</Badge>);
    const badge = screen.getByText('Safe Message');
    expect(badge).toHaveStyle({ backgroundColor: '#10b981' });
  });

  test('renders Suspicious level badge', () => {
    render(<Badge level="Suspicious">Suspicious</Badge>);
    const badge = screen.getByText('Suspicious');
    expect(badge).toHaveStyle({ backgroundColor: '#f59e0b' });
  });

  test('renders High Risk level badge', () => {
    render(<Badge level="High Risk">High Risk</Badge>);
    const badge = screen.getByText('High Risk');
    expect(badge).toHaveStyle({ backgroundColor: '#ef4444' });
  });

  test('applies bold font weight', () => {
    const { container } = render(<Badge level="Safe">Test</Badge>);
    const span = container.querySelector('span');
    expect(span).toHaveStyle({ fontWeight: '700' });
  });

  test('has proper padding and border radius', () => {
    const { container } = render(<Badge level="Safe">Test</Badge>);
    const span = container.querySelector('span');
    expect(span).toHaveStyle({ padding: '4px 12px', borderRadius: '999px' });
  });

  test('children text is displayed', () => {
    render(<Badge level="Safe">Custom Text</Badge>);
    expect(screen.getByText('Custom Text')).toBeInTheDocument();
  });
});
