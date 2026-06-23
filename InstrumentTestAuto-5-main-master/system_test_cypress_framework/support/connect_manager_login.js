/**
 * Connect Manager Login Automation
 * @fileoverview Handles automated login process for Connect Manager application
 * Uses page objects to perform login steps with configured credentials
 */

// <reference types="cypress"/>

import "../support/connect_init.js"
import Access_Code_Page from "../page_objects/connect/common_pages/pages/access_code_page"
import Login_Page from "../page_objects/connect/common_pages/pages/login_page"

/**
 * Connect Manager login automation
 * Utilizes Access Code and Login page objects for authentication
 */
describe("Connect Manager automation", function () {
    /**
     * Page objects for login flow
     * @constant {Access_Code_Page} access_code_page - Access code entry page instance
     * @constant {Login_Page} login_page - Login credentials page instance
     */
    const access_code_page = new Access_Code_Page()
    const login_page = new Login_Page()

    /**
     * Performs Connect Manager login sequence
     * Process:
     * 1. Navigates to Connect Manager URL
     * 2. Enters and validates access code
     * 3. Enters username and password
     * 4. Waits for login completion
     * @requires connect_manager_login_config fixture containing:
     *  - url: Application URL
     *  - access_code: Organization access code
     *  - username: User credentials
     *  - password: User password
     */
    it("login page Connect Manager", function () {
        cy.fixture("connect_manager_login_config").then((data) => {
            cy.visit(data.url)
            access_code_page.enter_access_code(data.access_code)
            access_code_page.validate_access_code()
            login_page.login(data.username, data.password)
            cy.wait(8000)
        })
    })

})
