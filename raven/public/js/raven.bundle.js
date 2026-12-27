// //// Neoffice — upstream COMMENTED OUT this whole desk widget in v3.0.0: only the two imports
// //// at the bottom survive there. We keep it live, because the cockpit rail's Synk icon opens
// //// this very widget docked — removing it would take the desk chat away from every Neoffice
// //// user. Their frappe-17 version guard is adopted below; the frappe-16 one is not.
// ////
// //// Reconstructed from ac601a48f at the v3 merge: resolving the conflict by keeping "our" hunk
// //// spliced our live code between upstream's COMMENTED-OUT context lines, so the opening
// //// `app_ready` handler and its closing braces were commented while the body was not. The file
// //// ended at brace depth 1, which put the two `import` statements inside a block — and esbuild
// //// refuses a non-top-level import ("Unexpected './templates/send_message.html'"). The bundle
// //// could not be rebuilt at all; the served one stayed at its 2026-09-06 build, so nothing
// //// broke on screen, only the build did.
$(document).on('app_ready', function () {
    if (frappe.boot.show_raven_chat_on_desk && frappe.user.has_role("Raven User")) {

        try {
            // //// Neoffice — upstream shows no chat on Frappe 16 (a79c689aa): its floating bar has no place in that
            // desk. Ours is docked under the cockpit, which the theme mounts on 16 as on 15, and the menu's
            // « Business messaging » entry only wakes it: on 16 the entry opened nothing (2026-12-27). So the
            // docked chat goes on 16 too, and only the floating bar, below, stays off there. Frappe 17: not
            // tried, upstream's guard is kept.
            const major = parseInt(frappe.boot.versions["frappe"], 10);
            if (frappe.is_mobile() || major >= 17) {
                return;
            }

            // //// NEOFFICE — NeoCockpit chrome: no floating launcher bar.
            // The same widget mounts DOCKED (hidden until toggled) and the
            // cockpit rail's synk icon opens it as a popup next to the menu.
            // Decide from the SERVER boot flag (the exact criterion desk.js
            // make_chrome uses), NOT document.body.classList: the cockpit class
            // is added by make_cockpit() which can land AFTER the app_ready that
            // fires this handler, so the DOM check is racy and intermittently
            // mounts the legacy floating bar even under the cockpit (observed on
            // demo 2026-06-15). The boot flag is available as soon as bootinfo
            // is loaded, well before any DOM timing.
            if (!frappe.boot.neoffice_cockpit_disable && frappe.boot.home_page !== "setup-wizard") {
                let docked_element = $(document.createElement('div'));
                docked_element.addClass('raven-chat raven-chat-docked');
                $('body').append(docked_element);

                frappe.require("raven_chat.bundle.jsx").then(() => {
                    frappe.raven_chat = new frappe.ui.RavenChat({
                        wrapper: docked_element,
                        docked: true,
                    });
                });
                return;
            }

            // //// Neoffice — the floating bar: Frappe 15 only, as upstream has it (see above).
            if (major >= 16) return;

            let main_section = $(document).find('.main-section');

            // Add bottom padding to the main section
            main_section.css('padding-bottom', '60px');

            let chat_element = $(document.createElement('div'));
            chat_element.addClass('raven-chat');

            main_section.append(chat_element);

            frappe.require("raven_chat.bundle.jsx").then(() => {
                frappe.raven_chat = new frappe.ui.RavenChat({
                    wrapper: chat_element,
                });
            });
        } catch (error) {
            console.error(error);
        }
    }

});
import './templates/send_message.html';
import './timeline_button';
