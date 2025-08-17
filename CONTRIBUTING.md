# Contributing to DataFin

Thank you for your interest in contributing to DataFin! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Bugs
- Use the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md)
- Provide detailed steps to reproduce
- Include environment information
- Share relevant logs and screenshots

### Suggesting Features
- Use the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md)
- Explain the problem and proposed solution
- Consider alternatives and use cases
- Set appropriate priority level

### Code Contributions
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## 🏗️ Development Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- Git
- Access to OpenAI/Anthropic API

### Local Development
```bash
# Clone and setup
git clone <your-fork-url>
cd dataFin

# Python environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend dependencies
cd frontend
npm install
cd ..

# Backend dependencies
cd backend
pip install -r requirements.txt
cd ..
```

### Environment Configuration
```bash
# Copy environment template
cp env_complete.txt .env

# Edit .env with your API keys
# Required: OPENAI_API_KEY
# Optional: ANTHROPIC_API_KEY
```

## 📝 Code Style Guidelines

### Python
- Follow PEP 8 style guide
- Use type hints where possible
- Write docstrings for functions and classes
- Keep functions focused and small
- Use meaningful variable names

### TypeScript/JavaScript
- Use TypeScript for new code
- Follow ESLint configuration
- Use meaningful variable names
- Write JSDoc comments for complex functions
- Prefer functional components in React

### General
- Write clear, descriptive commit messages
- Keep changes focused and atomic
- Add comments for complex logic
- Follow existing code patterns

## 🧪 Testing

### Running Tests
```bash
# Backend tests
cd backend
python -m pytest tests/ -v

# Frontend tests
cd frontend
npm test

# E2E tests
npm run test:e2e
```

### Writing Tests
- Test new functionality thoroughly
- Include edge cases and error conditions
- Use descriptive test names
- Mock external dependencies
- Aim for good test coverage

## 📚 Documentation

### Code Documentation
- Document complex functions and classes
- Include examples in docstrings
- Update README.md for new features
- Add inline comments for complex logic

### API Documentation
- Update API endpoint documentation
- Include request/response examples
- Document error codes and messages
- Keep OpenAPI specs updated

## 🔄 Pull Request Process

### Before Submitting
- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] Documentation is updated
- [ ] No new warnings are generated
- [ ] Changes are tested manually

### PR Description
- Clear description of changes
- Link to related issues
- Include testing instructions
- Note any breaking changes
- Add screenshots for UI changes

### Review Process
- Address review comments promptly
- Make requested changes
- Respond to feedback constructively
- Keep discussions focused and respectful

## 🚀 Release Process

### Versioning
- Follow semantic versioning (MAJOR.MINOR.PATCH)
- Update version in relevant files
- Create release notes
- Tag releases in Git

### Release Checklist
- [ ] All tests pass
- [ ] Documentation is updated
- [ ] Changelog is prepared
- [ ] Version numbers are updated
- [ ] Release notes are written

## 🐛 Bug Fixes

### Bug Fix Guidelines
- Reproduce the bug locally
- Write a test that fails
- Fix the bug
- Ensure the test passes
- Add regression tests if needed

### Bug Report Template
Use the provided bug report template and include:
- Clear reproduction steps
- Expected vs actual behavior
- Environment details
- Relevant logs and screenshots

## ✨ Feature Development

### Feature Guidelines
- Discuss features in issues first
- Consider backward compatibility
- Plan for testing and documentation
- Consider performance implications
- Follow existing patterns

### Feature Request Template
Use the provided feature request template and include:
- Problem description
- Proposed solution
- Use cases and examples
- Priority level

## 📋 Code Review Guidelines

### Reviewers
- Be constructive and respectful
- Focus on code quality and correctness
- Consider maintainability and readability
- Suggest improvements when possible
- Approve when satisfied

### Authors
- Respond to feedback promptly
- Make requested changes
- Ask questions if unclear
- Keep discussions professional
- Thank reviewers for their time

## 🆘 Getting Help

### Communication Channels
- GitHub Issues for bugs and features
- GitHub Discussions for questions
- Pull Request comments for code review
- Email for sensitive issues

### Resources
- Project documentation
- Code examples in tests
- Existing code patterns
- Community guidelines

## 📜 License

By contributing to DataFin, you agree that your contributions will be licensed under the same license as the project.

## 🙏 Recognition

Contributors will be recognized in:
- Project README
- Release notes
- Contributor statistics
- Special acknowledgments for major contributions

---

**Thank you for contributing to DataFin! 🎉**

Your contributions help make this project better for everyone.
