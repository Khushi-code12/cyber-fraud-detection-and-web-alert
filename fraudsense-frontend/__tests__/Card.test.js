/**
 * Tests for Card component
 */

import React from 'react';
import { render, screen } from '@testing-library/react';
import Card from '@/components/Card';

describe('Card', () => {
  test('renders children', () => {
    render(
      <Card>
        <div>Card content</div>
      </Card>
    );
    expect(screen.getByText('Card content')).toBeInTheDocument();
  });

  test('applies Card styling', () => {
    const { container } = render(
      <Card>
        Content
      </Card>
    );
    const card = container.querySelector('div');
    expect(card).toHaveStyle({
      margin: '16px',
      padding: '16px',
      borderRadius: '12px',
      border: '1px solid #333',
      backgroundColor: 'rgba(0, 0, 0, 0.4)',
    });
  });

  test('supports custom className', () => {
    const { container } = render(
      <Card className="custom-card">
        Content
      </Card>
    );
    const card = container.querySelector('div');
    expect(card).toHaveClass('custom-card');
  });

  test('supports custom style prop', () => {
    const { container } = render(
      <Card style={{ padding: '24px' }}>
        Content
      </Card>
    );
    const card = container.querySelector('div');
    expect(card).toHaveStyle({ padding: '24px' });
  });

  test('can contain multiple children', () => {
    render(
      <Card>
        <h1>Title</h1>
        <p>Description</p>
        <button>Action</button>
      </Card>
    );
    expect(screen.getByText('Title')).toBeInTheDocument();
    expect(screen.getByText('Description')).toBeInTheDocument();
    expect(screen.getByText('Action')).toBeInTheDocument();
  });
});
