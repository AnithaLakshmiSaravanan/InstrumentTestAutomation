/**
 * Factory Manager Initialization
 * @fileoverview Initializes Factory Manager login configuration by extracting data from system config
 * Creates a login configuration file based on instrument serial numbers
 */

/// <reference types="cypress" />

import Common_Functions from "../common_func/commonFunc"
/**
 * Configuration initialization for Factory Manager
 * Reads system configuration and creates instrument-specific login config
 */
describe("Getting details for Factory Manager Login", function () {
    /**
     * File paths for configuration
     * @constant {string} SYSTEM_CONFIG_FILEPATH - Path to main system configuration
     * @constant {string} FACTORY_MANAGER_CONFIG_FILEPATH - Path to generated Factory Manager config
     */
    const SYSTEM_CONFIG_FILEPATH = ".//system_test_cypress_framework/system_config.json"
    const FACTORY_MANAGER_CONFIG_FILEPATH = ".//system_test_cypress_framework/fixtures/factory_manager_login_config.json"
    
    /**
     * Common utility functions instance
     * @constant {Common_Functions}
     */
    const util = new Common_Functions()

    /**
     * Generates instrument-specific Factory Manager configuration
     * Process:
     * 1. Reads instrument serial number from current_instrument_serial_number fixture
     * 2. Reads system configuration file
     * 3. Creates new login config file
     * 4. Populates configuration with:
     *    - Factory Manager URL
     *    - Factory Manager access code
     *    - Instrument-specific username
     *    - Factory Manager password
     *    - Region settings
     * @requires current_instrument_serial_number fixture
     * @requires system_config.json
     */
    it('getting the log in details based on instrument serial numbers', () => {

        cy.fixture('current_instrument_serial_number').then((data) => {

            var serial_number = data.v5_instrument_serial_number

            cy.readFile(SYSTEM_CONFIG_FILEPATH).then((data) => {
                cy.writeFile(FACTORY_MANAGER_CONFIG_FILEPATH, {})
                util.append_json_file(FACTORY_MANAGER_CONFIG_FILEPATH, "url", data.connect.factory_manager_url)
                util.append_json_file(FACTORY_MANAGER_CONFIG_FILEPATH, "access_code", data.connect.factory_manager.access_code)
                util.append_json_file(FACTORY_MANAGER_CONFIG_FILEPATH, "username", data.connect.factory_manager[serial_number].fm_username)
                util.append_json_file(FACTORY_MANAGER_CONFIG_FILEPATH, "password", data.connect.factory_manager.fm_password)
                util.append_json_file(FACTORY_MANAGER_CONFIG_FILEPATH, "region", data.connect.factory_manager.region)
            })
        })

    })

})
