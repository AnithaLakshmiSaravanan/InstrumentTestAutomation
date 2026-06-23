/// <reference types="cypress" />
// ***********************************************************
// This example plugins/index.js can be used to load plugins
//
// You can change the location of this file or turn off loading
// the plugins file with the 'pluginsFile' configuration option.
//
// You can read more here:
// https://on.cypress.io/plugins-guide
// ***********************************************************

/**
 * Cypress plugins configuration file
 * Handles plugin setup and custom task definitions
 * @fileoverview Configuration for Cypress plugins and custom tasks
 */

// This function is called when a project is opened or re-opened (e.g. due to
// the project's config changing)

/**
 * Plugin configuration function
 * Sets up plugins and custom tasks for Cypress
 * @param {Object} on - Cypress event registration handler
 * @param {Cypress.ConfigOptions} config - Cypress configuration object
 * @returns {Cypress.ConfigOptions} Modified Cypress configuration
 */
// eslint-disable-next-line no-unused-vars
module.exports = (on, config) => {
  // `on` is used to hook into various events Cypress emits
  // `config` is the resolved Cypress config

  /**
   * Custom task for console logging
   * Allows logging messages from test execution to node console
   * @param {string} message - Message to be logged to console
   * @returns {null} Always returns null as required by Cypress tasks
   */
  on('task', {
    log(message) {
      console.log(message)
      return null
    }
  })

}


