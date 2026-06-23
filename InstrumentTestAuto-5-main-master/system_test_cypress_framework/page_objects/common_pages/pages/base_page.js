import Common_Functions from "../../../common_func/commonFunc"
import Login_Page_Locators from "../../common_pages/page_locators/login_page_locators"
import Access_Code_Page_Locators from "../../common_pages/page_locators/access_code_page_locators"

/**
 * Base Page class that serves as a foundation for all page objects
 * Provides common utilities and locators used across different pages
 */
export default class Base_Page {
    /**
     * Initializes the base page with common utilities and locators
     * @constructor
     * @property {Common_Functions} util - Common utility functions instance
     * @property {Login_Page_Locators} lp_locators - Login page locators instance
     * @property {Access_Code_Page_Locators} ap_locators - Access code page locators instance
     */
    constructor() {
        this.util = new Common_Functions()
        this.lp_locators = new Login_Page_Locators()
        this.ap_locators = new Access_Code_Page_Locators()
    }

    /**
     * Navigates to the application's base page using URL from configuration
     * Reads the URL from factory_manager_login_config.json fixture
     * @returns {Cypress.Chainable} Cypress chain for visit command
     */
    go_to_connect_basepage() {
        cy.fixture("factory_manager_login_config.json").then((data) => {
            cy.log(`Basepage: ${data.url}`)
            let address = JSON.parse(JSON.stringify(data.url))
            cy.visit(address)
        })
    }
}
