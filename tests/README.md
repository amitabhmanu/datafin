# DataFin Test Suite

This directory contains the comprehensive test suite for the DataFin application, designed to achieve 50% test coverage across all components.

## Test Structure

```
tests/
├── backend/                 # Backend unit and integration tests
│   ├── services/           # Service layer tests
│   ├── models/             # Data model tests
│   ├── routes/             # API route tests
│   └── utils/              # Utility function tests
├── frontend/               # Frontend unit tests
│   ├── components/         # React component tests
│   ├── pages/             # Page component tests
│   ├── services/          # Service layer tests
│   ├── hooks/             # Custom hook tests
│   └── utils/             # Utility function tests
├── integration/            # Backend-frontend integration tests
└── e2e/                   # End-to-end Playwright tests
```

## Test Coverage Goals

- **Backend**: 50% coverage target
- **Frontend**: 50% coverage target
- **Integration**: 50% coverage target
- **E2E**: 50% coverage target

## Running Tests

### Prerequisites

1. Install Python dependencies:
```bash
pip install pytest pytest-cov pytest-asyncio
```

2. Install Node.js dependencies:
```bash
npm run install:frontend
```

3. Install Playwright:
```bash
npm run install:playwright
```

### Backend Tests

```bash
# Run all backend tests with coverage
npm run test:backend

# Run specific test file
pytest tests/backend/services/test_database_service.py -v

# Run tests with specific markers
pytest tests/backend/ -m "unit" -v
```

### Frontend Tests

```bash
# Run all frontend tests with coverage
npm run test:frontend

# Run tests in watch mode
cd frontend && npm test

# Run tests with specific pattern
cd frontend && npm test -- --testNamePattern="ClientManagement"
```

### End-to-End Tests

```bash
# Run all E2E tests
npm run test:e2e

# Run E2E tests with UI
npm run test:e2e:ui

# Run E2E tests in headed mode
npm run test:e2e:headed

# Run specific E2E test file
npx playwright test tests/e2e/workflow.spec.ts
```

### All Tests

```bash
# Run all test suites
npm run test:all

# Run backend and frontend tests only
npm run test:coverage
```

## Test Configuration

### Backend (Pytest)

- **Configuration**: `pytest.ini`
- **Fixtures**: `tests/conftest.py`
- **Coverage**: 50% minimum threshold
- **Markers**: unit, integration, api, database, websocket

### Frontend (Jest)

- **Configuration**: `tests/frontend/jest.config.js`
- **Setup**: `tests/frontend/setupTests.ts`
- **Coverage**: 50% minimum threshold
- **Environment**: jsdom

### E2E (Playwright)

- **Configuration**: `tests/e2e/playwright.config.ts`
- **Browsers**: Chromium, Firefox, WebKit
- **Mobile**: Pixel 5, iPhone 12
- **Timeout**: 30 seconds

## Test Categories

### Unit Tests
- **Backend**: Individual service methods, model validation, utility functions
- **Frontend**: Component rendering, hook logic, service calls

### Integration Tests
- **Backend**: Service interactions, database operations, API endpoints
- **Frontend**: Component interactions, state management, API integration

### End-to-End Tests
- **User Workflows**: Complete user journeys through the application
- **Cross-Browser**: Testing across different browsers and devices
- **Responsive**: Mobile and desktop viewport testing

## Test Data

### Sample Data Fixtures
- **Clients**: Test client records with valid GSTIN/PAN
- **Folders**: Test folder structures
- **Files**: Test PDF documents
- **Batch Jobs**: Test processing jobs

### Mock Services
- **Database**: SQLite test database
- **External APIs**: Mocked OpenAI, Anthropic, ChromaDB
- **File System**: Temporary test directories

## Coverage Reports

### Backend Coverage
- **HTML Report**: `htmlcov/index.html`
- **Terminal Report**: Coverage summary in test output
- **XML Report**: `coverage.xml` for CI integration

### Frontend Coverage
- **HTML Report**: `frontend/coverage/lcov-report/index.html`
- **Terminal Report**: Coverage summary in test output
- **LCOV Report**: `frontend/coverage/lcov.info`

## Continuous Integration

### GitHub Actions
```yaml
- name: Run Backend Tests
  run: npm run test:backend

- name: Run Frontend Tests
  run: npm run test:frontend

- name: Run E2E Tests
  run: npm run test:e2e
```

### Coverage Thresholds
- **Backend**: 50% minimum
- **Frontend**: 50% minimum
- **Integration**: 50% minimum
- **E2E**: 50% minimum

## Test Development Guidelines

### Writing Tests

1. **Test Structure**:
   ```python
   def test_function_name(self):
       """Test description."""
       # Arrange
       # Act
       # Assert
   ```

2. **Naming Convention**:
   - Test files: `test_*.py` or `*.test.ts`
   - Test functions: `test_*`
   - Test classes: `Test*`

3. **Coverage Requirements**:
   - Each function should have at least one test
   - Edge cases and error conditions should be tested
   - Integration points should be tested

### Best Practices

1. **Isolation**: Tests should not depend on each other
2. **Mocking**: External dependencies should be mocked
3. **Cleanup**: Test data should be cleaned up after tests
4. **Performance**: Tests should run quickly (< 1 second each)

### Debugging Tests

1. **Backend**: Use `pytest -s -v` for verbose output
2. **Frontend**: Use `npm test -- --verbose` for detailed output
3. **E2E**: Use `--headed` flag to see browser actions

## Troubleshooting

### Common Issues

1. **Import Errors**: Check Python path and virtual environment
2. **Test Failures**: Verify test data and mock configurations
3. **Coverage Issues**: Ensure all code paths are exercised
4. **E2E Timeouts**: Increase timeout values for slow operations

### Performance Optimization

1. **Parallel Execution**: Use `pytest -n auto` for backend tests
2. **Test Isolation**: Minimize shared state between tests
3. **Mocking**: Mock expensive operations (API calls, file I/O)
4. **Database**: Use in-memory SQLite for faster tests

## Contributing

### Adding New Tests

1. Create test file in appropriate directory
2. Follow naming conventions
3. Ensure 50% coverage target
4. Add test to appropriate test suite

### Updating Test Suite

1. Update configuration files as needed
2. Maintain coverage thresholds
3. Update documentation
4. Run full test suite before committing

## Support

For questions about the test suite:
1. Check this documentation
2. Review existing test examples
3. Consult pytest, Jest, and Playwright documentation
4. Contact the development team
