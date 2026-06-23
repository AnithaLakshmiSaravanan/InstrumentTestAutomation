// <reference types="cypress" />

import Access_Code_Page from "./access_code_page"
import Base_Page from "./base_page"

/**
 * Page class for handling Login page interactions
 * Extends Base_Page to inherit common page functionality
 */
export default class Login_Page extends Base_Page {
    /**
     * Initializes the Login page
     * @constructor
     */
    constructor() {
        super()
    }

    /**
     * Clicks the change access code button and returns Access Code page instance
     * @returns {Access_Code_Page} New instance of Access Code page
     */
    change_access_code_btn() {
        this.util.click_on_element(this.lp_locators.changeAccessCode_btn())
        return (ap = new Access_Code_Page())
    }

    /**
     * Enters the username into the username field
     * @param {string} username - The username to be entered
     */
    enter_username(username) {
        this.util.clear_and_type_in_element(
            this.lp_locators.username_field(),
            username
        )
    }

    /**
     * Enters the password into the password field
     * @param {string} password - The password to be entered
     */
    enter_password(password) {
        this.util.clear_and_type_in_element(
            this.lp_locators.password_field(),
            password
        )
    }

    /**
     * Selects a language from the language dropdown
     * @param {string} language - The language to be selected
     */
    select_language(language) {
        this.util.click_on_element(this.lp_locators.languageSelector_btn())
        this.util.click_on_element(
            this.lp_locators.selectLanguage(language).scrollIntoView()
        )
    }

    /**
     * Clicks the login submit button
     */
    submit_login() {
        this.util.click_on_element(this.lp_locators.login_btn())
    }

    /**
     * Performs complete login flow with provided credentials
     * @param {string} username - The username to be entered
     * @param {string} password - The password to be entered
     */
    login(username, password) {
        this.enter_username(username)
        this.enter_password(password)
        this.submit_login()
    }
}
