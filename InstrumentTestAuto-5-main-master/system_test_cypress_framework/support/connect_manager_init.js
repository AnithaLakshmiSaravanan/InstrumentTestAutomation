/**
 * Connect Manager Initialization
 * @fileoverview Initializes Connect Manager login configuration by extracting data from system config
 * Creates a login configuration file based on organization settings
 */

/// <reference types="cypress" />
import Common_Functions from "../common_func/commonFunc"

/**
 * Configuration initialization for Connect Manager
 * Reads system configuration and creates organization-specific login config
 */
describe("Getting details for Connect Manager Login automation", function () {
    /**
     * File paths for configuration
     * @constant {string} SYSTEM_CONFIG_FILEPATH - Path to main system configuration
     * @constant {string} CONNECT_CONFIG_FILEPATH - Path to generated Connect Manager config
     */
    const SYSTEM_CONFIG_FILEPATH = ".//system_test_cypress_framework/system_config.json"
    const CONNECT_CONFIG_FILEPATH = ".//system_test_cypress_framework/fixtures/connect_manager_login_config.json"
    
    /**
     * Common utility functions instance
     * @constant {Common_Functions}
     */
    const util = new Common_Functions()

    /**
     * Generates organization-specific Connect Manager configuration
     * Process:
     * 1. Reads organization name from cypress_current_instrument_org_name fixture
     * 2. Reads system configuration file
     * 3. Creates new login config file
     * 4. Populates configuration with:
     *    - Connect Manager URL
     *    - Organization-specific access code
     *    - Organization-specific username
     *    - Organization-specific password
     * @requires cypress_current_instrument_org_name fixture
     * @requires system_config.json
     */
    it('getting the log in details based on org name instrument serial numbers', () => {

        cy.fixture('cypress_current_instrument_org_name').then((data) => {

            var org_name = data.orgName

            cy.readFile(SYSTEM_CONFIG_FILEPATH).then((data) => {
                cy.writeFile(CONNECT_CONFIG_FILEPATH, {})
                util.append_json_file(CONNECT_CONFIG_FILEPATH, "url", data.connect.connect_manager_url)
                util.append_json_file(CONNECT_CONFIG_FILEPATH, "access_code", data.connect.connect_manager[org_name].access_code)
                util.append_json_file(CONNECT_CONFIG_FILEPATH, "username", data.connect.connect_manager[org_name].username)
                util.append_json_file(CONNECT_CONFIG_FILEPATH, "password", data.connect.connect_manager[org_name].password)
            })

        })

    })

})
