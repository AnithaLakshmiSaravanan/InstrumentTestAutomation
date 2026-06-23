// <reference types="cypress" />

/**
 * Page Object class for Login page elements and interactions
 * Contains locators and methods for interacting with the login screen
 */
export default class Login_Page_Locators {
    /**
     * Locator selectors for page elements
     * @property {string} change_accessCode - Selector for change access code button
     * @property {string} username - Selector for username input field
     * @property {string} password - Selector for password input field
     * @property {string} language_selector - Selector for language dropdown trigger
     * @property {string} languages_list - Selector for language options list
     * @property {string} login_button - Selector for login submit button
     */

    //Locators
    change_accessCode = '[data-test="change-access-code-button"]'
    username = '[data-test="username"]'
    password = '[data-test="password"]'
    language_selector = '[data-test="language-selector"]'
    languages_list = '[class*="SelectPvr"]'
    login_button = '[data-test="login-button"]'

    /**
     * Returns the Cypress element for change access code button
     * @returns {Cypress.Chainable} The change access code button element
     */
    changeAccessCode_btn() {
        return cy.get(this.change_accessCode)
    }

    /**
     * Returns the Cypress element for username input field
     * @returns {Cypress.Chainable} The username input element
     */
    username_field() {
        return cy.get(this.username)
    }

    /**
     * Returns the Cypress element for password input field
     * @returns {Cypress.Chainable} The password input element
     */
    password_field() {
        return cy.get(this.password)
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
        this.elt = cy.get(this.languages_list).each((el, index, els) => {
            if (el.text() == language) {
                return el
            }
        })

        return this.elt.contains(language)
    }

    /**
     * Returns the Cypress element for login button
     * @returns {Cypress.Chainable} The login button element
     */
    login_btn() {
        return cy.get(this.login_button)
    }
}
