import React from 'react';
import { render, screen, cleanup } from '@testing-library/react';
import '@testing-library/jest-dom';
import LoadingSpinner from './LoadingSpinner';

describe('LoadingSpinner', () => {
  afterEach(() => {
    cleanup();
  });

  it('renders without crashing', () => {
    render(<LoadingSpinner />);
    const spinner = screen.getByTestId('loading-spinner');
    expect(spinner).toBeInTheDocument();
  });

  it('applies default size class', () => {
    render(<LoadingSpinner />);
    const spinnerElement = screen.getByTestId('spinner-element');
    expect(spinnerElement).toHaveClass('w-6', 'h-6');
  });

  it('applies small size class when size prop is "sm"', () => {
    render(<LoadingSpinner size="sm" />);
    const spinnerElement = screen.getByTestId('spinner-element');
    expect(spinnerElement).toHaveClass('w-4', 'h-4');
  });

  it('applies large size class when size prop is "lg"', () => {
    render(<LoadingSpinner size="lg" />);
    const spinnerElement = screen.getByTestId('spinner-element');
    expect(spinnerElement).toHaveClass('w-8', 'h-8');
  });

  it('applies custom className', () => {
    const customClass = 'custom-spinner-class';
    render(<LoadingSpinner className={customClass} />);
    const spinner = screen.getByTestId('loading-spinner');
    expect(spinner).toHaveClass(customClass);
  });

  it('has correct animation classes', () => {
    render(<LoadingSpinner />);
    const spinnerElement = screen.getByTestId('spinner-element');
    expect(spinnerElement).toHaveClass('animate-spin');
  });
});
