//// Neoffice — added file (no upstream equivalent): when a message leaves, in the account's language (maintenance#1324).
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import dayjs from "dayjs"
import { setDateLocale } from "./dateLocale"
import { formatDateTimeLabel } from "./timeUtils"

describe("formatDateTimeLabel", () => {
    beforeEach(() => {
        vi.useFakeTimers({ now: new Date("2026-12-27T09:00:00") })
    })

    afterEach(() => {
        dayjs.locale("en")
        vi.unstubAllGlobals()
        vi.useRealTimers()
    })

    it("puts the day before the month and translates « at » for a French account", () => {
        vi.stubGlobal("window", { frappe: { _messages: { "{0} at {1}": "{0} à {1}" } } })
        setDateLocale("fr")
        expect(formatDateTimeLabel(dayjs("2026-12-27T15:15:00"), "24-hour")).toBe("dim. 27 déc. à 15:15")
        expect(formatDateTimeLabel(dayjs("2027-01-04T08:00:00"), "24-hour")).toBe("lun. 4 janv. 2027 à 08:00")
    })

    it("keeps upstream's writing for an English account", () => {
        vi.stubGlobal("window", { frappe: { _messages: {} } })
        setDateLocale("en")
        expect(formatDateTimeLabel(dayjs("2026-12-27T15:15:00"), "12-hour")).toBe("Sun, Dec 27 at 3:15 PM")
        expect(formatDateTimeLabel(dayjs("2027-01-04T08:00:00"), "24-hour")).toBe("Mon, Jan 4, 2027 at 08:00")
    })
})
