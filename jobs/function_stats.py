"""
Job: Function Statistics

Just define a run() function - no class needed!
Name defaults to filename (function_stats).
"""
import idautils
import ida_funcs


def run() -> dict:
    """Analyze all functions and return statistics."""
    funcs = list(idautils.Functions())
    total = len(funcs)

    named = 0
    library = 0
    thunks = 0

    for ea in funcs:
        func_name = ida_funcs.get_func_name(ea)
        func = ida_funcs.get_func(ea)

        if not func_name.startswith("sub_"):
            named += 1

        if func:
            if func.flags & ida_funcs.FUNC_LIB:
                library += 1
            if func.flags & ida_funcs.FUNC_THUNK:
                thunks += 1

    return {
        "total_functions": total,
        "named_functions": named,
        "auto_named_functions": total - named,
        "library_functions": library,
        "thunk_functions": thunks
    }
