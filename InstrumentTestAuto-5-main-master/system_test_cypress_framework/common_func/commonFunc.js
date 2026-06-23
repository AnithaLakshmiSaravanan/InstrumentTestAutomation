// <reference types="cypress" />

/**
 * Common_Functions class provides utility methods for Cypress test automation
 * Contains helper functions for common UI interactions and file operations
 */
export default class Common_Functions {

    /**
     * Clicks on a specified Cypress element after scrolling it into view
     * @param {Cypress.Chainable} element - The Cypress element to be clicked
     */
    click_on_element(element) {
        element.scrollIntoView().should('be.visible').click()
    }

    /**
     * Types text into a specified Cypress element after clearing it
     * @param {Cypress.Chainable} element - The Cypress element to type into
     * @param {string} string_to_enter - The text to be typed into the element
     */
    clear_and_type_in_element(element, string_to_enter) {
        element.scrollIntoView().should('be.visible').clear().type(string_to_enter)
    }

    /**
     * Searches through a list of elements and returns the element with matching text
     * @param {string} elements_list - The CSS selector for the list of elements
     * @param {string} lookup_text - The text to search for within the elements
     * @returns {Cypress.Chainable} - Returns the element containing the matching text
     */
    iterate_through_elements_list_return_with_matching_text(elements_list, lookup_text) {
        this.elt = (cy.get(elements_list).each((el, index, els) => {
            if (el.text() == lookup_text) {
                return el
            }
        }))

        return this.elt.contains(lookup_text)
    }

    /**
     * Appends or updates a key-value pair in a JSON file
     * @param {string} file_path - Path to the JSON file
     * @param {string} key - The key to be added/updated in the JSON
     * @param {any} value - The value to be associated with the key
     */
    append_json_file(file_path, key, value) {

        cy.readFile(file_path).then((obj) => {
            obj[key] = value
            // write the merged object
            cy.writeFile(file_path, obj)
        })
    }

    /**
     * Gets the current date and time in a formatted string
     * @returns {string} - Formatted date-time string in 'YYYY_MM_DD-HH_MM_SS' format
     */
    get_current_date_and_time() {
        var today = new Date();
        var date = today.getFullYear() + '_' + (today.getMonth() + 1) + '_' + today.getDate()
        var time = today.getHours() + "_" + today.getMinutes() + "_" + today.getSeconds()
        var dateTime = date + '-' + time

        return dateTime
    }

    /**
     * Takes a screenshot with a timestamp appended to the filename
     * @param {string} filename - Base name for the screenshot file
     */
    take_screenshot(filename) {
        var file_name = filename + '_' + this.get_current_date_and_time()
        cy.screenshot(file_name)
    }

}
