// <reference types="cypress" />

import Common_Functions from "../../../common_func/commonFunc"

/**
 * Page Object class for Access Code page elements and interactions
 * Contains locators and methods for interacting with the access code validation screen
 */
export default class Access_Code_Page_Locators {
    /**
     * Common utility functions instance
     * @type {Common_Functions}
     */
    util = new Common_Functions();

    /**
     * Locator selectors for page elements
     * @property {string} access_code_input - Selector for access code input field
     * @property {string} validate_access_code_button - Selector for access code validation button
     * @property {string} language_selector - Selector for language dropdown trigger
     * @property {string} languages_list - Selector for language options list
     */

    // Locators
    access_code_input = '[data-test="access-code-input"]'
    validate_access_code_button = '[data-test="access-code-validate"]'
    language_selector = '[data-test="language-selector"]'
    languages_list = '[class*="SelectPvr"]'

    /**
     * Returns the Cypress element for access code input field
     * @returns {Cypress.Chainable} The access code input element
     */
    enter_access_code() {
        return cy.get(this.access_code_input)
    }

    /**
     * Returns the Cypress element for access code validation button
     * @returns {Cypress.Chainable} The validate access code button element
     */
    validate_access_code_btn() {
        return cy.get(this.validate_access_code_button)
    }

    /**
     * Returns the Cypress element for language selector button
     * @returns {Cypress.Chainable} The language selector button element
     */
    languageSelector_btn() {
        return cy.get(this.language_selector)
    }

    /**
     * Selects a language from the dropdown list
     * @param {string} language - The language text to select
     * @returns {Cypress.Chainable} The selected language element
     */
    selectLanguage(language) {
        return this.util.iterate_through_elements_list_return_with_matching_text(
            this.languages_list,
            language
        )
    }
}
