# Cypress Test Framework

This directory contains the Cypress test automation framework for LumiraDx Connect platform. The framework is organized into two main parts: the framework structure (`system_test_cypress_framework`) and the test specifications (`system_tests_cypress`).

## Dependencies

- Cypress: ^9.7.0

Please note that this specific version of Cypress is required for compatibility. Using a different version may lead to unexpected behavior.

## Directory Structure

### system_test_cypress_framework/
The framework directory contains all the supporting code, configurations, and reusable components:

- `system_config.json` - System-specific configuration settings
- `support/` - Custom commands and global configuration
- `plugins/` - Cypress plugins and additional configurations
- `common_func/` - Shared utility functions and common operations
- `page_objects/` - Page Object Models for different pages/components
- `fixtures/` - Test data and static resources

### system_tests_cypress/
Contains the actual test specifications:

- `login.spec.js` - Test specifications for login functionality

## Configuration

The main Cypress configuration is defined in `cypress.json` at the root level:

```json
{
 "baseUrl": "https://test-connect.lumiradx.com/",
 "defaultCommandTimeout": 12000,
 "integrationFolder": "./system_tests_cypress",
 "fixturesFolder": "./system_test_cypress_framework/fixtures",
 "testFiles": "**.spec.js",
 "pluginsFile": "./system_test_cypress_framework/plugins",
 "supportFile": "./system_test_cypress_framework/support",
 "screenshotsFolder": "./system_test_cypress_framework/screenshots",
 "videosFolder": "./system_test_cypress_framework/videos",
 "viewportHeight": 1080,
 "viewportWidth": 1920,
 "trashAssetsBeforeRuns": false,
}
```

### Key Configuration Settings:
- Base URL points to the test environment
- Tests are located in `system_tests_cypress` directory
- Framework resources (fixtures, plugins, support files) are in `system_test_cypress_framework`
- Screenshots and videos are stored in their respective folders
- Viewport is set to 1920x1080 resolution

## Getting Started

1. Ensure you have Node.js and npm installed
2. Install dependencies: `npm install`
3. Run tests: `npx cypress open` (for interactive mode) or `npx cypress run` (for headless mode)

## Writing Tests

Tests should be placed in the `system_tests_cypress` directory with the `.spec.js` extension. Use the Page Object pattern and common functions from the framework to write maintainable and reusable tests.

Example:
```javascript
// Example test structure
describe('Login Tests', () => {
  beforeEach(() => {
    // Setup code
  });

  it('should login successfully', () => {
    // Test code
  });
});
```

## Best Practices

1. Use Page Objects for element selectors and page-specific functions
2. Store test data in fixtures
3. Use custom commands for common operations
4. Follow the existing naming conventions
5. Add appropriate comments and documentation 

## Debugging Tests

1. Use `cy.log()` for debugging information
2. Enable Chrome DevTools in the Cypress test runner (press F12)
3. Use `.debug()` command to pause test execution
4. Check screenshots and videos in their respective folders after test failures
5. Use `cy.pause()` to step through test execution

## Test Reports

Cypress automatically generates several types of test artifacts:
- Screenshots of failures (in `system_test_cypress_framework/screenshots`)
- Video recordings of test runs (in `system_test_cypress_framework/videos`)
- Console logs and error messages
- Command execution logs

## Environment Setup

### Required Software
- Node.js (LTS version recommended)
- npm (comes with Node.js)

### Environment Variables
The following environment variables can be set to configure the test environment:
- `CYPRESS_BASE_URL` - Override the base URL for tests
- `CYPRESS_ENV` - Set the environment (e.g., 'dev', 'test', 'staging')

### Browser Support
Currently, tests are only supported and verified to work in the Electron browser due to profile selection issues in Chrome and Edge. To run the tests:

```bash
npx cypress run # Uses Electron by default
# or explicitly specify Electron
npx cypress run --browser electron
```

Note: While Cypress supports other browsers (Chrome, Firefox, Edge), they are currently not recommended as they encounter issues with browser profile selection.

## Troubleshooting Common Issues

1. **Test Timeouts**
   - Increase `defaultCommandTimeout` in cypress.json
   - Check network connectivity
   - Verify element selectors

2. **Browser Launch Issues**
   - Clear browser cache and cookies
   - Update browser to latest version
   - Check system resources

3. **Network Issues**
   - Verify `baseUrl` is correct
   - Check proxy settings if applicable
   - Ensure test environment is accessible

## Contributing

1. Follow the existing code structure
2. Update documentation for any new features
3. Add appropriate test coverage for new functionality
4. Use meaningful commit messages
5. Review and test changes locally before pushing 