import Base_Page from "./base_page"

/**
 * Page class for handling Access Code page interactions
 * Extends Base_Page to inherit common page functionality
 */
export default class Access_Code_Page extends Base_Page {
    /**
     * Initializes the Access Code page
     * @constructor
     */
    constructor() {
        super()
    }

    /**
     * Enters the access code into the input field
     * @param {string} access_code - The access code to be entered
     */
    enter_access_code(access_code) {
        this.util.clear_and_type_in_element(
            this.ap_locators.enter_access_code(),
            access_code
        )
    }

    /**
     * Clicks the validate access code button
     */
    validate_access_code() {
        this.util.click_on_element(this.ap_locators.validate_access_code_btn())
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
}
