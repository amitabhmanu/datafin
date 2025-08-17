import React from 'react';

// Mock BrowserRouter
export const BrowserRouter: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return <div data-testid="browser-router">{children}</div>;
};

// Mock useNavigate
export const useNavigate = () => jest.fn();

// Mock useLocation
export const useLocation = () => ({ 
  pathname: '/', 
  search: '', 
  hash: '', 
  state: null 
});

// Mock useParams
export const useParams = () => ({});

// Mock Link
export const Link: React.FC<{ to: string; children: React.ReactNode }> = ({ to, children }) => {
  return <a href={to} data-testid="link">{children}</a>;
};

// Mock NavLink
export const NavLink: React.FC<{ to: string; children: React.ReactNode }> = ({ to, children }) => {
  return <a href={to} data-testid="nav-link">{children}</a>;
};

// Mock Route
export const Route: React.FC<{ path: string; element: React.ReactNode }> = ({ path, element }) => {
  return <div data-testid={`route-${path}`}>{element}</div>;
};

// Mock Routes
export const Routes: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return <div data-testid="routes">{children}</div>;
};

// Mock Navigate
export const Navigate: React.FC<{ to: string }> = ({ to }) => {
  return <div data-testid={`navigate-${to}`}>Navigating to {to}</div>;
};
