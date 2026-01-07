"""
Job: Strings Summary

Example using a class (also works).
"""
import idautils


class StringsJob:
    name = "strings"  # Optional custom name

    def run(self) -> dict:
        """Collect string statistics."""
        strings_list = list(idautils.Strings())

        ascii_strings = []
        wide_strings = []

        for s in strings_list:
            string_value = str(s)
            entry = {
                "address": f"0x{s.ea:X}",
                "value": string_value[:100],
                "length": s.length
            }
            if s.strtype == 0:  # ASCII
                ascii_strings.append(entry)
            else:
                wide_strings.append(entry)

        # Find interesting strings
        interesting = []
        for s in strings_list[:500]:
            val = str(s)
            if any(p in val.lower() for p in ["http", "file:", "\\\\", "password", "key", "token"]):
                interesting.append({"address": f"0x{s.ea:X}", "value": val[:200]})

        return {
            "total_strings": len(strings_list),
            "ascii_count": len(ascii_strings),
            "wide_count": len(wide_strings),
            "interesting_strings": interesting[:50],
            "sample_ascii": ascii_strings[:20],
        }
