/**
 * Cypress Support Index
 * @fileoverview Global configuration and setup for Cypress tests
 * Automatically loaded before test files are executed
 */

// ***********************************************************
// This example support/index.js is processed and
// loaded automatically before your test files.
//
// This is a great place to put global configuration and
// behavior that modifies Cypress.
//
// You can change the location of this file or turn off
// automatically serving support files with the
// 'supportFile' configuration option.
//
// You can read more here:
// https://on.cypress.io/configuration
// ***********************************************************

/**
 * Import custom commands
 * Loads additional Cypress commands defined in commands.js
 */
require('./commands')

/**
 * Global test setup
 * Executes before each test
 * Actions:
 * 1. Initializes empty test results file
 * 2. Configures uncaught exception handling
 */
beforeEach(() => {
    /**
     * Creates/resets test results output file
     * @path test_output/cypress_instrument_results.json
     */
    cy.writeFile("test_output/cypress_instrument_results.json", {})

    /**
     * Global exception handler
     * Prevents test failures due to uncaught exceptions
     * @param {Error} err - The uncaught exception
     * @param {Object} runnable - The current test context
     * @returns {boolean} false - Prevents test failure
     */
    Cypress.on('uncaught:exception', (err, runnable) => {
        // returning false here prevents Cypress from failing the test
        return false;
    })
})
