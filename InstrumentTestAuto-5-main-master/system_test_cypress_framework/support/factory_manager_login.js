/**
 * Factory Manager Login Automation
 * @fileoverview Handles automated login process for Factory Manager application
 * Uses page objects to perform login steps with configured credentials
 */

/// <reference types="cypress"/>

import "./factory_manager_init"
import Login_Page from "../page_objects/common_pages/pages/login_page"

/**
 * Factory Manager login automation
 * Utilizes Login page object for authentication
 */
describe("Factory Manager automation", function () {
    /**
     * Page object for login flow
     * @constant {Login_Page} login_page - Login credentials page instance
     */
    const login_page = new Login_Page()

    /**
     * Performs Factory Manager login sequence
     * Process:
     * 1. Navigates to Factory Manager URL
     * 2. Enters username and password
     * 3. Waits for login completion
     * @requires factory_manager_login_config fixture containing:
     *  - factory_url: Application URL
     *  - username: User credentials
     *  - password: User password
     */
    it("login page Factory Manager", function () {

        cy.fixture("factory_manager_login_config").then(function (data) {
            cy.visit(data.factory_url)
            login_page.login(data.username, data.password)
            cy.wait(1000)
        })
    })

})
