import React from 'react';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from './card';

describe('Card Components', () => {
  describe('Card', () => {
    it('renders without crashing', () => {
      render(<Card>Card Content</Card>);
      expect(screen.getByText('Card Content')).toBeInTheDocument();
    });

    it('applies custom className', () => {
      render(<Card className="custom-card-class">Card Content</Card>);
      const card = screen.getByText('Card Content').closest('div');
      expect(card).toHaveClass('custom-card-class');
    });

    it('has correct base classes', () => {
      render(<Card>Card Content</Card>);
      const card = screen.getByText('Card Content').closest('div');
      expect(card).toHaveClass('bg-white', 'rounded-lg', 'border', 'border-gray-200', 'shadow-sm');
    });
  });

  describe('CardHeader', () => {
    it('renders without crashing', () => {
      render(<CardHeader>Header Content</CardHeader>);
      expect(screen.getByText('Header Content')).toBeInTheDocument();
    });

    it('applies custom className', () => {
      render(<CardHeader className="custom-header-class">Header Content</CardHeader>);
      const header = screen.getByText('Header Content').closest('div');
      expect(header).toHaveClass('custom-header-class');
    });

    it('has correct base classes', () => {
      render(<CardHeader>Header Content</CardHeader>);
      const header = screen.getByText('Header Content').closest('div');
      expect(header).toHaveClass('px-6', 'py-4', 'border-b', 'border-gray-200');
    });
  });

  describe('CardTitle', () => {
    it('renders without crashing', () => {
      render(<CardTitle>Card Title</CardTitle>);
      expect(screen.getByText('Card Title')).toBeInTheDocument();
    });

    it('applies custom className', () => {
      render(<CardTitle className="custom-title-class">Card Title</CardTitle>);
      const title = screen.getByText('Card Title');
      expect(title).toHaveClass('custom-title-class');
    });

    it('has correct base classes', () => {
      render(<CardTitle>Card Title</CardTitle>);
      const title = screen.getByText('Card Title');
      expect(title).toHaveClass('text-lg', 'font-semibold', 'text-gray-900');
    });
  });

  describe('CardDescription', () => {
    it('renders without crashing', () => {
      render(<CardDescription>Card Description</CardDescription>);
      expect(screen.getByText('Card Description')).toBeInTheDocument();
    });

    it('applies custom className', () => {
      render(<CardDescription className="custom-desc-class">Card Description</CardDescription>);
      const desc = screen.getByText('Card Description');
      expect(desc).toHaveClass('custom-desc-class');
    });

    it('has correct base classes', () => {
      render(<CardDescription>Card Description</CardDescription>);
      const desc = screen.getByText('Card Description');
      expect(desc).toHaveClass('text-sm', 'text-gray-600', 'mt-1');
    });
  });

  describe('CardContent', () => {
    it('renders without crashing', () => {
      render(<CardContent>Content</CardContent>);
      expect(screen.getByText('Content')).toBeInTheDocument();
    });

    it('applies custom className', () => {
      render(<CardContent className="custom-content-class">Content</CardContent>);
      const content = screen.getByText('Content').closest('div');
      expect(content).toHaveClass('custom-content-class');
    });

    it('has correct base classes', () => {
      render(<CardContent>Content</CardContent>);
      const content = screen.getByText('Content').closest('div');
      expect(content).toHaveClass('px-6', 'py-4');
    });
  });
});
