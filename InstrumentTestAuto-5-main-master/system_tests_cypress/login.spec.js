/**
 * Login Test Suite
 * @fileoverview Tests for Factory Manager and Connect Manager login functionality
 * Verifies login flows for both applications using configuration data
 */

/// <reference types="cypress"/>

import "../system_test_cypress_framework/support/factory_manager_init";
import "../system_test_cypress_framework/support/connect_manager_init";

/**
 * Test suite for login functionality
 * Uses fixture data for both Factory Manager and Connect Manager credentials
 */
describe('Log in tests', () => {
    /**
     * Setup before each test
     * Loads test configuration data from fixtures:
     * - factory_manager_login_config.json
     * - connect_manager_login_config.json
     */
    beforeEach(function () {

        cy.fixture('factory_manager_login_config').then((f_data) => {
            this.factory_data = f_data
        })

        cy.fixture('connect_manager_login_config').then((c_data) => {
            this.connect_data = c_data
        })



    })

    /**
     * Test case: Factory Manager Login
     * Steps:
     * 1. Navigate to Factory Manager URL
     * 2. Enter username and password
     * 3. Submit login
     * 4. Wait for page load
     * @requires factory_manager_login_config fixture
     */
    it('login page Factory Manager', function () {

        cy.visit(this.factory_data.url)
        cy.get('[data-test=username]').type(this.factory_data.username)
        cy.get('[data-test=password]').type(this.factory_data.password)
        cy.get('[data-test=login-button]').click()
        cy.wait(1000)
    })

    /**
     * Test case: Connect Manager Login
     * Steps:
     * 1. Navigate to Connect Manager URL
     * 2. Enter access code and validate
     * 3. Enter username and password
     * 4. Submit login
     * 5. Wait for page load
     * @requires connect_manager_login_config fixture
     */
    it('login page Connect Manager', function () {

        cy.visit(this.connect_data.url)
        cy.get('[data-test=access-code-input]').type(this.connect_data.access_code)
        cy.get('[data-test=access-code-validate]').click()
        cy.get('[data-test=username]').type(this.connect_data.username)
        cy.get('[data-test=password]').type(this.connect_data.password)
        cy.get('[data-test=login-button]').click()
        cy.wait(100)


    })
})
